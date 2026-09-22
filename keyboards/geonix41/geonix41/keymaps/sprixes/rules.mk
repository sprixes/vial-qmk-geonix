# Use the Geonix custom EEPROM implementation.
EEPROM_DRIVER = custom

# The vendor Geonix library calls the Vial dynamic-keymap and Raw HID APIs.
VIA_ENABLE = yes
VIAL_ENABLE = yes
VIALRGB_ENABLE = yes
RAW_ENABLE = yes

COMMAND_ENABLE = no
AUDIO_ENABLE = no
BACKLIGHT_ENABLE = no
KEY_LOCK_ENABLE = no
DYNAMIC_MACRO_ENABLE = yes
DEBOUNCE_TYPE = asym_eager_defer_pk

MOUSEKEY_ENABLE = yes
