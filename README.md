# Waterfall Envy: bigger SDR waterfall for the Yaesu FT-991A

## >>> [CLICK HERE: WEB FLASHER / PATCH MAKER](https://m0oai.github.io/FT991A-Waterfall-Envy/) <<<

**Start here.** Open the link above, choose **Lite** or **Full**, pick Yaesu's original `TFT_AH067M_V02-00.bin`, and the page gives you a patched file to save to your computer. Then flash it with Yaesu's TFW tool. Nothing is uploaded and nothing needs installing. Step-by-step: [docs/QUICKSTART.md](docs/QUICKSTART.md).

> Do not click `Waterfall-Envy-Patcher.html` in the file list above. GitHub only shows its source code. Use the link at the top of this page.

Community patches for the FT-991A's **TFT display firmware** (`TFT_AH067M_V02-00.bin`). They compact the main screen and give the freed rows to the scope, so the waterfall shows much more history. The FT-991A is now a Yaesu legacy model, so this is an attempt to improve it ourselves.

There are **three versions**. Pick one.

| | Stock | **Lite** | **Full** | **Classic Spectrum** |
|---|---|---|---|---|
| Waterfall history | 29 rows | **50 rows** | **66 rows** | **57 rows** |
| Spectrum (WATER FALL mode) | 29 rows | 20 rows | 20 rows | 29 rows (as stock) |
| Spectrum-only mode | 59 rows | 71 rows | **87 rows** | **87 rows** |
| Scope frame | 61 rows | 73 rows | 89 rows | 89 rows |
| Meter | 38 rows | 30 rows | 30 rows | 30 rows |
| Frequency digits | stock | stock | **smaller** (last two smaller still) | same as Full |
| Top band (mode, labels, digits) | stock | stock | **tighter**, labels beside the digits | same as Full |
| Soft keys, menus, meters, clock | stock | stock | stock | stock |
| Tested on a real radio | n/a | yes | yes | yes (first report) |

## Which one should I flash?

**Lite** if you want the smallest change. Only the meter is compacted and the scope gets taller. Frequency digits, labels, mode box and everything else look exactly as Yaesu drew them. The waterfall is 50 rows, which is 70% more history than stock.

**Full** if you want the most waterfall. It also shrinks the frequency digits, puts the MULTI-knob label (MCH, DNR, SQL and so on) and the AMP/IPO label beside the digits instead of under them, and pulls the top band up. That buys 16 more waterfall rows, so you get 66 rows, more than double stock. The trade-off is that the main frequency is smaller (still easy to read in the photos below) and the top of the screen looks different from what you are used to.

**Classic Spectrum** is Full with the spectrum kept at its stock height (29 rows) for people who like the spectrum as Yaesu drew it. The extra room all goes to the waterfall, which is 57 rows, almost double stock. Everything else is identical to Full. It has been flashed and checked on one radio so far; see [docs/test-results.md](docs/test-results.md).

All of them can be undone by re-flashing Yaesu's original file, so trying one and moving to another costs you only a flash.

### Lite on the radio

![Waterfall mode mock-up](docs/images/stageC_waterfall.png)
![Waterfall mode on the radio](docs/images/photo_waterfall.jpg)
![Waterfall mode, strong AM signal](docs/images/photo_waterfall_131.jpg)
![Spectrum mode with split active](docs/images/photo_spectrum_split.jpg)

### Full on the radio

HF band waterfall, AM signal, split, memory channel with a name, SPECTRUM mode, settings menu:

![Full: HF waterfall](docs/images/full_hf_waterfall.jpg)
![Full: AM signal](docs/images/full_am_waterfall.jpg)
![Full: split](docs/images/full_split.jpg)
![Full: memory channel](docs/images/full_memory.jpg)
![Full: spectrum-only mode](docs/images/full_spectrum_only.jpg)
![Full: settings menu](docs/images/full_menu.jpg)

## Read this first

