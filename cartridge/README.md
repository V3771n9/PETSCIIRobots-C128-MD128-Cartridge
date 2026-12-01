# Cartridge edition — build instructions

This directory contains the version 1.0 cartridge adaptation, the modified source and original game resources in `fuentes_v1.0/`, Python build tools and a source diff against the original C128 source. The original upstream README and license remain unchanged inside that source directory.

## Requirements

- ACME 0.97 cross-assembler
- Python 3.8 or later (no third-party Python packages)
- VICE x128 or a compatible Magic Desk 128 implementation for testing

## Build on Windows

Run `build_windows.bat`. It searches for ACME on PATH, prompts for its location if needed, and detects a working Python installation. Alternatively:

```bat
build_windows.bat "C:\path\to\acme.exe" "C:\path\to\python.exe"
```

## Build directly with Python

From this directory:

```sh
python build_robots.py build /path/to/acme
```

The `salida/` directory contains `PETSCII_ROBOTS_C128_V1_0_BASIC.crt` (recommended), `PETSCII_ROBOTS_C128_V1_0_EARLY.crt` (alternative), ROM layout maps, a SHA-256 manifest and assembled sources. These generated files are for local testing and are excluded from the public upload. Attach the BASIC CRT in VICE x128 in native C128 mode and reset. No disk image is needed.

## Technical notes

Magic Desk 128 (C128 CRT type 4) uses 16 KiB ROM banks selected at `$DE00`. The build packages the game and all 15 maps into a 512 KiB ROM. A resident routine at `$0E00` transfers data from ROM into the two RAM banks; GAME1 is loaded at RAM1:$1000. Both startup modes are retained, as are the IRQ-mask guards and map checksum checks. The original title artwork is unchanged. A checksum failure or invalid map number produces a red border and `$0DF0=$E1`.

## Optional: recreate the modified sources

```sh
python build_robots.py prepare /path/to/original /path/to/new-directory
python build_robots.py build /path/to/acme --source /path/to/new-directory
```

Use an empty destination directory for `prepare`. `cambios_fuentes.diff` describes the source modifications.

## Model tests

```sh
python test_model.py
```

These are simplified CPU/MMU and CRT structure checks, not a replacement for VICE or real hardware testing. The contributor has reported successful gameplay in VICE and on a real NTSC C128 using both modified KFF1 and KFF2 firmware.

See the [main README](../README.md) for credits and distribution information.
