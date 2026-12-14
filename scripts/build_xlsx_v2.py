from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.formatting.rule import CellIsRule

OUT = "output/Plotting_Sales_Plan_v2.xlsx"
INR = '[>=10000000]##\\,##\\,##\\,##0;[>=100000]##\\,##\\,##0;##,##0'
PCT = '0.0%'
NAVY = "1F3864"
HDR = PatternFill("solid", fgColor=NAVY)
INP = PatternFill("solid", fgColor="FFF2CC")
KEY = PatternFill("solid", fgColor="E2EFDA")
SUB = PatternFill("solid", fgColor="D9E1F2")
thin = Side(style="thin", color="BFBFBF")
BOX = Border(left=thin, right=thin, top=thin, bottom=thin)
WHITE = Font(bold=True, color="FFFFFF")
BLUE = Font(color="0000FF")

wb = Workbook()

def title(ws, text, sub=None):
    ws["A1"] = text
    ws["A1"].font = Font(bold=True, size=14, color=NAVY)
    if sub:
        ws["A2"] = sub
        ws["A2"].font = Font(italic=True, color="595959")

def header(ws, row, labels, col=1):
    for i, l in enumerate(labels):
        c = ws.cell(row=row, column=col + i, value=l)
        c.fill = HDR; c.font = WHITE; c.border = BOX
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

def put(ws, ref, val, fmt=None, fill=None, bold=False, inp=False):
    c = ws[ref]; c.value = val; c.border = BOX
    if fmt: c.number_format = fmt
    if inp: c.fill = INP; c.font = BLUE
    elif fill: c.fill = fill
    if bold: c.font = Font(bold=True, color="0000FF" if inp else "000000")
    return c

def widths(ws, w):
    for k, v in w.items(): ws.column_dimensions[k].width = v

# ---------------- Layout data (from the architect's area table) ----------------
SRC = "inputs/Area_table_Option5.xlsx"
_src = load_workbook(SRC, data_only=True)["Opt 5 area table "]
LAYOUT_LAND_SQM = _src["C3"].value
ROAD_SQM, COP_SQM = _src["C4"].value, _src["C5"].value
PLOTS = [(r[1], r[2]) for r in _src.iter_rows(min_row=10, values_only=True)
         if isinstance(r[0], int) and isinstance(r[1], int) and isinstance(r[2], (int, float))]
assert len(PLOTS) == 172, len(PLOTS)
N = len(PLOTS)

# ---------------- Inputs ----------------
ws = wb.active; ws.title = "Inputs"
title(ws, "Changodar Plotting Project: Inputs (v2, actual layout Option 5)",
      "Yellow cells are inputs. Plot numbers and areas come from the architect's area table (Plot Schedule sheet).")
header(ws, 4, ["Input", "Value", "Unit", "Note"])
inputs = [
    ("Land area in the landowner deal", 25000, "sq yd", "Landowner is paid on this area. The layout's own land figure is on Plot & Revenue.", '#,##0'),
    ("Layout land area (area table)", LAYOUT_LAND_SQM, "sq m", "'Plot area' line of the Option 5 area table", '#,##0'),
    ("Roads + common plots (loading)", 0.39, "%", "Area table: roads 28.7% + common plots 10.0%, rounded to 39%. Used to convert net plot area to SBU (super) area.", PCT),
    ("Sq m to sq yd factor", 1.196, "x", "Same factor as the area table", '0.000'),
    ("Sell plots on", "SBU", "SBU / Net", "SBU = net plot area / (1 - loading), as in the area table. Net = actual plot area only.", None),
    ("Landowner sale price to developer", 15000, "INR / sq yd", "Flat price paid to the landowner", INR),
    ("Developer selling price (regular)", 20000, "INR / sq yd", "Regular price to plot buyers, on the area chosen above", INR),
    ("DP discount", 500, "INR / sq yd", "DP = full payment within the DP window", INR),
    ("DP payment window", 14, "days", "Full payment within 2 weeks", '0'),
    ("EMI interest rate", 0.15, "% per year", "Charged on EMI buyers", PCT),
    ("EMI tenure", 4, "months", "", '0'),
    ("Number of salespeople", 30, "people", "", '0'),
    ("Development & other costs (optional)", 0, "INR lump sum", "Roads, electricity, legal, registration, marketing. Not given, so 0.", INR),
    ("Example plot no. (Payment Plans sheet)", 5, "plot no.", "Plot 5 is 75 sq m, the most common size (95 plots)", '0'),
]
for i, (lab, val, unit, note, fmt) in enumerate(inputs):
    r = 5 + i
    put(ws, f"A{r}", lab); put(ws, f"B{r}", val, fmt, inp=True); put(ws, f"C{r}", unit); put(ws, f"D{r}", note)
    ws[f"D{r}"].alignment = Alignment(wrap_text=True, vertical="top")
