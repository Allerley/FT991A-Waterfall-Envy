# Rebuilds docs/test-checklist.pdf (needs reportlab). Run from the repo root: python3 -I tools/make_checklist.py
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, KeepTogether
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import mm
ss=getSampleStyleSheet()
T=ParagraphStyle('t',parent=ss['Title'],fontSize=18,spaceAfter=2)
H=ParagraphStyle('h',parent=ss['Heading2'],fontSize=11.5,spaceBefore=8,spaceAfter=3,textColor=colors.HexColor('#1a3a5c'))
N=ParagraphStyle('n',parent=ss['Normal'],fontSize=9.5,leading=11.5)
S=ParagraphStyle('s',parent=N,fontSize=8.5,textColor=colors.HexColor('#444444'))
secs=[
("A. Before flashing",[
"Keep the stock TFT_AH067M_V02-00.bin and check TFW can load it",
"Patched file hash: Lite starts 0f8ef5e3..., Full starts 0b0c101f...",
"Flash the TFT file only (not Main or DSP)",
"Stable PC (.NET 3.5, USB COM driver), short good USB cable, no PC sleep, stable radio power",
"Dry run: enter update mode (hold F(M-LIST)+BAND+MODE, press POWER) and check TFW connects",
"Photograph the current main screen and Version screen (TFT V02-00)"]),
("B. Flash",[
"Flash the patched file without interruption",
"Power-cycle: radio starts. If blank or garbled, STOP and re-flash stock in update mode"]),
("C. Main screen - unchanged in Lite (Full changes the top band, see D2)",[
"Large frequency readout (Lite: as stock)","Mode indicator (LSB, USB, FM ...)","Clock",
"VFO-B / clarifier area","Status icons (TUNER, ATT, AMP ...) switch on and off"]),
("D. Main screen - changed (check closely)",[
"S-meter scale: leading \"0\" visible, no cut-off numbers or stray bars",
"Secondary meter scale: PO, ALC, SWR, COMP while transmitting; no stale pixels",
"Spectrum trace: 20 rows in waterfall mode; spectrum-only 71 rows (Lite) or 87 rows (Full); inside frame; labels and R/T markers correct",
"Waterfall history: 50 rows (Lite) or 66 rows (Full), was 29; scrolls cleanly with a real signal; paints to the bottom; no overwrite of frame or soft keys"]),
("D2. Full only - top band",[
"Main frequency digits smaller, level and readable; decimal point in place","Last two digits smaller than the others and sitting on the same baseline","Frequency in VFO-A, VFO-B, memory and memory-tune modes (digits right, no clipping)","Named memory channel: tag text above the digits, no collision","MULTI-knob label (MCH, GRP, DNR, SQL ...) beside the digits; changes when you pick another function in the F menu","AMP/IPO label and the MIC gauge (transmit) sit beside the digits, nothing overlaps","Split on: VFO-B row, its mode box and SPLIT label correct; CLAR not drawn over them","VFO mode second row shows CLAR and 0 Hz; memory mode second row repeats the frequency (stock behaviour)"]),
("E. Soft keys - unchanged, touch still works",[
"METER (cycles meter, redraws cleanly)","RF PWR","MIC GAIN","SWEEP short press","SWEEP long press"]),
("F. Other screens - not changed on purpose (may share images). Do first: MODE, F(M-LIST), keyboard",[
"Operating modes (MODE): LSB, USB, FM, AM, CW tiles; check scope area behind",
"Frequency keyboard (BAND, frequency entry): numbers, decimal, CE, ENT, step keys",
"Function menu (F(M-LIST)): tiles, BACK, FWD",
"Settings menu (MENU/SETUP): SELECT, ENTER, BACK",
"Memory list and memory check screens",
"Clock settings (hold MENU/SETUP, TIME/DATE): numeric entry and confirm"]),
]
st=[Paragraph("FT-991A Waterfall Envy - Test Checklist (Lite, Full and Classic Spectrum)",T),
Paragraph("TFT firmware TFT_AH067M_V02-00 (Waterfall Envy Lite, Full or Classic Spectrum; write which one below). Tick PASS or FAIL; note details and take a photo of any fault, saying the screen mode (waterfall, spectrum-only, transmitting).",S),Spacer(1,4)]
n=0
for title,items in secs:
    rows=[["#","","Check","Notes"]]
    for it in items:
        n+=1
        rows.append([str(n),"PASS [  ]  FAIL [  ]",Paragraph(it,N),""])
    t=Table(rows,colWidths=[8*mm,34*mm,92*mm,46*mm])
    t.setStyle(TableStyle([('FONTSIZE',(0,0),(-1,-1),8.5),('GRID',(0,0),(-1,-1),0.4,colors.grey),
     ('BACKGROUND',(0,0),(-1,0),colors.HexColor('#e6edf5')),('VALIGN',(0,0),(-1,-1),'MIDDLE'),
     ('TOPPADDING',(0,0),(-1,-1),4),('BOTTOMPADDING',(0,0),(-1,-1),4)]))
    st.append(KeepTogether([Paragraph(title,H),t]))
st+= [Spacer(1,8),Paragraph("Residual risk: not run on hardware or an emulator; display-board recovery from a bad image is unconfirmed. Main and DSP CPUs are untouched. Touch hit-areas near the scope edges were not located.",S),
Spacer(1,6),Paragraph("Version: Lite [  ]  Full [  ]   Date: ____________   Radio serial: ____________   Overall result:  PASS [  ]   FAIL [  ]",N)]
SimpleDocTemplate('docs/test-checklist.pdf',pagesize=A4,leftMargin=14*mm,rightMargin=14*mm,topMargin=12*mm,bottomMargin=12*mm).build(st)
print(n)
