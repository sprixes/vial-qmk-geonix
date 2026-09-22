"""Host checks for the actual Sprixes mouse source, using a fake clock/USB host."""
from pathlib import Path
import json
import re
import subprocess
import tempfile

keymap = Path(__file__).resolve().parents[1]
root = keymap.parents[4]
source = (root / "quantum/mousekey.c").read_text()
header = (root / "quantum/mousekey.h").read_text()
config = (keymap / "config.h").read_text()

layout = (keymap / "keymap.c").read_text()
layers = re.findall(r'\[(_\w+)\]\s*=\s*LAYOUT_tkl_ansi\((.*?)\n\s*\)', layout, re.S)
expected = {"_BASE", "_SYMBOL", "_GAME", "_FKEYS", "_ADJUST", "_NAV", "_GEONIX"}
assert {name for name, _ in layers} == expected
for name, keys in layers:
    # Nested keycode arguments may contain commas; split only at depth zero.
    depth, count = 0, 1
    for char in keys:
        if char == "(": depth += 1
        elif char == ")": depth -= 1
        elif char == "," and depth == 0: count += 1
    assert count == 48, (name, count)
assert set(re.findall(r'\[(_\w+)\]\s*=\s*\{\s*ENCODER_CCW_CW', layout)) == expected
definition = json.loads((keymap / "vial.json").read_text())
positions = [item for row in definition["layouts"]["keymap"] for item in row if isinstance(item, str)]
assert len(positions) == 48 and set(positions) == {f"{r},{c}" for r in range(4) for c in range(12)}
print("PASS: seven 48-position layers, encoder coverage and layout matrix", flush=True)

def without_includes(text):
    return re.sub(r'^\s*#\s*(?:include|pragma).*$', '', text, flags=re.M)

# Only the identity/order of button codes matters to the mouse implementation.
codes = sorted(set(re.findall(r'\bQK_MOUSE_[A-Z_0-9]+\b', source)))
codes.remove("QK_MOUSE_BUTTON_1")
shim = """
#include <stdint.h>
#include <stdbool.h>
#include <string.h>
#include <assert.h>
#include <stdio.h>
#include <math.h>
typedef struct { uint8_t buttons; int8_t x, y, v, h; } report_mouse_t;
static uint16_t clock_ms;
static report_mouse_t last_sent;
static bool debug_mouse;
static uint16_t timer_read(void) { return clock_ms; }
static uint16_t timer_elapsed(uint16_t t) { return (uint16_t)(clock_ms - t); }
static void host_mouse_send(report_mouse_t *r) { last_sent = *r; }
static bool has_mouse_report_changed(report_mouse_t *a, report_mouse_t *b) {
    return memcmp(a, b, sizeof(*a)) != 0;
}
#define print(...) ((void)0)
#define print_hex8(...) ((void)0)
#define print_decs(...) ((void)0)
#define print_dec(...) ((void)0)
#define QS_mousekey_move_delta MOUSEKEY_MOVE_DELTA
#define IS_MOUSEKEY_BUTTON(c) ((c) >= QK_MOUSE_BUTTON_1 && (c) < QK_MOUSE_BUTTON_1 + 8)
"""
shim += "enum { " + ", ".join(codes) + ", QK_MOUSE_BUTTON_1 = 100 };\n"
checks = """
static void tick(void) { clock_ms += 9; mousekey_task(); }
int main(void) {
    mousekey_clear();
    mousekey_on(QK_MOUSE_CURSOR_RIGHT);
    assert(mousekey_get_report().x == 2);
    for (int i = 0; i < 100; ++i) tick();
    assert(mousekey_x_inertia == 64 && last_sent.x == 22);
    mousekey_on(QK_MOUSE_CURSOR_LEFT);
    for (int i = 0; i < 100; ++i) tick();
    assert(mousekey_x_inertia == -64 && last_sent.x == -22);
    assert(calc_inertia(0, 12.5f) == 12);
    mousekey_clear();
    mousekey_on(QK_MOUSE_CURSOR_RIGHT);
    for (int i = 0; i < 100; ++i) tick();
    mousekey_on(QK_MOUSE_CURSOR_DOWN);
    mousekey_off(QK_MOUSE_CURSOR_RIGHT);
    for (int i = 0; i < 64; ++i) tick();
    assert(mousekey_x_inertia == 0 && mousekey_y_inertia > 0);
    mousekey_clear();
    mousekey_on(QK_MOUSE_CURSOR_RIGHT);
    mousekey_on(QK_MOUSE_CURSOR_DOWN);
    for (int i = 0; i < 100; ++i) tick();
    mousekey_off(QK_MOUSE_CURSOR_RIGHT);
    mousekey_off(QK_MOUSE_CURSOR_DOWN);
    tick();
    assert(last_sent.x > 0 && last_sent.x == last_sent.y);
    for (int i = 0; i < 100; ++i) tick();
    assert(last_sent.x == 0 && last_sent.y == 0);
    mousekey_on(QK_MOUSE_BUTTON_1);
    assert(mousekey_get_report().buttons == 1);
    mousekey_off(QK_MOUSE_BUTTON_1);
    assert(mousekey_get_report().buttons == 0);
    mousekey_on(QK_MOUSE_WHEEL_UP);
    assert(mousekey_get_report().v > 0);
    mousekey_off(QK_MOUSE_WHEEL_UP);
    assert(mousekey_get_report().v == 0);
    mousekey_on(QK_MOUSE_WHEEL_LEFT);
    assert(mousekey_get_report().h < 0);
    mousekey_clear();
    assert(mousekey_get_report().h == 0 && mousekey_get_report().buttons == 0);
    assert(mousekey_x_dir == 0 && mousekey_y_dir == 0 && mousekey_frame == 0);
    mk_time_to_max = 0;
    mousekey_on(QK_MOUSE_CURSOR_RIGHT);
    for (int i = 0; i < 10; ++i) tick();
    assert(mousekey_x_inertia <= 1 && last_sent.x > 0);
    mk_max_speed = 255; mousekey_x_inertia = 255; mousekey_frame = 2;
    assert(move_unit(0) == 127);
    puts("PASS: initial movement, ramp, reversal, Planck-quantized decay, diagonal decay, buttons, scrolling, clear, zero ramp, report clamp");
}
"""
program = shim + without_includes(config) + without_includes(header) + without_includes(source) + checks
with tempfile.TemporaryDirectory(prefix="sprixes-mouse-test-") as directory:
    executable = str(Path(directory) / "mouse_test")
    subprocess.run(["cc", "-std=c11", "-Wall", "-Wextra", "-Werror", "-Wno-unused-function",
                    "-fsanitize=undefined", "-x", "c", "-", "-o", executable, "-lm"],
                   input=program, text=True, check=True)
    subprocess.run([executable], check=True)
