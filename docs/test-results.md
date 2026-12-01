# Test results: Patch C on one FT-991A

Radio: TFT V02-00, Main V02-07, DSP V01-12, C4FM V04-15. Flashed with TFW V01-01 on Windows (COM8). Results come from photos and video taken by the radio's owner.

## Flashing
- Stock `TFT_AH067M_V02-00.bin` re-flashed first as a dry run: completed, radio booted normally.
- Patch C (2,752,528 bytes): about 5.5 minutes, "TFT firmware update complete", radio booted normally.

## Passed
- Main screen in WATER FALL mode (waterfall about 50 rows) and SPECTRUM mode (71 rows); scale labels, grid, R/T markers, centre line and corner labels in place.
- All meters in receive: S, VDD, PO, ALC, SWR, COMP, ID. Short bars drawn in transmit (PO, ALC, SWR, COMP) with light drive only.
- Soft keys: METER (cycles), RF PWR, MIC GAIN (adjusted with MULTI), SWEEP short press and long press (freezes and resumes in both scope modes).
- Other screens: MODE tiles, BAND keypad, F(M-LIST) function menu, MENU/SETUP, memory list, clock settings (touch works), split and A/B swap.

## Notes
- A/B swaps VFO-A and VFO-B contents. The top-left label stays VFO-A, MEM or MT. This is normal FT-991A behaviour.
- A faint diagonal texture in the noise of the waterfall was also visible on stock; strong signals stay vertical, so it is not a geometry fault.
- On the function menu, settings menu and memory list, a thin frame edge and small R/T marker show under the meter strip. It may be taller than stock because the frame-only draw moved up 8 px while the tiles did not. Cosmetic.

## Not tested
- Full-power transmit into a dummy load.
- Other radios, Main/DSP versions or TFT versions.
- Touch hit-areas near the scope edges were not located; touch on the tested screens worked.
