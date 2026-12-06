#!/usr/bin/env python3
"""Hood calls-campaign tracker -> Hood_Ads_Tracker.xlsx: Settings, Daily (per ad set), Orders log, Summary, Blacklist."""
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.formatting.rule import CellIsRule, FormulaRule
from openpyxl.utils import get_column_letter as L

OUT = Path(__file__).resolve().parent.parent / "Hood_Ads_Tracker.xlsx"
NAVY, GOLD, GRN, RED, GREY = "0B1630", "FFC53D", "C6EFCE", "FFC7CE", "F2F4F8"
H = Font(bold=True, color="FFFFFF"); HF = PatternFill("solid", fgColor=NAVY)
INP = PatternFill("solid", fgColor="FFF4D6"); CALC = PatternFill("solid", fgColor=GREY)
thin = Side(style="thin", color="D0D5DD"); BOX = Border(left=thin, right=thin, top=thin, bottom=thin)
TK = '"৳"#,##0'; PCT = "0%"
wb = Workbook()

def header(ws, cols, widths, row=1):
    for i, (c, w) in enumerate(zip(cols, widths), 1):
        x = ws.cell(row=row, column=i, value=c); x.font = H; x.fill = HF
        x.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True); x.border = BOX
        ws.column_dimensions[L(i)].width = w
    ws.row_dimensions[row].height = 34
    ws.freeze_panes = ws.cell(row=row + 1, column=1)

# ---------- Settings ----------
s = wb.active; s.title = "Settings"
s["A1"] = "3-in-1 Winter Hood: settings (fill in the yellow cells)"; s["A1"].font = Font(bold=True, size=14, color=NAVY)
rows = [("Selling price (per hood)", None, TK), ("Product cost (per hood)", None, TK), ("Delivery charge, inside Dhaka", None, TK),
        ("Delivery charge, outside Dhaka", None, TK), ("Cost of one returned parcel (courier both ways + packing)", None, TK),
        ("Target return rate (max)", 0.15, PCT), ("Call number", "+880 1632 932249", "@")]
for r, (k, v, f) in enumerate(rows, 3):
    s.cell(row=r, column=1, value=k).font = Font(bold=True)
    c = s.cell(row=r, column=2, value=v); c.number_format = f; c.fill = INP; c.border = BOX
s["A11"] = "Profit per delivered hood (before ads)"; s["A11"].font = Font(bold=True)
s["B11"] = "=IF(B3=\"\",\"\",B3-B4)"; s["B11"].number_format = TK; s["B11"].fill = CALC
s["A12"] = "Kill line: max ad cost per DELIVERED order"; s["A12"].font = Font(bold=True, color="C00000")
s["B12"] = "=IF(B3=\"\",\"\",B3-B4-B7*B8/(1-B8))"; s["B12"].number_format = TK; s["B12"].fill = CALC
s["A14"] = "Customer pays the delivery charge in this setup. If you give free delivery, subtract it from the price above."
s["A14"].font = Font(italic=True, color="666666")
s.column_dimensions["A"].width = 58; s.column_dimensions["B"].width = 22

# ---------- Daily ----------
d = wb.create_sheet("Daily")
cols = ["Date", "Ad set", "Ad spend", "Calls", "Orders", "Confirmed", "Shipped", "Delivered", "Returned", "Main return reason",
        "Cost / call", "Close rate", "Return rate", "Ad cost / delivered", "Profit", "Status"]
