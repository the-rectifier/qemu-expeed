#!/usr/bin/env bash
# One-time local setup, after installing the system packages listed in README.md:
#   - .venv: the Python packages in pyproject.toml, installed by uv from uv.lock
#   - build/nikon-firmware-tools/Firmware.cs: the firmware unpacker's tables
#   - build/qemu-9.1.0: QEMU with the Nikon machine (via qemu/apply_and_build.sh)
# Safe to re-run. Afterwards: source .venv/bin/activate, or prefix commands with uv run
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT"

# Check the host tools up front, so a missing one is named rather than failing halfway
missing=()
for tool in uv cc ninja pkg-config python3 curl tar \
    arm-none-eabi-gcc mkfs.vfat mcopy exiftool; do
  command -v "$tool" >/dev/null || missing+=("$tool")
done
command -v gdb-multiarch >/dev/null || command -v gdb >/dev/null || missing+=("gdb (with ARM support)")
if [ ${#missing[@]} -gt 0 ]; then
  echo "error: missing tools: ${missing[*]}" >&2
  echo "       install the system packages listed in README.md first" >&2
  exit 1
fi

# Python packages, in .venv so the system Python is left alone
uv sync
uv run python -c "import numpy, rawpy, usb"

# The firmware unpacker tables, from Simeon Pilgrim's Firmware.cs
# https://github.com/simeonpilgrim/nikon-firmware-tools
FIRMWARE_CS=build/nikon-firmware-tools/Firmware.cs
if [ ! -f "$FIRMWARE_CS" ]; then
  echo "downloading $FIRMWARE_CS"
  mkdir -p "$(dirname "$FIRMWARE_CS")"
  curl -fsSL -o "$FIRMWARE_CS.tmp" \
    "https://raw.githubusercontent.com/simeonpilgrim/nikon-firmware-tools/de8019ee30db7fe7bc61e520da289078ae82dcaa/firmware%20decode/firmware%20decode/Firmware.cs"
  mv "$FIRMWARE_CS.tmp" "$FIRMWARE_CS"
fi

# QEMU with the Nikon machine (downloads QEMU on the first run)
./qemu/apply_and_build.sh

echo
echo "setup done. In each new shell: source .venv/bin/activate (or prefix commands with uv run)"
