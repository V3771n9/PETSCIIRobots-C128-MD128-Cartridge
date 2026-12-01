# Kung Fu Flash 1 – v1.55 with Magic Desk 128

Unofficial firmware modification by Per Bengtsson (RetroNynjah), based on Kim Jørgensen's Kung Fu Flash. Successfully tested with PETSCII Robots on real NTSC C128 hardware by Guillermo Allasia.

**Important:** this version removes support for Dinamic cartridges to make room for Magic Desk 128. It is intended for KFF1 only, not KFF2. It is not an official firmware release.

## Downloads

- [Firmware update](KungFuFlash_v1.55.upd) (64 KiB)
- [Corresponding modified source archive](KungFuFlash_v1.55_MD128_source.zip)
- [Original license](LICENSE)
- [SHA-256 checksums](SHA256SUMS.txt)

The update matches the compiled update inside the source ZIP supplied by Per byte for byte. The source snapshot retains the modified source, build scripts and original license notices; private Git metadata and generated build outputs were removed. It has not been independently rebuilt.

## Updating an existing KFF1

1. Keep a copy of the official firmware and review the recovery instructions in the upstream documentation.
2. Copy `KungFuFlash_v1.55.upd` to the microSD card and select it in the KFF launcher.
3. Follow the on-screen instructions; do not interrupt power during the update.
4. To restore Dinamic support, return to an appropriate official KFF1 firmware.

Official firmware and recovery documentation: https://codeberg.org/KimJorgensen/KungFuFlash

Distributed with the permission of Per Bengtsson. See `MD128_SOURCE_NOTE.md` inside the source archive for build details.