header(d, cols, [12, 16, 12, 9, 9, 11, 10, 11, 10, 26, 12, 11, 11, 15, 13, 13])
dv = DataValidation(type="list", formula1='"A. Broad,B. Interests,C. Retargeting,Other"', allow_blank=True); d.add_data_validation(dv)
for r in range(2, 202):
    dv.add(f"B{r}")
    for c in range(1, 11):
        cell = d.cell(row=r, column=c); cell.fill = INP; cell.border = BOX
    d[f"A{r}"].number_format = "dd-mmm"; d[f"C{r}"].number_format = TK
    d[f"K{r}"] = f'=IF(OR(C{r}="",D{r}=0),"",C{r}/D{r})'
    d[f"L{r}"] = f'=IF(OR(D{r}="",D{r}=0),"",E{r}/D{r})'
    d[f"M{r}"] = f'=IF(OR(G{r}="",G{r}=0),"",I{r}/G{r})'
    d[f"N{r}"] = f'=IF(OR(C{r}="",H{r}=0),"",C{r}/H{r})'
    d[f"O{r}"] = f'=IF(OR(C{r}="",Settings!$B$3=""),"",H{r}*Settings!$B$11-I{r}*Settings!$B$7-C{r})'
    d[f"P{r}"] = f'=IF(O{r}="","",IF(O{r}>0,"✅ Profit",IF(H{r}=0,"⏳ Wait","❌ Loss")))'
    for col, f in (("K", TK), ("L", PCT), ("M", PCT), ("N", TK), ("O", TK)):
        d[f"{col}{r}"].number_format = f; d[f"{col}{r}"].fill = CALC; d[f"{col}{r}"].border = BOX
    d[f"P{r}"].fill = CALC; d[f"P{r}"].border = BOX
d.conditional_formatting.add("M2:M201", CellIsRule(operator="greaterThan", formula=["Settings!$B$8"], fill=PatternFill("solid", fgColor=RED)))
d.conditional_formatting.add("O2:O201", CellIsRule(operator="lessThan", formula=["0"], fill=PatternFill("solid", fgColor=RED)))
d.conditional_formatting.add("O2:O201", CellIsRule(operator="greaterThan", formula=["0"], fill=PatternFill("solid", fgColor=GRN)))

# ---------- Orders ----------
o = wb.create_sheet("Orders")
cols = ["Order date", "Customer name", "Phone", "Full address", "Area", "Qty", "Colour", "Total ৳ (incl. delivery)", "Advance paid ৳",
        "Confirmation call", "Shipped date", "Courier / tracking", "Status", "Return reason", "Notes"]
header(o, cols, [12, 20, 15, 34, 15, 6, 11, 14, 12, 15, 12, 18, 13, 22, 24])
lists = {"E": '"Inside Dhaka,Outside Dhaka"', "J": '"✅ Confirmed,❌ Cancelled,📵 No answer"',
         "M": '"Pending,Shipped,Delivered,Returned,Cancelled"',
         "N": '"Price surprise,Changed mind,Late delivery,Not as shown,Phone off,Fake order,Other"'}
for col, f in lists.items():
    v = DataValidation(type="list", formula1=f, allow_blank=True); o.add_data_validation(v); v.add(f"{col}2:{col}1000")
for r in range(2, 1001):
    for c in range(1, 16):
        o.cell(row=r, column=c).border = BOX
    o[f"A{r}"].number_format = "dd-mmm"; o[f"K{r}"].number_format = "dd-mmm"
    o[f"H{r}"].number_format = TK; o[f"I{r}"].number_format = TK; o[f"C{r}"].number_format = "@"
o.conditional_formatting.add("A2:O1000", FormulaRule(formula=['$M2="Returned"'], fill=PatternFill("solid", fgColor=RED)))
o.conditional_formatting.add("A2:O1000", FormulaRule(formula=['$M2="Delivered"'], fill=PatternFill("solid", fgColor=GRN)))
o.conditional_formatting.add("A2:O1000", FormulaRule(formula=['AND($E2="Outside Dhaka",$I2="",$M2<>"Cancelled",$C2<>"")'],
                                                     fill=PatternFill("solid", fgColor="FFE699")))

