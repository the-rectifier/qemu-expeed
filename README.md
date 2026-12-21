# qemu-expeed

<!-- Repeated in docs/_templates/footer.html -->
> [!IMPORTANT]
> **Disclaimer**:
> This project is not, in any way whatsoever,
> affiliated to, endorsed by or supported by any of the following entities:
> Nikon Corporation, Socionext Inc., Sony Group Corporation,
> or the QEMU project.
> In case of legal questions about this project,
> [please contact the lead author here](mailto:legal@arnebaeyens.com).

> [!NOTE]
> NIKON, EXPEED, Picture Controls, VR, NEF and Z 6II
> are trademarks or registered trademarks of Nikon Corporation.

A QEMU emulator of the Nikon Z 6II digital camera
and its dual Expeed 6 SoC processors,
capable of running firmware version 1.70 with basic functionality operational
(live view, menu navigation, image playback, stills capture etc.).
You're welcome to use this emulator to study the camera's workings.

Some emulator screenshots, to provide an idea of the current state:

![Row of three emulator screenshot images, showing content similar to that a Nikon Z 6II camera shows on its rear display](
   https://files.arnebaeyens.com:2202/qemu-expeed/screenshot_row.webp)

To run the emulator, you'll need a Z 6II firmware update file version 1.70,
which you should bring yourself.
(For legal reasons, this repo does not include the Nikon firmware or parts thereof.)

You also find a DOOM port,
including the required cross-compilation set up
and a tool to run it on your own camera.
Be warned that doing so may irreversibly damage your camera,
and that doing so is entirely at your own risk.

**Documentation: [qemu-expeed.arnebaeyens.com](https://qemu-expeed.arnebaeyens.com/)**
[![GitHub actions docs badge](
    https://github.com/abaeyens/qemu-expeed/actions/workflows/docs.yml/badge.svg?branch=main)](https://qemu-expeed.arnebaeyens.com)

## Functionality status
Last updated 2026-11-08

| Subject                 | Works ? |
| ----------------------- | ------- |
| photo live view | yes, including i-menu |
| buttons and dials | yes (through keyboard) |
| menus | yes |
| photo playback | yes |
| video live view | partially, has flickering |
| second Expeed develop | yes |
| card slots | XQD and SD |
| stills capture | silent shutter only |
| saving JPEGs and NEFs | yes |
| video recording | partially, file has empty frames |
| live view zoom | partially, zooming out may crash |
| Picture Controls | partially |
| white balance | partially (not accurate) |
| auto exposure | partially (not accurate) |
| audio | internal speaker |
| EVF | no |
| HDMI output | no |
| autofocus | no |
| lens | no |
| VR | no |


## Quick start
The following instructions assume you have a **Linux machine**.
You'll need about 6 GB of free disk space (plus about 5 GB per memory dump, if you take any).
We currently do not support other OSes.

Steps:
1. Install the system packages.
   On Arch Linux:
   ```sh
   sudo pacman -S --needed base-devel git curl python uv ninja pkgconf \
       glib2 pixman gtk3 libxkbcommon libjpeg-turbo libpng dtc zlib \
       arm-none-eabi-gcc arm-none-eabi-newlib gdb \
       dosfstools mtools perl-image-exiftool clang graphviz
   ```
   On Ubuntu 24.04 / Debian:
   ```sh
   sudo apt install build-essential git curl python3 ninja-build pkg-config \
       libglib2.0-dev libpixman-1-dev libgtk-3-dev libxkbcommon-dev libjpeg-turbo8-dev libpng-dev \
       libfdt-dev zlib1g-dev \
       gcc-arm-none-eabi libnewlib-arm-none-eabi gdb-multiarch \
       dosfstools mtools libimage-exiftool-perl clang-format graphviz
   ```
   and install [uv](https://docs.astral.sh/uv/getting-started/installation/),
   which manages the Python packages.

2. In a directory of your choice, clone the repository and run the setup script.
   It creates a Python venv in `.venv` with `uv sync`, fetches the firmware unpacker tables,
   and downloads, patches and builds QEMU in `build/qemu-9.1.0` (this tends to take several minutes):
   ```sh
   git clone https://github.com/abaeyens/qemu-expeed.git
   cd qemu-expeed
   git submodule update --init --recursive

   ./setup.sh
   source .venv/bin/activate
   ```
   Activate the venv in each new shell,
   or instead prefix commands with `uv run` (e.g. `uv run ./scripts/emu/run_emulator.sh`).
   After changing the sources in `qemu/`, rebuild with `./qemu/apply_and_build.sh`.

3. To simulate the sensor, we need a raw picture (NEF).
   Arne provides one of his pictures (`canoe.NEF`), download it by running
   ```sh
   ./sample_pictures/fetch_pictures.sh
   ```

Continue by following the guides
[Building flash images](docs/build_flash_images.rst)
and [Running the emulator](docs/run_emulator.rst).
You may also want to read
[DOOM in the emulator](docs/run_doom_in_emulator.rst)
and [How to run DOOM on a real camera](docs/run_doom_on_camera.md).

### Memory dumps
While the emulator runs, you can snapshot it from another terminal:
```sh
./scripts/emu/run_emulator.sh dump
```
The two Expeeds each run their own T-Kernel in their own physical address space,
so this writes one ELF core per Expeed, taken at the same instant:
`out/run_emulator/dumps/<time>-mas.elf` (the master, which runs the camera's main firmware and most I/O)
and `<time>-sla.elf` (the slave),
each with that Expeed's RAM and the registers of every vCPU.
It needs `fossil_dumper.py`
(set `FOSSIL_DUMPER=<path>` if it is not at `~/dev/research/tools/fossil_dumper.py`).
See [Running the emulator](docs/run_emulator.rst#memory-dumps) for details.

## Documentation
You find the documentation served on
[qemu-expeed.arnebaeyens.com](https://qemu-expeed.arnebaeyens.com/),
with the sources in `docs/`.

I write documentation mostly by hand, which means it takes time.
You can expect it to grow slowly over the coming months.
In the meantime, if you've a particular question, please just ask.


## Contributing
For large changes, please first open an issue
or [send an email](mailto:mail@arnebaeyens.com)
such that we can coordinate our efforts and ease the PR review.

Most of the current C code has been generated with LLMs and is slop.
I'll be cleaning this out part by part, which will take time.
The documentation, like this README, is mostly handwritten.
In your commit messages, please indicate which parts of the diff
where mostly or fully written with LLMs.
(See this repo's commit messages for examples.)
Please no "Co-authored-by \<LLM name\>"
stochastic parrot anthropomorphisation/advertisement.


## Licence
GPL-2.0-or-later: see [COPYING](https://github.com/abaeyens/qemu-expeed/blob/main/COPYING) and the header of each file.

Concerning the Wonder Lantern project,
which also does reverse engineering on Nikon cameras:
this project is independent from Wonder Lantern
and did not copy any material or findings from them.
