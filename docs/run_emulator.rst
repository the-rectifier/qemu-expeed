Running the emulator
====================

To launch the emulator, follow the following five steps:

1. Follow the instructions in :doc:`README.md <index>`
   to set up your machine, build the emulator
   and download the sample raw pictures.

2. Prepare the flash images, see :doc:`build_flash_images`.
   The emulator will treat these images like plain flash,
   and therefore these images must be bootable and complete
   (in particular, an extracted firmware update on its own does not suffice).

3. Launch the emulator:

   .. code-block:: sh

      FLASH=<flash image> ./scripts/emu/run_emulator.sh

   Set ``FLASH`` to the image the master Expeed should boot from.
   The slave Expeed is currently hardcoded to boot
   from the unpacked slave firmware named ``out/eg1850_sla_01700``,
   and ``run_emulator.sh`` takes care of prepending a stand-in bootloader.
   See :source:`scripts/emu/run_emulator.sh` for usage documentation.

4. A window opens; after about one minute it shows live view.
   **Wait about one minute more until the terminal prints in red
   the message "boot completed".**
   If the display remains black for more than five minutes,
   press :kbd:`Ctrl+C` to exit and go back to step 3 to retry.

5. The emulator is now ready for interaction.
   The keyboard acts as the camera's buttons.

   - Press :kbd:`F1` in the window to print the button and dial to keyboard key mapping.
     Some important ones:
     MENU: :kbd:`M`, shutter: :kbd:`Shift` and :kbd:`S`, i-menu: :kbd:`I`,
     multi selector: arrow keys.
   - The emulator runs slower than real time,
     and as a result actions that are instant on the real camera
     tend to take several seconds on the emulated one.

Memory dumps
------------

While the emulator runs (after "boot completed"), take a snapshot from another terminal:

.. code-block:: sh

   ./scripts/emu/run_emulator.sh dump

The two Expeeds each run their own SMP T-Kernel in their own physical address space,
so this writes one ELF core per Expeed, both from the same instant:
``out/run_emulator/dumps/<time>-mas.elf`` (master, vCPUs 0-1)
and ``<time>-sla.elf`` (slave, vCPUs 2-3).
Each holds that Expeed's RAM at the physical addresses its own cores use,
including its 256 MiB LLI window onto the other's RAM at 0x40000000,
and the registers of all vCPUs.
Memory-mapped I/O and the master's flash (which it runs from) are recorded in the memory map without data;
the flash contents are the ``FLASH`` image itself.
The emulator pauses for the dump (about a minute, some 5 GB in all) and then carries on.

This needs `fossil_dumper.py`, looked for at ``~/dev/research/tools/fossil_dumper.py``;
set ``FOSSIL_DUMPER=<path>`` to use another.
If you passed an ``OUTDIR`` to ``run_emulator.sh``, pass the same one: ``run_emulator.sh dump OUTDIR``.