- **Use at your own risk.** This modifies firmware for a radio that cost real money. Both versions have been tested on **one** radio only: TFT V02-00, Main V02-07, DSP V01-12, C4FM V04-15.
- The patches only change the **display board's** firmware. The transmitter and receiver run on separate CPUs (Main and DSP) that these patches do not touch. A bad TFT image should at worst give a blank or garbled screen, and re-flashing the stock file in TFT update mode recovers it (tested). I could not confirm the display board's bootloader behaviour beyond that.
- Nothing here has been verified on an emulator. The analysis was static (reading the firmware's code and image data), followed by testing on the radio.
- Keep the stock `TFT_AH067M_V02-00.bin` as your fallback.

## How to make and flash the file

**Easiest:** use the [web flasher / patch maker](https://m0oai.github.io/FT991A-Waterfall-Envy/), pick Lite, Full or Classic Spectrum, pick Yaesu's original file and click the button. It runs in your browser, never uploads your file and checks both the input and the result (it only counts visits and which version is picked, see Privacy below). (Offline, you can also download `Waterfall-Envy-Patcher.html` and double-click it.) Step-by-step guide including the flashing: [docs/QUICKSTART.md](docs/QUICKSTART.md).

**Command line (IPS patch).** Download the stock `TFT_AH067M_V02-00.bin` from Yaesu, then:

```
python3 -I tools/ips.py apply TFT_AH067M_V02-00.bin patches/TFT_AH067M_V02-00_Lite.ips TFT_AH067M_V02-00_Lite.bin
python3 -I tools/ips.py apply TFT_AH067M_V02-00.bin patches/TFT_AH067M_V02-00_Full.ips TFT_AH067M_V02-00_Full.bin
python3 -I tools/ips.py apply TFT_AH067M_V02-00.bin patches/TFT_AH067M_V02-00_ClassicSpectrum.ips TFT_AH067M_V02-00_ClassicSpectrum.bin
```

The script checks the stock file's SHA-256 first and the result's afterwards, and writes nothing if either is wrong. A standard IPS tool such as Floating IPS also works, but it does not check the hashes, so check them yourself.

**Or build with the patcher scripts** (same result as the IPS files):

```
python3 -I tools/patch_lite.py TFT_AH067M_V02-00.bin TFT_AH067M_V02-00_Lite.bin
python3 -I tools/patch_full.py TFT_AH067M_V02-00.bin TFT_AH067M_V02-00_Full.bin
python3 -I tools/patch_full.py TFT_AH067M_V02-00.bin TFT_AH067M_V02-00_ClassicSpectrum.bin 29
```

Output files are 2,752,528 bytes, the same size as the input. Expected SHA-256:

| Version | SHA-256 |
|---|---|
| Stock (input) | `7df2119ce0d9b9074b1a0720bc20bf6f0189696884b2a8cc069fdf5104582fd4` |
| Lite | `0f8ef5e32f7c7f25b4d2713621278d74e40151bd6477e7f87feec32a9ea398d6` |
| Full | `0b0c101f5e100340c21b9ecc0b7c5e39292d12d580d8ea0d79f9afa9e35eff01` |
| Classic Spectrum | `8be572e91eed87a17448813f630b6171de7fa5d8980527d0851eca5f56fceba4` |

### Flashing

Yaesu's flashing tool (TFW) is Windows-only and needs .NET 3.5 and the USB virtual COM driver.

1. Follow the FT-991A manual's TFT update procedure: with the radio off, hold **F(M-LIST) + BAND + MODE** while pressing **POWER**, connect USB, and run TFW.
2. **Do a dry run first**: re-flash the stock file and make sure TFW connects, completes ("TFT firmware update complete") and the radio boots.
3. In TFW use the browse button, pick the patched file and flash it. It takes about 5.5 minutes. Do not let the PC sleep or the radio lose power.
4. Power-cycle and work through `docs/test-checklist.pdf`.

Flash only the TFT file. Do not flash Main or DSP.

## Things that look odd but are stock behaviour

- The **CLAR** label and **0 Hz** are always drawn in VFO mode. The small green RX/TX icon under CLAR shows whether the clarifier is on. In **Lite**, the CLAR label overlaps the VFO-B block when split is on (as on stock). In Full the CLAR readout is hidden in split.
- The label beside the frequency (**MCH**, **GRP**, **DNR**, **SQL** ...) shows what the MULTI knob currently controls. It is not an on/off indicator, so it stays on MCH until you pick another function in the F menu.
- In memory mode the second row repeats the memory frequency instead of showing 0 Hz.

## Known cosmetic items

- On the function menu, settings menu and memory list, a thin strip of scale ticks shows between the meter and the buttons. It is probably the edge of the taller scope box. Harmless.
- In **Lite** and **Full**, spectrum rows in WATER FALL mode are reduced from 29 to 20, so the spectrum trace is a little coarser. **Classic Spectrum** keeps the stock 29.

## Frequently asked questions

**Does it work on the original FT-991 (not the A)?** No. The patches are byte-exact edits to the FT-991A display firmware, and the original FT-991 has different firmware and no waterfall mode. The patcher refuses any file that is not the exact FT-991A `TFT_AH067M_V02-00.bin`, so it cannot produce a file for another radio.

**Will it work on my regional model (USA, EU, Japan ...)?** Probably, if the radio is on TFT V02-00, because band plans and region settings live in the Main and DSP firmware, not in the display firmware. It has only been tested on one UK radio. If the patcher accepts your stock file, it is the same file the patches were built from. Reports from other regions are welcome (see Help wanted).

**Which TFT version do I need?** V02-00 (shown on the radio's version screen). Update to Yaesu's V02-00 first if you are on an older one.

**Does it change Main, DSP or C4FM firmware, or my settings?** No. Only the TFT (display) firmware is replaced. Never flash Main or DSP with these files.

**Can I go back to stock?** Yes. Flash Yaesu's original `TFT_AH067M_V02-00.bin` again in TFT update mode. Keep that file safe.

**Can the scope span be made wider than 1 MHz?** No. The span and the scope data come from the radio's Main and DSP side; the display firmware only draws what it is sent. The labels and span steps are fixed there.

**Can it show the radio's internal temperature?** No. The radio has temperature sensors for fan control and power foldback, but Yaesu's CAT manual has no temperature command and the display cannot show a value it is not sent.

**Can I switch spectrum and waterfall faster?** Today, use the radio's SCP DISPLAY MODE menu item (menu 115 on the tested radio; check the number on your own screen). A one-touch toggle on the radio itself is not built yet. Over CAT the same setting is `EX1150;` (spectrum) and `EX1151;` (waterfall); this has not been tested on a real radio yet.

**Can I add more soft keys or CAT commands from the radio's F menu?** Not at the moment. CAT commands only come from an external computer, and the F-menu buttons are supplied by the Main firmware.

**Can the settings menu show more rows?** No. The menu shows three rows because Main sends exactly three per page and the display draws a fixed three. Moving the list up would only leave empty space. A fourth row would need a change to the Main firmware, which this project does not touch.

**Can the waterfall be made even taller?** Not much further without giving up more of the main screen. Full already gives the scope 89 rows against 61 on stock.

**Is this supported by Yaesu?** No. It is an independent community project, provided as is. Flashing is at your own risk (see Read this first).

## What is in this repo

- `Waterfall-Envy-Patcher.html`: the one-page browser patcher (Lite, Full and Classic Spectrum).
- `patches/*.ips`: the changes as small IPS patches (about 256 KB and 274 KB). They hold only the changed bytes, not the firmware.
- `tools/patch_lite.py`, `tools/patch_full.py`: the patchers (Python 3, no extra packages; keep `img10.py` beside them).
- `tools/ips.py`: applies an IPS patch and refuses any input that is not the stock file.
- `tools/make_patcher_html.py`: rebuilds the browser patcher from the IPS files.
- `docs/QUICKSTART.md`: the simple make-and-flash guide.
- `docs/firmware-notes.md`: firmware structure, addresses, how the patches work.
- `docs/test-results.md`: what was tested and what was seen.
- `docs/test-checklist.pdf`: printable tick-off checklist for your own testing.

**No complete firmware file is included.** Yaesu's firmware is theirs; the IPS patches hold only the bytes that differ. The tools accept only the exact stock file and refuse anything else, so you build the patched file from Yaesu's own download.

## Help wanted

- Test reports from other radios and firmware versions (please include TFT, Main and DSP versions and which version you flashed).
- Photos of any screen that looks wrong, with the screen mode.
- Ideas for quick-access buttons in the blank F-menu slots.

## Privacy

The web patcher runs in your browser and your firmware file is never uploaded. The page does use [GoatCounter](https://www.goatcounter.com/), a cookie-free analytics service that records no personal data, to count visits and how many Lite, Full and Classic Spectrum files are made. Nothing else is sent. If you prefer no counting, use the offline route: download `Waterfall-Envy-Patcher.html` and open it with no internet connection, or use `tools/ips.py` from the command line.

## Licence

Scripts and documentation: MIT (see `LICENSE`). The firmware itself is Yaesu's and is not distributed here. Not affiliated with or endorsed by Yaesu.
