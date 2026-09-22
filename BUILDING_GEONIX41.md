# Building Geonix41 firmware

The personal keymap is stored in:

```text
keyboards/geonix41/geonix41/keymaps/sprixes/keymap.c
```

Edit that file to change keys. QMK keycodes use names such as `KC_A`,
`KC_ESC`, `KC_SPC`, and `KC_LCTL`. The seven `LAYOUT_tkl_ansi(...)` blocks
each contain 48 positions. Keep their number and order unchanged.

| Layer | Purpose | Access |
| --- | --- | --- |
| 0 Base | Typing, Control/Escape and Meh/Enter tap-holds | Default |
| 1 Symbol | Numbers and punctuation | Hold Symbol |
| 2 Game | Gaming overrides and Xbox shortcuts | Toggle from Adjust |
| 3 F-keys | Function keys, mouse movement, buttons and wheel | Hold either FKEYS key |
| 4 Adjust | Dynamic macro record/stop/play, screenshots, lighting | Hold Symbol + FKEYS |
| 5 Navigation | Arrows, word/line shortcuts and clipboard | Hold semicolon |
| 6 Geonix | USB/Bluetooth/2.4 GHz, battery and lighting controls | Hold bottom-left key |

The encoder changes volume except on Geonix, where it changes saturation.
Shortcuts in `common.h` retain the original macOS mappings and game capture
shortcuts. Names inherited from Planck have been renamed to Geonix.

From the repository root, build the keymap with:

```sh
make geonix41/geonix41:sprixes
```

If the repository does not have its first commit yet, use:

```sh
make geonix41/geonix41:sprixes SKIP_GIT=yes
```

The finished firmware is written to:

```text
geonix41_geonix41_sprixes.bin
```

Build files and `.bin` files are intentionally ignored by Git. Commit the
keymap source, not the generated firmware.

## Mouse tuning

Edit `keymaps/sprixes/config.h` under the keyboard directory. Defaults are:
0 ms delay, 8 ms movement interval, speed 40, ramp 64, movement delta 1,
5 ms USB polling, and 8 ms key debounce to match the Planck configuration.
Larger ramp values take longer to reach maximum speed.

The three `MOUSEKEY_*_FRICTION` values control an idle axis while another
is held (0.05), direction reversal (16), and release of all directions (28).
They use a 256 scale; higher values slow movement faster. Release friction
must be greater than zero. As in the Planck implementation, per-axis inertia
is quantized to an integer each frame while combined release inertia retains
fractional velocity. Combined decay uses the same magnitude-and-angle
calculation as the Planck implementation.

The corrected inertia implementation lives in `quantum/mousekey.c`, making it
easy to keep synchronized with the Planck configuration. It is selected by
`MOUSEKEY_INERTIA`; keymaps that do not enable inertia retain the regular QMK
mouse behavior. The friction macros have defaults in that source file.

## VIA and applying changed defaults

Sprixes keeps the VIA dynamic keymap and Raw HID support required by the
Geonix vendor library. This fork's dynamic macro decoder also requires the
Vial core, so that remains enabled. VialRGB, QMK Settings, tap dance, combos,
key overrides, repeat key, Caps Word and layer lock are disabled because this
keymap does not use them.

VIA/Vial stores mappings in EEPROM. Reflashing alone may retain old mappings,
including the former four-layer layout. Save your current layout first. To
load the new compiled defaults, use the keyboard's supported EEPROM reset
procedure; this clears saved customizations. Do not immediately restore an old
layout over the new seven-layer defaults.

EEPROM remains 1,152 bytes. The separate QMK dynamic macros use
Record/Stop/Play on Adjust, prohibit nesting, and are lost on power-off.

## Checks

With the QMK CLI, Python dependencies, Make, and ARM GCC installed, run:

```sh
python3 keyboards/geonix41/geonix41/keymaps/sprixes/tests/test_mousekey.py
make geonix41/geonix41:sprixes SKIP_GIT=yes BUILD_DIR=.build/sprixes-check
make geonix41/geonix41:vial SKIP_GIT=yes BUILD_DIR=.build/vial-check
```

The mouse tests additionally require a host C compiler (`cc`). Use a fresh
build directory for a clean build. This setup keeps vendor libraries local;
do not run submodule setup/update commands.

After flashing with your known Geonix flashing procedure, check typing,
tap-holds, all layers, Symbol + FKEYS, dynamic macros, encoder, mouse movement,
release/reversal, buttons, scrolling, and USB/Bluetooth/2.4 GHz operation.
Build and host-test success do not establish hardware behavior.
