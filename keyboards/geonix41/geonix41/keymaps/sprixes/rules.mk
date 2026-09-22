# Use the Geonix custom EEPROM implementation.
EEPROM_DRIVER = custom

# The vendor Geonix library requires the VIA dynamic-keymap and Raw HID APIs.
VIA_ENABLE = yes
VIAL_ENABLE = yes
VIALRGB_ENABLE = no
RAW_ENABLE = yes

# Keep the Vial core because this fork's dynamic keymap uses its macro decoder,
# but omit optional features that are not used by the Sprixes keymap.
QMK_SETTINGS = no
TAP_DANCE_ENABLE = no
COMBO_ENABLE = no
KEY_OVERRIDE_ENABLE = no
REPEAT_KEY_ENABLE = no
CAPS_WORD_ENABLE = no
LAYER_LOCK_ENABLE = no

COMMAND_ENABLE = no
AUDIO_ENABLE = no
BACKLIGHT_ENABLE = no
KEY_LOCK_ENABLE = no
DYNAMIC_MACRO_ENABLE = yes
DEBOUNCE_TYPE = asym_eager_defer_pk

MOUSEKEY_ENABLE = yes