# ---------- Summary ----------
m = wb.create_sheet("Summary", 0)
m["A1"] = "Hood Calls Campaign: Summary"; m["A1"].font = Font(bold=True, size=16, color=NAVY)
m["A2"] = "Everything here updates itself from the Daily and Orders sheets."; m["A2"].font = Font(italic=True, color="666666")
kp = [("Total ad spend", "=SUM(Daily!C2:C201)", TK), ("Total calls", "=SUM(Daily!D2:D201)", "0"),
      ("Total orders", "=SUM(Daily!E2:E201)", "0"), ("Delivered", "=SUM(Daily!H2:H201)", "0"), ("Returned", "=SUM(Daily!I2:I201)", "0"),
      ("Cost per call", "=IF(B5=0,\"\",B4/B5)", TK), ("Close rate (orders ÷ calls)", "=IF(B5=0,\"\",B6/B5)", PCT),
      ("Return rate (returned ÷ shipped)", "=IF(SUM(Daily!G2:G201)=0,\"\",B8/SUM(Daily!G2:G201))", PCT),
      ("Ad cost per DELIVERED order", "=IF(B7=0,\"\",B4/B7)", TK), ("Kill line (from Settings)", "=Settings!B12", TK),
      ("NET PROFIT", "=IF(Settings!B3=\"\",\"fill Settings\",B7*Settings!B11-B8*Settings!B7-B4)", TK),
      ("Verdict", "=IF(Settings!B3=\"\",\"\",IF(B11>Settings!B8,\"❌ FIX RETURNS before scaling\",IF(B14>0,\"✅ PROFITABLE: scale +20% every 2 days\",\"❌ LOSING: fix the process, don't scale\")))", "@")]
for r, (k, f, nf) in enumerate(kp, 4):
    m.cell(row=r, column=1, value=k).font = Font(bold=True)
    c = m.cell(row=r, column=2, value=f); c.number_format = nf; c.fill = CALC; c.border = BOX
m["A14"].font = Font(bold=True, size=13, color="C00000"); m["B14"].font = Font(bold=True, size=13)
m["A15"].font = Font(bold=True, size=13); m["B15"].font = Font(bold=True, size=12)
m.conditional_formatting.add("B11", CellIsRule(operator="greaterThan", formula=["Settings!$B$8"], fill=PatternFill("solid", fgColor=RED)))
m.conditional_formatting.add("B14", CellIsRule(operator="lessThan", formula=["0"], fill=PatternFill("solid", fgColor=RED)))
m.conditional_formatting.add("B14", CellIsRule(operator="greaterThan", formula=["0"], fill=PatternFill("solid", fgColor=GRN)))
m["D4"] = "Return reasons (from Orders)"; m["D4"].font = Font(bold=True)
for i, rsn in enumerate(["Price surprise", "Changed mind", "Late delivery", "Not as shown", "Phone off", "Fake order", "Other"], 5):
    m.cell(row=i, column=4, value=rsn); m.cell(row=i, column=5, value=f'=COUNTIF(Orders!N2:N1000,D{i})')
m["D13"] = "Daily rules"; m["D13"].font = Font(bold=True)
for i, t in enumerate(["1. Confirmation call before EVERY dispatch. Hesitant = don't ship.",
                       "2. Outside Dhaka: take the delivery charge in advance (bKash/Nagad).",
                       "3. Ship within 24 h. WhatsApp a parcel photo + tracking.",
                       "4. Call back missed calls within 10 minutes.",
                       "5. First 72 h of a new ad: no edits. Scale only +20% / 2 days."], 14):
    m.cell(row=i, column=4, value=t)
m.column_dimensions["A"].width = 36; m.column_dimensions["B"].width = 40; m.column_dimensions["C"].width = 4
m.column_dimensions["D"].width = 66; m.column_dimensions["E"].width = 8

# ---------- Blacklist ----------
b = wb.create_sheet("Blacklist")
header(b, ["Phone", "Name", "Date returned", "Reason", "Rule"], [16, 20, 14, 26, 34])
for r in range(2, 301):
    b[f"E{r}"] = f'=IF(A{r}="","","Advance payment only, no COD")'; b[f"A{r}"].number_format = "@"
wb.save(OUT); print(OUT)
