# Attack of the PETSCII Robots
## Commodore 128 – Magic Desk 128 Cartridge Edition

**Version 1.0 — source release**

This adaptation runs the original Commodore 128 version entirely from a Magic Desk 128 cartridge in native C128 mode. No disk drive or disk image is required. It retains all 15 maps, the original gameplay, music, graphics and VIC-II/VDC dual-screen support.

### Compatibility

| Platform | Status |
| --- | --- |
| VICE x128 | Successfully tested |
| Real NTSC C128 with Kung Fu Flash (KFF1) | Successfully tested with RetroNynjah's modified firmware |
| Real NTSC C128 with Kung Fu Flash 2 (KFF2) | Successfully tested with RetroNynjah's modified firmware |
| Physical Magic Desk 128 cartridge | Full game not yet tested on this implementation |
| Real PAL C128 | Full game not yet tested by the contributor |

The original KFF2 v2.07 firmware did not support this cartridge type. The modified KFF1 firmware adds Magic Desk 128 at the expense of Dinamic cartridge support. The modified firmware and its corresponding source code are not included in this initial source release.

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
