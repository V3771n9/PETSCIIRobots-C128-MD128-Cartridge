# Attack of the PETSCII Robots
## Commodore 128 – Magic Desk 128 Cartridge Edition

**Version 1.0 — source release**

This adaptation runs the original Commodore 128 version entirely from a Magic Desk 128 cartridge in native C128 mode. No disk drive or disk image is required. It retains all 15 maps, the original gameplay, music, graphics and VIC-II/VDC dual-screen support.

### Compatibility

| Platform | Status |
|---|---|
| VICE x128 emulator | Successfully tested |
| Real NTSC Commodore 128 | Successfully tested |
| Real PAL Commodore 128 | Successfully tested by Per Bengtsson |
| Kung Fu Flash 1 (KFF1) | Successfully tested with modified firmware v1.55 |
| Kung Fu Flash 2 (KFF2) | Successfully tested with modified firmware v2.08 |
| Physical Magic Desk 128 cartridge | Successfully tested by Per Bengtsson |

### Real hardware validation

On December 1, 2026, Per Bengtsson (RetroNynjah)
successfully tested the game on a real PAL Commodore 128
using a physical Magic Desk 128 cartridge.

The game loads correctly, a new game can be started,
and the player can move around as expected.

This confirms compatibility with both PAL and NTSC
Commodore 128 hardware, as well as physical Magic Desk 128
cartridges.

Many thanks to Per for his valuable contribution!

### Kung Fu Flash firmware downloads

Magic Desk 128 support was implemented by Per Bengtsson (RetroNynjah).
Both modified firmware versions have been successfully tested on real NTSC C128 hardware.

| Cartridge | Firmware download | Source code |
| --- | --- | --- |
| KFF1 v1.55 MD128 | [Download firmware](firmware/KFF1/KungFuFlash_v1.55.upd?raw=true) | [Source ZIP](firmware/KFF1/KungFuFlash_v1.55_MD128_source.zip?raw=true) |
| KFF2 v2.08 MD128 | [Download firmware](firmware/KFF2/KungFuFlash_v2.08.upd?raw=true) | [Source ZIP](firmware/KFF2/KungFuFlash_v2.08_MD128_source.zip?raw=true) |

**Important:**
- These are unofficial firmware builds, distributed with Per's permission.
- KFF1: Dinamic cartridge support was removed to make room for Magic Desk 128.
- Use only the firmware intended for your cartridge model.

See the [firmware documentation](firmware/README.md) before updating.

### Building

The original upstream files remain in the repository root. The modified cartridge edition and build tools are in [`cartridge/`](cartridge/), with an isolated copy of the source tree to preserve the tested build layout. See the [build instructions](cartridge/README.md) and [source diff](cartridge/cambios_fuentes.diff).

Install Python 3.8 or later and ACME 0.97. On Windows, run `cartridge/build_windows.bat`. The build produces BASIC and EARLY startup variants locally, in `cartridge/salida/`.

### Credits

- Original game: **David Murray (The 8-Bit Guy)**.
- Original C64 REU and C128 ports: **Scott Robison (in memoriam)**.
- C128 cartridge adaptation: **Guillermo Allasia (Argentina)**, assisted by ChatGPT.
- Magic Desk 128 hardware and KFF firmware adaptations: **Per Bengtsson (RetroNynjah)**. Special thanks for providing firmware for NTSC testing.

### Source and distribution

David Murray has granted permission to publish the modified game source. This repository does not distribute compiled game cartridge images or newly assembled game program modules. Existing upstream game resources required for building are retained. Please respect the original distribution conditions and license; unofficial copies for sale are not permitted. The compiled game was submitted privately to David Murray for possible inclusion in his official distribution.

- [Original C128 repository](https://github.com/zeropolis79/PETSCIIRobots-C128)
- [Original README](cartridge/fuentes_v1.0/README.md)
- [Original license](cartridge/fuentes_v1.0/LICENSE)
- [Magic Desk 128 design](https://github.com/RetroNynjah/Magic-Desk-128)
- [RetroNynjah's KFF2 firmware fork](https://codeberg.org/retroninja/KungFuFlash2)
