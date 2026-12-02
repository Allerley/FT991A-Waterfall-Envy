# Quick start: make and flash the file (about 10 minutes plus the 5-minute flash)

You need a Windows PC, the radio's USB cable, and Yaesu's own FT-991A TFT update download.
This only changes the radio's **display** firmware. **Keep Yaesu's original file** so you can always put things back.

## Part 1: make the patched file

1. Download Yaesu's FT-991A TFT update from the Yaesu website and unzip it. Inside is a file called `TFT_AH067M_V02-00.bin`.
2. Open the **[web flasher / patch maker](https://m0oai.github.io/FT991A-Waterfall-Envy/)** in your browser. Your file is never uploaded and nothing is installed. The page only counts visits and which-version picks (no cookies, no personal data). (No internet on the PC? Download `Waterfall-Envy-Patcher.html` from the repository and double-click it instead.)
3. Pick the version you want: **Lite** (smallest change, waterfall 50 rows), **Full** (smaller digits and tighter top band, waterfall 66 rows), or **Classic Spectrum** (same as Full but the spectrum keeps its stock height, waterfall 57 rows; not yet tested on a radio).
4. Click **Choose file** and pick Yaesu's `TFT_AH067M_V02-00.bin`.
5. Click **Make patched file**. The page checks that your file is Yaesu's original and that the result is correct, then downloads a new file, for example `TFT_AH067M_V02-00_Lite.bin`, `_Full.bin` or `_ClassicSpectrum.bin`.

If the page says it is not Yaesu's original file, you have the wrong file or a modified one. Download Yaesu's update again.

## Part 2: flash it

1. First do a **dry run with Yaesu's original file** and make sure the radio updates and boots normally.
2. Follow the radio manual's TFT update steps. With the radio off, hold **F(M-LIST) + BAND + MODE** while pressing **POWER**, connect USB, and start Yaesu's TFW tool.
3. In TFW click the **browse** button, pick the **patched** file you made in Part 1 (it can be in your Downloads folder, no renaming or copying needed) and flash it. It takes about 5.5 minutes. Don't let the PC sleep or the radio lose power.
4. When TFW says the update is complete, the radio restarts with the new layout.

Flash only the TFT file. Never flash Main or DSP with these files.

## If something looks wrong

Repeat Part 2 with Yaesu's **original** file (or the Lite file, if you want to go back to the smaller change). That puts the display back as it was.

## Don't have a Windows browser handy?

Any modern browser works (Chrome, Edge, Firefox, Safari). Or, if you have Python, `tools/ips.py` does the same job from the command line, see the README.