(LAND, LAYSQM, LOAD, CONV, BASIS, LOPRICE, SELL, DPDISC, DPDAYS, RATE, TENURE, NSALES, DEVCOST, EXPLOT) = \
    [f"Inputs!$B${5+i}" for i in range(len(inputs))]
dvb = DataValidation(type="list", formula1='"SBU,Net"', showErrorMessage=True)
ws.add_data_validation(dvb); dvb.add("B9")
r = 21
ws[f"A{r}"] = "Assumptions"; ws[f"A{r}"].font = Font(bold=True, color=NAVY)
notes = [
    "1. Plot count and areas are the architect's Option 5 layout (4 Dec 2026): 172 plots, 22,560 sq m of land, 28.7% roads, 10.0% common plots (4 COPs).",
    "2. Plots are priced on SBU area: net plot area / 0.61, the same method as the area table. Every buyer pays for a share of roads and common plots. Switch to Net above to see the other basis.",
    "3. The landowner is paid on 25,000 sq yd (the deal). The layout land is 22,560 sq m = 26,982 sq yd. Please confirm which figure is right; change cell B5 if needed.",
    "4. Commission is slab based: the rate for the number of plots a person sells applies to ALL plots that person sold (not marginal).",
    "5. Ladder: 1 plot 5%, 2 plots 6%, 3 to 4 plots 6.5%, 5 plots 7.5%, 6 or more plots 8% (maximum). The 4 and 6+ slabs are assumed; edit them on the Commission Ladder sheet.",
    "6. The tracker counts plots per person, not plot numbers, so sale value uses the average plot area. The Plot Schedule has the exact price of every plot.",
    "7. EMI: flat interest = principal x 15% x 4/12 = 5% of principal, split into 4 equal monthly EMIs. A reducing-balance EMI is shown for comparison.",
    "8. Profit figures are before development cost (unless entered above), stamp duty, GST and income tax.",
]
for i, n in enumerate(notes):
    ws.cell(row=r + 1 + i, column=1, value=n)
    ws.merge_cells(start_row=r + 1 + i, start_column=1, end_row=r + 1 + i, end_column=4)
    ws.cell(row=r + 1 + i, column=1).alignment = Alignment(wrap_text=True, vertical="top")
    ws.row_dimensions[r + 1 + i].height = 30
widths(ws, {"A": 40, "B": 16, "C": 14, "D": 70})
for rr in range(5, 19): ws.row_dimensions[rr].height = 30

# ---------------- Plot Schedule ----------------
sc = wb.create_sheet("Plot Schedule")
title(sc, "Plot Schedule: Option 5 layout (172 plots)", "Areas from the architect's area table. Prices update from Inputs.")
header(sc, 4, ["Plot no.", "Net area (sq m)", "Net area (sq yd)", "SBU area (sq m)", "SBU area (sq yd)",
               "Selling area (sq yd)", "Regular price (INR)", "DP price (INR)", "EMI total, flat (INR)", "Size band (selling sq yd)"])
