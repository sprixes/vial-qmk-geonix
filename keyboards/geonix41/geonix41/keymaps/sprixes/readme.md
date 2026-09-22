# Sprixes keymap

This is the seven-layer personal keymap migrated from the existing Sprixes
configuration. Change `keymap.c` or shortcuts in `common.h`, then
build it from the repository root:

```sh
make geonix41/geonix41:sprixes
```

Before the repository has its first commit, append `SKIP_GIT=yes` to the build
command. The output is `geonix41_geonix41_sprixes.bin`.

Mouse preferences and EEPROM allocation live in `config.h`.
`quantum/mousekey.c` provides the shared fractional-inertia implementation so
it can stay synchronized with the Planck configuration. Vendor libraries are
unchanged. Vial remains enabled.

See [the Geonix build guide](../../../../../BUILDING_GEONIX41.md) for layer
access, mouse tuning, tests, and resetting saved Vial settings when loading
new compiled defaults.
