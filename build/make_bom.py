"""Generate the bill of materials workbook and CSV.

Prices are intentionally left as 'TBD' because no purchase invoices were
available; the workbook is structured so they can be filled in later without
changing formulas or layout.
"""
import csv
import os

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table, TableStyleInfo

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT_XLSX = os.path.join(ROOT, "hardware", "bom", "BILL_OF_MATERIALS.xlsx")
OUT_CSV = os.path.join(ROOT, "hardware", "bom", "BILL_OF_MATERIALS.csv")

NAVY = "1F2A37"
HEAD = "2C3E50"
BAND = "F2F5F8"
TBD = "F6E7D7"

# Reference, Qty, Value / Part, Package, Description, Notes
ITEMS = [
    ("U1", 1, "74147", "DIP-16", "10-line to 4-line priority encoder",
     "Keypad encoder; active-low BCD outputs; inputs 1-9 only"),
    ("U2", 1, "74LS04", "DIP-14", "Hex inverter",
     "4 gates invert BCD; 1 gate inverts the debounced key signal"),
    ("U3", 1, "7447", "DIP-16", "BCD to 7-segment decoder/driver",
     "Active-low open-collector outputs; common-anode display"),
    ("U4", 1, "74LS20", "DIP-14", "Dual 4-input NAND gate",
     "Any-key detector; second gate unused, inputs tied HIGH"),
    ("U5", 1, "74LS14", "DIP-14", "Hex Schmitt-trigger inverter",
     "Debounce, edge conditioning, one-shot inversion"),
    ("U6", 1, "NE555", "DIP-8", "Precision timer",
     "Monostable, 110 ms load pulse"),
    ("U7", 1, "74LS393", "DIP-14", "Dual 4-bit binary counter",
     "Digits entered and DONE flag; second counter unused"),
    ("U8", 1, "74LS139", "DIP-16", "Dual 2-to-4 line decoder",
     "Register select; second decoder disabled"),
    ("U9-U12", 4, "74LS173", "DIP-16", "4-bit D register, 3-state outputs",
     "Code storage, one register per digit"),
    ("U13-U14", 2, "74LS688", "DIP-20", "8-bit identity comparator",
     "16-bit code comparison in two bytes"),
    ("U15", 1, "74LS00", "DIP-14", "Quad 2-input NAND gate",
     "Combines the two equality outputs"),
    ("U16", 1, "74LS08", "DIP-14", "Quad 2-input AND gate",
     "Clock gating and match/alarm qualification"),
    ("U17", 1, "ULN2003A", "DIP-16", "7-channel Darlington sink driver",
     "Relay, buzzer and LED driver; 4 channels used"),
    ("DS1", 1, "5161AS", "0.56 in", "7-segment display, common anode",
     "Check polarity before purchase: must be common anode"),
    ("K1", 1, "FTR-LYCA005 / SRD-05VDC-SL-C", "PCB relay", "5 V SPDT relay, 5 A contacts",
     "Coil approx. 125 ohm, 40 mA; NO contact used for fail-secure wiring"),
    ("BZ1", 1, "5 V active buzzer", "12 mm", "Magnetic buzzer with built-in driver",
     "Draws <= 30 mA"),
    ("D1", 1, "1N4007", "DO-41", "Rectifier diode",
     "Series reverse-polarity protection at the 9 V input"),
    ("D2", 1, "1N4007", "DO-41", "Rectifier diode",
     "Relay coil flyback protection"),
    ("D3", 1, "LED green 5 mm", "T-1 3/4", "Status LED, unlocked",
     "Series resistor R20"),
    ("D4", 1, "LED red 5 mm", "T-1 3/4", "Status LED, wrong code",
     "Series resistor R21"),
    ("D5", 1, "LED green 5 mm", "T-1 3/4", "Power indicator",
     "Series resistor R22"),
    ("S1-S9", 9, "Tactile switch 6x6 mm", "THT", "Keypad keys 1-9",
     "Momentary, normally open"),
    ("S10", 1, "Tactile switch 6x6 mm", "THT", "Reset button",
     "Active-high reset to the registers and counter"),
    ("SW1", 4, "4-way DIP switch", "DIP-8", "Password setting, 16 bits",
     "One 4-way switch per digit; bit = 1 when closed"),
    ("SW2", 1, "SPST slide switch", "THT", "Power switch",
     "Rated >= 500 mA"),
    ("VR1", 1, "L7805CV", "TO-220", "5 V linear regulator",
     "Heatsink required at the estimated 0.3 A load"),
    ("HS1", 1, "TO-220 clip-on heatsink", "-", "Regulator heatsink",
     "Thermal resistance <= 20 degC/W"),
    ("R1-R9", 9, "10 kohm 0.25 W", "Axial", "Keypad pull-up resistors",
     "1% or 5%"),
    ("R10", 1, "10 kohm 0.25 W", "Axial", "Debounce network resistor",
     "With C4, 1 ms time constant"),
    ("R11", 1, "100 kohm 0.25 W", "Axial", "555 timing resistor",
     "Sets the 110 ms pulse"),
    ("R12", 1, "100 kohm 0.25 W", "Axial", "Trigger differentiator resistor",
     "With C6"),
    ("R13-R19", 7, "330 ohm 0.25 W", "Axial", "Segment current limiting",
     "Approx. 8 mA per segment"),
    ("R20-R21", 2, "330 ohm 0.25 W", "Axial", "Status LED current limiting",
     "Approx. 9 mA per LED"),
    ("R22", 1, "1 kohm 0.25 W", "Axial", "Power LED current limiting",
     "Approx. 3 mA"),
    ("R23-R38", 16, "10 kohm 0.25 W", "Axial", "Password pull-down resistors",
     "One per DIP-switch bit"),
    ("R39-R40", 2, "4.7 kohm 0.25 W", "Axial", "74LS688 output pull-up resistors",
     "Open-collector comparator outputs"),
    ("R41", 1, "10 kohm 0.25 W", "Axial", "Reset pull-down resistor",
     "Holds RESET low when the button is released"),
    ("C1", 1, "100 uF 25 V", "Radial", "Input bulk capacitor",
     "Electrolytic"),
    ("C2", 1, "100 nF 50 V", "Ceramic", "Regulator output bypass",
     "Place close to the 7805 output"),
    ("C3", 1, "10 uF 16 V", "Radial", "Regulator output bulk capacitor",
     "Electrolytic"),
    ("C4", 1, "100 nF 50 V", "Ceramic", "Debounce capacitor",
     "With R10"),
    ("C5", 1, "1 uF 16 V", "Film or ceramic", "555 timing capacitor",
     "Use a low-leakage part for a stable pulse width"),
    ("C6", 1, "10 nF 50 V", "Ceramic", "Trigger coupling capacitor",
     "Differentiates the key edge"),
    ("C7-C23", 17, "100 nF 50 V", "Ceramic", "IC supply decoupling",
     "One per logic IC, mounted close to VCC/GND"),
    ("X1", 1, "9 V DC 1 A adapter", "-", "Centre-positive mains adapter",
     "A 9 V battery is not suitable for continuous operation"),
    ("J1", 1, "DC barrel jack", "THT", "Power input connector",
     "5.5 / 2.1 mm, centre positive"),
    ("F1", 1, "0.5 A fuse + holder", "THT", "Input protection",
     "Recommended; fit on the 9 V side"),
    ("SK1-SK17", 17, "IC socket", "DIP", "Sockets for all ICs",
     "8-pin: 1; 14-pin: 6; 16-pin: 8; 20-pin: 2"),
    ("PCB1", 1, "Perfboard 10 x 15 cm", "-", "Prototyping board",
     "Or a fabricated PCB (design pending)"),
    ("HW1", 1, "Hook-up wire kit", "-", "22 AWG solid core, assorted colours",
     "Red for +5 V, black for GND"),
    ("HW2", 4, "Standoff M3 x 10 mm", "-", "Board mounting",
     "With screws and nuts"),
    ("EN1", 1, "Enclosure", "-", "ABS box, approx. 150 x 100 x 50 mm",
     "Cut-outs for display, keypad and cable gland"),
]