F0, F1 = 5, 4 + N
for i, (no, sqm) in enumerate(PLOTS):
    r = 5 + i
    put(sc, f"A{r}", no, '0')
    put(sc, f"B{r}", sqm, '0.00', inp=True)
    put(sc, f"C{r}", f"=B{r}*{CONV}", '0.00')
    put(sc, f"D{r}", f"=B{r}/(1-{LOAD})", '0.00')
    put(sc, f"E{r}", f"=D{r}*{CONV}", '0.00')
    put(sc, f"F{r}", f'=IF({BASIS}="Net",C{r},E{r})', '0.00', fill=KEY)
    put(sc, f"G{r}", f"=F{r}*{SELL}", INR)
    put(sc, f"H{r}", f"=F{r}*({SELL}-{DPDISC})", INR)
    put(sc, f"I{r}", f"=G{r}*(1+{RATE}*{TENURE}/12)", INR)
    put(sc, f"J{r}", f'=IF(F{r}<=140,"Up to 140",IF(F{r}<=150,"141-150",IF(F{r}<=160,"151-160",IF(F{r}<=170,"161-170",IF(F{r}<=180,"171-180","181+")))))')
T2 = F1 + 1
put(sc, f"A{T2}", "TOTAL", bold=True, fill=SUB)
for col, fmt in (("B", '#,##0.00'), ("C", '#,##0.00'), ("D", '#,##0.00'), ("E", '#,##0.00'), ("F", '#,##0.00'), ("G", INR), ("H", INR), ("I", INR)):
    put(sc, f"{col}{T2}", f"=SUM({col}{F0}:{col}{F1})", fmt, fill=SUB, bold=True)
put(sc, f"A{T2+1}", "AVERAGE", bold=True, fill=SUB)
for col, fmt in (("B", '0.00'), ("C", '0.00'), ("D", '0.00'), ("E", '0.00'), ("F", '0.00'), ("G", INR), ("H", INR), ("I", INR)):
    put(sc, f"{col}{T2+1}", f"=AVERAGE({col}{F0}:{col}{F1})", fmt, fill=SUB, bold=True)
# size mix
header(sc, 4, ["Size band (selling sq yd)", "Plots", "% of plots", "Selling area (sq yd)", "Regular value (INR)"], col=12)
bands = ["Up to 140", "141-150", "151-160", "161-170", "171-180", "181+"]
for i, b in enumerate(bands):
    r = 5 + i
    put(sc, f"L{r}", b)
    put(sc, f"M{r}", f'=COUNTIF($J${F0}:$J${F1},L{r})', '0')
    put(sc, f"N{r}", f"=M{r}/$M$11", PCT)
    put(sc, f"O{r}", f'=SUMIF($J${F0}:$J${F1},L{r},$F${F0}:$F${F1})', '#,##0')
    put(sc, f"P{r}", f'=SUMIF($J${F0}:$J${F1},L{r},$G${F0}:$G${F1})', INR)
put(sc, "L11", "Total", bold=True, fill=SUB)
for col, fmt in (("M", '0'), ("N", PCT), ("O", '#,##0'), ("P", INR)):
    put(sc, f"{col}11", f"=SUM({col}5:{col}10)", fmt, fill=SUB, bold=True)
sc.freeze_panes = "B5"
widths(sc, {"A": 9, "B": 13, "C": 13, "D": 13, "E": 13, "F": 14, "G": 16, "H": 16, "I": 18, "J": 14, "K": 3, "L": 22, "M": 9, "N": 11, "O": 18, "P": 18})
SCH = f"'Plot Schedule'!$A${F0}:$I${F1}"
EXAREA = f"VLOOKUP({EXPLOT},{SCH},6,FALSE)"

