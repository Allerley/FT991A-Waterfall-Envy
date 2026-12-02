# Waterfall Envy: bigger SDR waterfall for the Yaesu FT-991A

A community patch for the FT-991A's **TFT display firmware** (`TFT_AH067M_V02-00.bin`). It compacts the main-screen meter and gives the freed rows to the scope, so the waterfall shows more history. The FT-991A is now a Yaesu legacy model, so this is an attempt to improve it ourselves.

| | Stock | Waterfall Envy (Patch C) |
|---|---|---|
| Meter height | 38 rows | 30 rows |
| Scope frame | 61 rows | 73 rows |
| Spectrum (WATER FALL mode) | 29 rows | 20 rows |
| Waterfall history | 29 rows | **50 rows** |
| Spectrum-only mode | 59 rows | **71 rows** |

Soft keys, frequency digits, mode, clock, status icons and all menus are unchanged. Spectrum rows in WATER FALL mode are reduced to 20, so the trace is a little coarser.

![Waterfall mode mock-up](docs/images/stageC_waterfall.png)

Photos from a real FT-991A running Patch C: WATER FALL mode (first two) and SPECTRUM mode with split active (last).

![Waterfall mode on the radio](docs/images/photo_waterfall.jpg)
![Waterfall mode, strong AM signal](docs/images/photo_waterfall_131.jpg)
![Spectrum mode on the radio](docs/images/photo_spectrum_split.jpg)

## Read this first

- **Use at your own risk.** This modifies firmware for a radio that cost real money. It has been tested on **one** radio only: TFT V02-00, Main V02-07, DSP V01-12, C4FM V04-15.
- The patch only changes the **display board's** firmware. The transmitter and receiver run on separate CPUs (Main and DSP) that this patch does not touch. A bad TFT image should at worst give a blank or garbled screen, and re-flashing the stock file in TFT update mode recovers it (tested). I could not confirm the display board's bootloader behaviour beyond that.
- Nothing here has been verified on an emulator. All analysis was static (reading the firmware's code and image data).
- Keep the stock `TFT_AH067M_V02-00.bin` as your fallback.

## What is in this repo

- `tools/patch_c.py`: the patcher (Python 3, no extra packages).
- `patches/TFT_AH067M_V02-00_C.ips`: the same change as a small IPS patch (256 KB). It contains only the changed bytes, not the whole firmware.
- `tools/ips.py`: applies the IPS patch with no extra packages, and refuses any input that is not the stock file.
- `tools/img10.py`: image codec used by the patcher; keep it next to `patch_c.py`.
- `docs/firmware-notes.md`: firmware structure, addresses, how the patch works.
- `docs/test-results.md`: what was tested and what was seen.
- `docs/test-checklist.pdf`: printable tick-off checklist for your own testing.

**No complete firmware file is included.** Yaesu's firmware is theirs; the IPS patch holds only the bytes that differ. The patcher accepts only the exact stock file (SHA-256 `7df2119ce0d9b9074b1a0720bc20bf6f0189696884b2a8cc069fdf5104582fd4`) and refuses anything else, so you build the patched file from Yaesu's own download.

## How to build the patched file

**Easiest:** download `Waterfall-Envy-Patcher.html`, double-click it, pick Yaesu's original file and click the button. Step-by-step guide with the flashing steps: [docs/QUICKSTART.md](docs/QUICKSTART.md).

**Quickest way (IPS patch).** Download the stock `TFT_AH067M_V02-00.bin` from Yaesu, then run:

```
python3 -I tools/ips.py apply TFT_AH067M_V02-00.bin patches/TFT_AH067M_V02-00_C.ips TFT_AH067M_V02-00_C.bin
```

The script checks the stock file's SHA-256 first and the result's SHA-256 afterwards, and writes nothing if either is wrong. A standard IPS tool such as Floating IPS also works, but it does not check the hashes, so check them yourself. The result is identical to what the patcher below produces.

**Or build it with the patcher:**

1. Download the FT-991A TFT update from Yaesu (the package contains `TFT_AH067M_V02-00.bin` and the TFW tool).
2. Run:
   ```
   python3 -I tools/patch_c.py TFT_AH067M_V02-00.bin TFT_AH067M_V02-00_C.bin
   ```
   The output file is the same size as the input (2,752,528 bytes). Expected SHA-256 of the default build:
   `0f8ef5e32f7c7f25b4d2713621278d74e40151bd6477e7f87feec32a9ea398d6`

## How to flash

The Yaesu flashing tool (TFW) is Windows-only and needs .NET 3.5 and the USB virtual COM driver.

1. Follow the FT-991A manual's TFT update procedure: with the radio off, hold **F(M-LIST) + BAND + MODE** while pressing **POWER**, connect USB, and run TFW.
2. **Do a dry run first**: re-flash the stock file and make sure TFW connects, completes ("TFT firmware update complete") and the radio boots.
3. Flash the patched file. The update takes about 5.5 minutes. Do not let the PC sleep or the radio lose power.
4. Power-cycle and work through `docs/test-checklist.pdf`.

Flash only the TFT file. Do not flash Main or DSP.

## Results so far

See `docs/test-results.md`. In short: flashing, the main screen in both scope modes, all meters (receive and transmit), the soft keys (including SWEEP long press), and the MODE, BAND, function, settings, memory and clock screens all worked. Cosmetic open item: on the function menu, settings menu and memory list the thin frame edge under the meter strip may be taller than stock.

## Help wanted

- Test reports from other radios and firmware versions (please include TFT, Main and DSP versions).
- Photos of any screen that looks wrong, with the screen mode.
- Frequency-digit shrinking and a menu-strip fix are not done yet.

## Licence

Scripts and documentation: MIT (see `LICENSE`). The firmware itself is Yaesu's and is not distributed here. Not affiliated with or endorsed by Yaesu.