def style_header(ws, row, ncol):
    for c in range(1, ncol + 1):
        cell = ws.cell(row=row, column=c)
        cell.font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor=HEAD)
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = Border(bottom=Side(style="thin", color="B8C2CC"))


def main():
    os.makedirs(os.path.dirname(OUT_XLSX), exist_ok=True)
    wb = Workbook()

    # ------------------------------------------------------------- BOM sheet
    ws = wb.active
    ws.title = "BOM"
    ws.sheet_view.showGridLines = False

    ws["A1"] = "4-DIGIT DIGITAL DOOR LOCK - BILL OF MATERIALS"
    ws["A1"].font = Font(name="Calibri", size=15, bold=True, color=NAVY)
    ws.merge_cells("A1:H1")
    ws["A2"] = ("TEC-302 Digital Electronics PBL  |  Madan Singh (2026946)  |  "
                "Design revision v2  |  Prices: TBD")
    ws["A2"].font = Font(name="Calibri", size=9, italic=True, color="5B6B7F")
    ws.merge_cells("A2:H2")

    headers = ["Ref", "Qty", "Value / Part", "Package", "Description",
               "Unit price (INR)", "Line total (INR)", "Notes"]
    hr = 4
    for i, h in enumerate(headers, start=1):
        ws.cell(row=hr, column=i, value=h)
    style_header(ws, hr, len(headers))
    ws.row_dimensions[hr].height = 30

    r = hr + 1
    for ref, qty, val, pkg, desc, note in ITEMS:
        ws.cell(row=r, column=1, value=ref)
        ws.cell(row=r, column=2, value=qty)
        ws.cell(row=r, column=3, value=val)
        ws.cell(row=r, column=4, value=pkg)
        ws.cell(row=r, column=5, value=desc)
        ws.cell(row=r, column=6, value=None)
        ws.cell(row=r, column=7, value=f"=IF(F{r}=\"\",\"TBD\",F{r}*B{r})")
        ws.cell(row=r, column=8, value=note)
        r += 1

    last = r - 1
    total = r
    ws.cell(row=total, column=1, value="TOTAL")
    ws.cell(row=total, column=2, value=f"=SUM(B{hr+1}:B{last})")
    ws.cell(row=total, column=3, value="All prices to be provided")
    ws.cell(row=total, column=7, value=f"=IF(COUNT(F{hr+1}:F{last})=0,\"TBD\",SUM(G{hr+1}:G{last}))")
    ws.cell(row=total, column=8, value="Fill column F; totals update automatically")

    thin = Side(style="thin", color="D5DCE4")
    for row in range(hr + 1, total + 1):
        for col in range(1, 9):
            cell = ws.cell(row=row, column=col)
            cell.font = Font(name="Calibri", size=9,
                             bold=(row == total), color=NAVY)
            cell.border = Border(bottom=thin)
            cell.alignment = Alignment(vertical="top",
                                       wrap_text=col in (3, 5, 8),
                                       horizontal="center" if col in (2, 6, 7) else "left")
        if (row - hr) % 2 == 0:
            for col in range(1, 9):
                ws.cell(row=row, column=col).fill = PatternFill("solid", fgColor=BAND)
        for col in (6, 7):
            ws.cell(row=row, column=col).fill = PatternFill("solid", fgColor=TBD)
        ws.row_dimensions[row].height = 30 if len(ws.cell(row=row, column=8).value or "") > 45 else 22

    for col in range(1, 9):
        ws.cell(row=total, column=col).fill = PatternFill("solid", fgColor="E3F1E6")
        ws.cell(row=total, column=col).border = Border(top=Side(style="medium", color=NAVY))
    ws.cell(row=total, column=6).fill = PatternFill("solid", fgColor=TBD)

    widths = {"A": 11, "B": 6, "C": 30, "D": 12, "E": 33, "F": 11, "G": 11, "H": 42}
    for k, v in widths.items():
        ws.column_dimensions[k].width = v

    ws.print_title_rows = f"{hr}:{hr}"
    ws.page_setup.orientation = "landscape"
    ws.page_setup.fitToWidth = 1
    ws.sheet_properties.pageSetUpPr.fitToPage = True

    # ------------------------------------------------------- power budget
    ps = wb.create_sheet("Design data")
    ps.sheet_view.showGridLines = False
    ps["A1"] = "DESIGN DATA (CALCULATED - NOT MEASURED)"
    ps["A1"].font = Font(name="Calibri", size=13, bold=True, color=NAVY)
    ps.merge_cells("A1:D1")

    ps["A3"] = "Power budget at 5 V"
    ps["A3"].font = Font(name="Calibri", size=11, bold=True, color=HEAD)
    rows = [("Logic ICs (17 devices)", 156),
            ("7-segment display (7 segments)", 63),
            ("Relay coil", 40),
            ("Buzzer", 30),
            ("Status LEDs (2)", 18)]
    ps["A4"] = "Load"; ps["B4"] = "Current (mA)"
    style_header(ps, 4, 2)
    rr = 5
    for name, cur in rows:
        ps.cell(row=rr, column=1, value=name)
        ps.cell(row=rr, column=2, value=cur)
        rr += 1
    ps.cell(row=rr, column=1, value="Total")
    ps.cell(row=rr, column=2, value=f"=SUM(B5:B{rr-1})")
    for c in range(1, 3):
        ps.cell(row=rr, column=c).font = Font(name="Calibri", size=10, bold=True)

    ps["A12"] = "Key timing"
    ps["A12"].font = Font(name="Calibri", size=11, bold=True, color=HEAD)
    ps["A13"] = "Parameter"; ps["B13"] = "Value"; ps["C13"] = "Set by"
    style_header(ps, 13, 3)
    timing = [("Debounce time constant", "1 ms", "R10 x C4"),
              ("One-shot pulse width", "110 ms", "1.1 x R11 x C5"),
              ("Maximum entry rate", "about 9 digits/s", "one-shot width"),
              ("Code space", "6561 (9^4)", "nine keys, four digits")]
    rr = 14
    for a, b, c in timing:
        ps.cell(row=rr, column=1, value=a)
        ps.cell(row=rr, column=2, value=b)
        ps.cell(row=rr, column=3, value=c)
        rr += 1

    ps["A20"] = "Status"
    ps["A20"].font = Font(name="Calibri", size=11, bold=True, color=HEAD)
    ps["A21"] = "Schematic capture (KiCad)"
    ps["B21"] = "To Be Provided"
    ps["A22"] = "Prototype assembly"
    ps["B22"] = "To Be Provided"
    ps["A23"] = "Measured test results"
    ps["B23"] = "To Be Provided"
    ps["A24"] = "Unit prices"
    ps["B24"] = "To Be Provided"
    for rr in range(21, 25):
        ps.cell(row=rr, column=2).fill = PatternFill("solid", fgColor=TBD)
        ps.cell(row=rr, column=1).font = Font(name="Calibri", size=9)
        ps.cell(row=rr, column=2).font = Font(name="Calibri", size=9, italic=True)
    ps.column_dimensions["A"].width = 33
    ps.column_dimensions["B"].width = 22
    ps.column_dimensions["C"].width = 24

    wb.calculation.fullCalcOnLoad = True
    wb.properties.title = "4-Digit Digital Door Lock - Bill of Materials"
    wb.properties.creator = "Madan Singh"
    wb.properties.subject = "TEC-302 Digital Electronics PBL"
    wb.save(OUT_XLSX)

    # ---------------------------------------------------------------- CSV
    with open(OUT_CSV, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(headers)
        for item in ITEMS:
            ref, qty, val, pkg, desc, note = item
            w.writerow([ref, qty, val, pkg, desc, "", "", note])
        w.writerow(["TOTAL", sum(i[1] for i in ITEMS), "", "", "", "", "TBD", ""])

    print("written:", OUT_XLSX)
    print("written:", OUT_CSV)
    print("items:", len(ITEMS), "| total components:", sum(i[1] for i in ITEMS))


if __name__ == "__main__":
    main()