# ---------------- Plot & Revenue ----------------
pr = wb.create_sheet("Plot & Revenue")
title(pr, "Plots and Revenue Summary (actual layout)")
header(pr, 4, ["Item", "Value", "Unit", "Formula / note"])
S = "'Plot Schedule'!"
rows = [
    ("Land area in the landowner deal", f"={LAND}", "sq yd", "Input", '#,##0'),                                   # 5
    ("Layout land area (area table)", f"={LAYSQM}*{CONV}", "sq yd", "22,560 sq m x 1.196", '#,##0'),              # 6
    ("Total selling area", f"={S}F{T2}", "sq yd", "Sum of all plots, on the basis chosen in Inputs", '#,##0'),   # 7
    ("Average selling area per plot", f"={S}F{T2+1}", "sq yd", "", '0.0'),                                     # 8
    ("Number of plots", f"=COUNT({S}A{F0}:A{F1})", "plots", "Option 5 layout", '#,##0'),                     # 9
    ("Total net plot area", f"={S}C{T2}", "sq yd", "Actual plot area, excluding roads and common plots", '#,##0'),  # 10
    ("Roads + common plots (loading)", f"={LOAD}", "%", "", PCT),                                               # 11
    ("Regular price per sq yd", f"={SELL}", "INR", "", INR),                                                    # 12
    ("Regular price, average plot", "=B12*B8", "INR", "Each plot's own price is on Plot Schedule", INR),        # 13
    ("DP price per sq yd", f"={SELL}-{DPDISC}", "INR", "Full payment within 2 weeks", INR),                     # 14
    ("DP price, average plot", "=B14*B8", "INR", "", INR),                                                      # 15
    ("EMI total, average plot (flat interest)", f"=B13*(1+{RATE}*{TENURE}/12)", "INR", "See Payment Plans", INR),  # 16
    ("Gross revenue if all plots sold at regular price", f"={S}G{T2}", "INR", "", INR),                        # 17
    ("Gross revenue if all plots sold on DP", f"={S}H{T2}", "INR", "", INR),                                   # 18
    ("Smallest plot (selling area)", f"=MIN({S}F{F0}:F{F1})", "sq yd", "", '0.0'),                            # 19
    ("Largest plot (selling area)", f"=MAX({S}F{F0}:F{F1})", "sq yd", "", '0.0'),                             # 20
    ("Paid to landowner", f"=B5*{LOPRICE}", "INR", "Deal land x 15,000", INR),                                 # 21
    ("Developer land cost per selling sq yd", "=B21/B7", "INR", "Land cost spread over selling area", INR),    # 22
    ("Revenue at Rs 19,000 net per selling sq yd", "=B7*19000", "INR", "The brief's 19,000 figure, on actual selling area", INR),  # 23
    ("Old plan: 166 plots x 150 sq yd at regular price", "=166*150*B12", "INR", "For comparison with v1", INR),  # 24
    ("Change vs old plan", "=B17-B24", "INR", "", INR),                                                         # 25
]
for i, (lab, f, unit, note, fmt) in enumerate(rows):
    r = 5 + i
    put(pr, f"A{r}", lab); put(pr, f"B{r}", f, fmt); put(pr, f"C{r}", unit); put(pr, f"D{r}", note)
for r in (9, 13, 17, 21): pr[f"B{r}"].fill = KEY; pr[f"B{r}"].font = Font(bold=True)
widths(pr, {"A": 52, "B": 18, "C": 10, "D": 50})
AVG = "'Plot & Revenue'!$B$8"

# ---------------- Commission Ladder ----------------
cl = wb.create_sheet("Commission Ladder", 1)
title(cl, "Salesperson Ladder Commission", "Slab based: the rate for your total plots applies to every plot you sold. Edit yellow cells.")
header(cl, 4, ["Plots sold (from)", "Commission rate", "Slab"])
ladder = [(0, 0, "No sale"), (1, 0.05, "1 plot"), (2, 0.06, "2 plots"), (3, 0.065, "3 to 4 plots"),
          (5, 0.075, "5 plots"), (6, 0.08, "6+ plots (maximum)")]
for i, (p, rt, s) in enumerate(ladder):
    r = 5 + i
    put(cl, f"A{r}", p, '0', inp=True); put(cl, f"B{r}", rt, PCT, inp=True); put(cl, f"C{r}", s)
