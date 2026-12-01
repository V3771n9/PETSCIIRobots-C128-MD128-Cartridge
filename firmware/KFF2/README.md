# Kung Fu Flash 2 – v2.08 with Magic Desk 128

Unofficial firmware modification by Per Bengtsson (RetroNynjah), based on Kim Jørgensen's Kung Fu Flash 2. Successfully tested with Attack of the PETSCII Robots on real NTSC C128 hardware by Guillermo Allasia.

**For KFF2 only.** Do not install on KFF1. This is not an official Kung Fu Flash release.

## Downloads

- [Firmware update](KungFuFlash_v2.08.upd) (128 KiB)
- [Modified source snapshot](KungFuFlash_v2.08_MD128_source.zip)
- [Original license](LICENSE)
- [SHA-256 checksums](SHA256SUMS.txt)

## Source provenance

The update was supplied directly by Per. The source ZIP is an unmodified archive of his [KFF2 fork](https://codeberg.org/retroninja/KungFuFlash2), with the following commit ID recorded in the ZIP comment:

`1d5a5f2791f41575e36cb403bf8ac838a6ea9fb0`

[View source revision](https://codeberg.org/retroninja/KungFuFlash2/src/commit/1d5a5f2791f41575e36cb403bf8ac838a6ea9fb0)

The snapshot contains the new Magic Desk 128 handler in `firmware/cartridges/c128_magic_desk.c`, its integration in `cartridge.c`, and loader changes. The Dinamic handler is still present and enabled in this source snapshot, unlike the modified KFF1 build.

The archive includes the original build scripts and license notices. It has not been independently rebuilt, and the exact correspondence of this revision to the supplied binary has not been independently established. The binary is distributed unchanged as received from Per.

## Updating an existing KFF2

1. Keep a copy of the official firmware and review the recovery procedure in the upstream documentation.
2. Copy `KungFuFlash_v2.08.upd` to the microSD card and select it in the KFF2 launcher.
3. Follow the on-screen instructions. Do not interrupt power during the update.

Official firmware and recovery documentation: https://codeberg.org/KimJorgensen/KungFuFlash2

Distributed with the permission of Per Bengtsson. See the [firmware overview](../README.md).
