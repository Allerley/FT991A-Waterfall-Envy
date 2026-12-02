# Test results

Radio: TFT V02-00, Main V02-07, DSP V01-12, C4FM V04-15. Flashed with TFW V01-01 on Windows (COM8). Results come from photos and video taken by the radio's owner. One radio only.

## Waterfall Envy Lite

### Flashing
- Stock `TFT_AH067M_V02-00.bin` re-flashed first as a dry run: completed, radio booted normally.
- Lite (2,752,528 bytes): about 5.5 minutes, "TFT firmware update complete", radio booted normally.

### Passed
- Main screen in WATER FALL mode (waterfall about 50 rows) and SPECTRUM mode (71 rows); scale labels, grid, R/T markers, centre line and corner labels in place.
- All meters in receive: S, VDD, PO, ALC, SWR, COMP, ID. Short bars drawn in transmit (PO, ALC, SWR, COMP) with light drive only.
- Soft keys: METER (cycles), RF PWR, MIC GAIN (adjusted with MULTI), SWEEP short press and long press (freezes and resumes in both scope modes).
- Other screens: MODE tiles, BAND keypad, F(M-LIST) function menu, MENU/SETUP, memory list, clock settings (touch works), split and A/B swap.

## Waterfall Envy (Full)

### Flashing
- Flashed over Lite with TFW (browse button, file picked from the PC's files): completed and the radio booted normally. Several intermediate builds were flashed during development; the final build is the one in `patches/TFT_AH067M_V02-00_Full.ips`.

### Passed
- Main screen in WATER FALL mode: waterfall 66 rows, spectrum 20 rows, signals paint cleanly to the bottom of the frame on HF, VHF/UHF FM and AM; centre marker and R/T markers in place.
- SPECTRUM mode: trace fills the 87-row frame, grid and markers correct.
- Frequency digits at the smaller size: main digits, decimal point and the last two (smaller) digits level on the baseline, in VFO and memory modes, including a named memory channel (tag drawn above the digits, no collision).
- Split: VFO-B row and its LSB/mode box correct; CLAR label not drawn over it.
- MULTI-knob label beside the digits follows the selected function (checked MCH and GRP).
- Soft keys, F(M-LIST) function menu (CH1 to CH5, MEM, METER row) and the settings menu (114 to 116) drawn correctly.
- HF screens with AMP/IPO label and the C-U mode box.

### Notes
- The CLAR label and 0 Hz are drawn all the time in VFO mode and the small green RX/TX icon shows the clarifier state. This is stock behaviour.
- In memory mode the second row repeats the memory frequency instead of showing 0 Hz. Not compared against stock.
- The label beside the digits is the current MULTI-knob function (MCH, GRP, DNR ...). Pressing MCH in the F menu selects it; it is not an on/off state.
- A/B swaps VFO-A and VFO-B contents. The top-left label stays VFO-A, MEM or MT. This is normal FT-991A behaviour.
- A faint diagonal texture in the noise of the waterfall was also visible on stock; strong signals stay vertical, so it is not a geometry fault.
- On the function menu, settings menu and memory list, a thin strip of scale ticks shows between the meter and the buttons. Cosmetic.

## Waterfall Envy Classic Spectrum

Flashed and checked on one FT-991A (TFT V02-00, Main V02-07): the main screen in memory-tune mode with clarifier on, DNR label, AMP1 label, scope in WATER FALL mode looked correct. The spectrum grid and trace fill the stock-height area, the divider sits in the right place and the waterfall fills the rest of the frame. Other screens (split, VFO, spectrum-only, menus) have not yet been checked with this version. It is Full with the spectrum left at its stock 29 rows (waterfall 57 rows). Built with `python3 -I tools/patch_full.py STOCK.bin OUT.bin 29`. Same checks as Full apply, plus: spectrum grid and trace fill the 29-row area, the divider line and waterfall start in the right place, and the waterfall scrolls cleanly to the bottom of the frame.

## Not tested (any version)
- Full-power transmit into a dummy load with Full.
- Other radios, Main/DSP versions or TFT versions.
- Touch hit-areas near the scope edges were not located; touch on the tested screens worked.
- Every possible header text on the main screen (the header-text function could in theory collide with the Full digits).