LADDER = "'Commission Ladder'!$A$5:$B$10"
cl["A12"] = "What one salesperson earns (average-size plots at regular price)"; cl["A12"].font = Font(bold=True, color=NAVY)
header(cl, 13, ["Plots sold", "Rate", "Sale value (INR)", "Commission (INR)", "Commission per plot (INR)", "Developer net per sq yd (INR)"])
for i in range(1, 11):
    r = 13 + i
    put(cl, f"A{r}", i, '0')
    put(cl, f"B{r}", f"=VLOOKUP(A{r},{LADDER},2,TRUE)", PCT)
    put(cl, f"C{r}", f"=A{r}*{AVG}*{SELL}", INR)
    put(cl, f"D{r}", f"=C{r}*B{r}", INR, fill=KEY)
    put(cl, f"E{r}", f"=D{r}/A{r}", INR)
    put(cl, f"F{r}", f"={SELL}*(1-B{r})", INR)
cl["A25"] = "Developer net per sq yd = 20,000 less commission. At 5% it is 19,000; at 8% it is 18,400."
cl["A25"].font = Font(italic=True, color="595959")
widths(cl, {"A": 18, "B": 16, "C": 20, "D": 20, "E": 22, "F": 24})

# ---------------- Salesperson Tracker ----------------
st = wb.create_sheet("Salesperson Tracker")
title(st, "Salesperson Tracker (30 people)", "Enter plots sold and how many of those were DP. Sample figures distribute all 172 plots; replace with actuals.")
header(st, 4, ["#", "Salesperson", "Plots sold", "of which DP", "of which EMI", "Sale value (INR)", "Slab rate", "Commission (INR)", "EMI interest earned by developer (INR)"])
sample = [1,1,1,1, 2,2,2,2, 3,3,3,3,3, 4,4,4,4, 5,5,5,5, 7,8,9,10,11,12,14,16,22]
assert len(sample) == 30
assert sum(sample) == 172
for i in range(30):
    r = 5 + i
    put(st, f"A{r}", i + 1, '0')
    put(st, f"B{r}", f"Salesperson {i+1}", inp=True)
    put(st, f"C{r}", sample[i], '0', inp=True)
    put(st, f"D{r}", sample[i] // 2, '0', inp=True)
    put(st, f"E{r}", f"=C{r}-D{r}", '0')
    put(st, f"F{r}", f"=D{r}*'Plot & Revenue'!$B$15+E{r}*'Plot & Revenue'!$B$13", INR)
    put(st, f"G{r}", f"=IF(C{r}<=0,0,VLOOKUP(C{r},{LADDER},2,TRUE))", PCT)
    put(st, f"H{r}", f"=F{r}*G{r}", INR, fill=KEY)
    put(st, f"I{r}", f"=E{r}*'Plot & Revenue'!$B$13*{RATE}*{TENURE}/12", INR)
T = 35
put(st, f"B{T}", "TOTAL", bold=True, fill=SUB)
for col, fmt in (("C", '0'), ("D", '0'), ("E", '0'), ("F", INR), ("H", INR), ("I", INR)):
    put(st, f"{col}{T}", f"=SUM({col}5:{col}34)", fmt, fill=SUB, bold=True)
put(st, f"G{T}", f"=IF(F{T}=0,0,H{T}/F{T})", PCT, fill=SUB, bold=True)
put(st, f"B{T+2}", "Plots available"); put(st, f"C{T+2}", "='Plot & Revenue'!B9", '0')
put(st, f"B{T+3}", "Plots still unsold"); put(st, f"C{T+3}", f"=C{T+2}-C{T}", '0')
put(st, f"B{T+4}", "Check"); put(st, f"C{T+4}", f'=IF(C{T}>C{T+2},"Over-allotted!",IF(C{T}=C{T+2},"All plots sold","OK"))')
st.merge_cells(f"C{T+4}:E{T+4}")
put(st, f"G{T+2}", "Average commission per person"); put(st, f"H{T+2}", f"=H{T}/{NSALES}", INR)
put(st, f"G{T+3}", "Highest commission"); put(st, f"H{T+3}", f"=MAX(H5:H34)", INR)
put(st, f"G{T+4}", "Lowest commission"); put(st, f"H{T+4}", f"=MIN(H5:H34)", INR)
dv = DataValidation(type="whole", operator="greaterThanOrEqual", formula1="0", showErrorMessage=True, error="Enter a whole number, 0 or more")
st.add_data_validation(dv); dv.add("C5:D34")
dv2 = DataValidation(type="custom", formula1="D5<=C5", showErrorMessage=True, error="DP plots cannot exceed plots sold")
st.add_data_validation(dv2); dv2.add("D5:D34")
st.conditional_formatting.add(f"C{T+4}", CellIsRule(operator="equal", formula=['"Over-allotted!"'], fill=PatternFill("solid", fgColor="F8CBAD")))
st.freeze_panes = "C5"
widths(st, {"A": 5, "B": 18, "C": 11, "D": 11, "E": 11, "F": 18, "G": 30, "H": 18, "I": 22})

# ---------------- Payment Plans ----------------
pp = wb.create_sheet("Payment Plans")
title(pp, "Payment Plans per Plot: DP vs 4-month EMI")
pp["A2"] = "Example plot no. (change on Inputs):"; pp["C2"] = f"={EXPLOT}"; pp["A2"].font = Font(italic=True, color="595959")
header(pp, 4, ["Item", "DP (pay in 2 weeks)", "EMI, flat interest", "EMI, reducing balance", "Note"])
items = [
    ("Price per sq yd (base)", f"={SELL}-{DPDISC}", f"={SELL}", f"={SELL}", "DP gets 500 off per sq yd"),
    ("Plot area (sq yd), example plot", f"={EXAREA}", f"={EXAREA}", f"={EXAREA}", "Plot no. chosen on Inputs"),
    ("Plot price / principal", "=B5*B6", "=C5*C6", "=D5*D6", ""),
    ("Interest rate per year", 0, f"={RATE}", f"={RATE}", ""),
    ("Tenure (months)", "=0", f"={TENURE}", f"={TENURE}", ""),
    ("Total interest", 0, "=C7*C8*C9/12", "=D11*D9-D7", "Flat = principal x 15% x 4/12"),
    ("Monthly EMI", "-", "=(C7+C10)/C9", "=PMT(D8/12,D9,-D7)", "4 equal payments"),
    ("Total paid by buyer", "=B7", "=C7+C10", "=D11*D9", ""),
    ("Effective price per sq yd", "=B12/B6", "=C12/C6", "=D12/D6", ""),
    ("Difference vs regular price", "=B12-$C$7", "=C12-$C$7", "=D12-$C$7", "Negative = buyer saves"),
    ("When paid", f'="Full amount within "&{DPDAYS}&" days"', f'={TENURE}&" monthly EMIs"', f'={TENURE}&" monthly EMIs"', ""),
]
for i, (lab, b, c, d, note) in enumerate(items):
    r = 5 + i
    put(pp, f"A{r}", lab)
    fmt = PCT if "rate" in lab else ('0' if "Tenure" in lab else ("0.00" if "area" in lab else INR))
    put(pp, f"B{r}", b, fmt); put(pp, f"C{r}", c, fmt); put(pp, f"D{r}", d, fmt); put(pp, f"E{r}", note)
for col in "BCD": pp[f"{col}11"].fill = KEY; pp[f"{col}12"].fill = KEY; pp[f"{col}12"].font = Font(bold=True)
pp["A18"] = "EMI schedule per plot"; pp["A18"].font = Font(bold=True, color=NAVY)
header(pp, 19, ["Month", "Flat: EMI", "Flat: balance due", "Reducing: opening balance", "Reducing: interest", "Reducing: principal", "Reducing: EMI", "Reducing: closing balance"])
for m in range(1, 13):
    r = 19 + m
    put(pp, f"A{r}", f"=IF({m}<=$C$9,{m},\"\")", '0')
    put(pp, f"B{r}", f"=IF(A{r}=\"\",\"\",$C$11)", INR)
    put(pp, f"C{r}", f"=IF(A{r}=\"\",\"\",$C$12-$C$11*A{r})", INR)
    put(pp, f"D{r}", f"=IF(A{r}=\"\",\"\",IF(A{r}=1,$D$7,H{r-1}))" if m > 1 else f"=IF(A{r}=\"\",\"\",$D$7)", INR)
    put(pp, f"E{r}", f"=IF(A{r}=\"\",\"\",D{r}*$D$8/12)", INR)
    put(pp, f"F{r}", f"=IF(A{r}=\"\",\"\",G{r}-E{r})", INR)
    put(pp, f"G{r}", f"=IF(A{r}=\"\",\"\",$D$11)", INR)
    put(pp, f"H{r}", f"=IF(A{r}=\"\",\"\",D{r}-F{r})", INR)
pp["A33"] = "Schedule shows up to 12 months; rows beyond the EMI tenure stay blank."
pp["A33"].font = Font(italic=True, color="595959")
widths(pp, {"A": 30, "B": 20, "C": 20, "D": 24, "E": 34, "F": 20, "G": 16, "H": 22})

# ---------------- Profit Summary ----------------
ps = wb.create_sheet("Profit Summary")
title(ps, "Profit Summary: Landowner, Developer, Sales Team", "Uses the plots entered on the Salesperson Tracker.")
header(ps, 4, ["Item", "Amount (INR)", "In crore", "Note"])
TR = "'Salesperson Tracker'!"
prow = [
    ("LANDOWNER", None, None),
    ("Received from developer", f"='Plot & Revenue'!B21", "Full land x 15,000 per sq yd"),
    ("DEVELOPER", None, None),
    ("Plot sales value (DP + EMI principal)", f"={TR}F35", "From tracker"),
    ("EMI interest income", f"={TR}I35", "Flat interest on EMI plots"),
    ("Total inflow", "=B8+B9", ""),
    ("Less: paid to landowner", "=-B6", ""),
    ("Less: sales commission", f"=-{TR}H35", ""),
    ("Less: development & other costs", f"=-{DEVCOST}", "Optional input"),
    ("Developer net profit", "=SUM(B10:B13)", "Before taxes"),
    ("Developer margin on inflow", "=IF(B10=0,0,B14/B10)", ""),
    ("Return on land cost", "=IF(B6=0,0,B14/B6)", ""),
    ("Net realisation per sq yd sold (after commission)", f"=IF({TR}C35=0,0,(B8-{TR}H35)/({TR}C35*{AVG}))", "Compare with 19,000 in the brief"),
    ("SALES TEAM (30 people)", None, None),
    ("Total commission", f"={TR}H35", ""),
    ("Average per salesperson", f"={TR}H37", ""),
    ("Highest earner", f"={TR}H38", ""),
    ("Lowest earner", f"={TR}H39", ""),
    ("Overall commission rate", f"={TR}G35", "Commission / sales value"),
    ("CHECK", None, None),
    ("Plots sold in tracker", f"={TR}C35", ""),
    ("Plots available", "='Plot & Revenue'!B9", ""),
]
for i, (lab, f, note) in enumerate(prow):
    r = 5 + i
    if f is None:
        c = put(ps, f"A{r}", lab, fill=SUB, bold=True)
        for col in "BCD": put(ps, f"{col}{r}", None, fill=SUB)
        continue
    is_pct = "margin" in lab or "Return" in lab or "rate" in lab
    is_cnt = "Plots" in lab
    put(ps, f"A{r}", lab)
    put(ps, f"B{r}", f, PCT if is_pct else ('0' if is_cnt else INR))
    if not (is_pct or is_cnt or "per sq yd" in lab):
        put(ps, f"C{r}", f"=B{r}/10000000", '0.00')
    else:
        put(ps, f"C{r}", None)
    put(ps, f"D{r}", note)
for r in (6, 14, 19): ps[f"B{r}"].fill = KEY; ps[f"B{r}"].font = Font(bold=True); ps[f"C{r}"].fill = KEY
widths(ps, {"A": 48, "B": 18, "C": 12, "D": 36})

for s in wb.worksheets:
    s.sheet_view.showGridLines = False
wb.save(OUT)
print("saved")
