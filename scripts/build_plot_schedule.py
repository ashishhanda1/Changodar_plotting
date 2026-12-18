"""Aashray Homes plot schedule (Excel): every plot number with its size, SBU area and price.

Source: inputs/Area_table_Option5.xlsx (plot area in sq m). Ashish's r1 table (18 Dec 2026,
inputs/Area_table_SBU_r1_2026-12-18.xlsx) lists the same 172 plots with identical SBU sq yd.
Doc no. AH-PS-001 (see doc_control.py). All totals, prices and band counts are live formulas.
Usage: python scripts/build_plot_schedule.py   -> output/Aashray_Homes_Plot_Schedule.xlsx
Then recalculate with LibreOffice so the file carries cached values (previews show numbers):
  soffice --headless --calc --convert-to xlsx --outdir /tmp/lo output/Aashray_Homes_Plot_Schedule.xlsx && cp /tmp/lo/Aashray_Homes_Plot_Schedule.xlsx output/
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.formatting.rule import FormulaRule
from openpyxl.worksheet.page import PageMargins
import build_brochure as B
import doc_control as DC

OUT = os.path.join(B.ROOT, "output", "Aashray_Homes_Plot_Schedule.xlsx")
GREEN, GOLD, CREAM, INK, MUT = "0E4D4A", "F6B940", "FBF7EF", "1C2B2A", "6B7473"
F = "Poppins"
thin = Side(style="thin", color="E3DCCD")
BOX = Border(top=thin, bottom=thin, left=thin, right=thin)
fill = lambda c: PatternFill("solid", fgColor=c)
# SBU sq yd bands, the same ones Ashish uses in his area table
SBU_BANDS = [(0, 140, "Up to 140", "FFF1D0"), (140, 150, "141 – 150", "FBDDA0"), (150, 160, "151 – 160", "F6C16E"),
             (160, 170, "161 – 170", "EEA157"), (170, 180, "171 – 180", "E58A4C"), (180, 9999, "Above 180", "DF7F45")]

def title_block(ws, title, sub, last_col):
    ws.sheet_view.showGridLines = False
    ws.row_dimensions[1].height = 34; ws.row_dimensions[2].height = 20; ws.row_dimensions[3].height = 18
    for r in (1, 2, 3):
        for c in range(1, last_col + 1): ws.cell(r, c).fill = fill(GREEN)
    ws.cell(1, 1, "Aashray Homes").font = Font(name=F, size=20, bold=True, color=GOLD)
    ws.cell(1, 1).alignment = Alignment(vertical="center", indent=1)
    ws.cell(2, 1, title).font = Font(name=F, size=12, bold=True, color="FFFFFF")
    ws.cell(2, 1).alignment = Alignment(indent=1)
    ws.cell(3, 1, sub).font = Font(name=F, size=9, color="D7E7E4")
    ws.cell(3, 1).alignment = Alignment(indent=1)
    c = ws.cell(1, last_col, DC.text("PS")); c.font = Font(name=F, size=8, color="D7E7E4"); c.alignment = Alignment(horizontal="right", vertical="top")

def main():
    wb = Workbook()
    # ---------------- Sheet 1: plot schedule ----------------
    ws = wb.active; ws.title = "Plot schedule"
    cols = [("Plot no.", 10), ("Plot area\n(sq m)", 13), ("Plot area\n(sq yd)", 13), ("SBU area\n(sq yd)", 13),
            ("Size band\n(SBU sq yd)", 15), ("Regular price\n(Rs)", 17), ("DP price, pay in\n14 days (Rs)", 18)]
    title_block(ws, "Plot schedule: number, size and price of every plot",
                "Changodar, Ahmedabad · 172 residential plots · final layout (Option 5, re1)", len(cols))
    # inputs
    ws["A5"], ws["D5"] = "Rate (Rs per sq yd SBU)", B.SELL
    ws["A6"], ws["D6"] = "DP discount (Rs per sq yd SBU)", B.DPDISC
    ws["A7"], ws["D7"] = "SBU factor (plot area / SBU area)", 1 - B.LOAD
    ws["E5"], ws["G5"] = "1 sq m =", B.CONV
    ws["E6"] = "sq yd"
    for ref in ("A5", "A6", "A7", "E5", "E6"): ws[ref].font = Font(name=F, size=9, color=MUT)
    for ref, fmt in (("D5", '#,##0'), ("D6", '#,##0'), ("D7", '0.00'), ("G5", '0.000')):
        ws[ref].font = Font(name=F, size=10, bold=True, color="0000FF"); ws[ref].number_format = fmt
        ws[ref].fill = fill("FFF6DC"); ws[ref].border = BOX
    ws["E6"].value = None
    for r in (5, 6, 7): ws.merge_cells(f"A{r}:C{r}")
    ws["E7"] = "Blue cells are inputs; change them and every price updates."
    ws["E7"].font = Font(name=F, size=8, italic=True, color=MUT)
    H = 9
    for i, (h, w) in enumerate(cols, 1):
        c = ws.cell(H, i, h); c.font = Font(name=F, size=9, bold=True, color="FFFFFF"); c.fill = fill(GREEN)
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True); c.border = BOX
        ws.column_dimensions[chr(64 + i)].width = w
    ws.row_dimensions[H].height = 32
    first = H + 1
    band_f = lambda r: (f'IF(D{r}<=140,"Up to 140",IF(D{r}<=150,"141 – 150",IF(D{r}<=160,"151 – 160",'
                        f'IF(D{r}<=170,"161 – 170",IF(D{r}<=180,"171 – 180","Above 180")))))')
    for k, a in enumerate(B.AREAS):
        r = first + k
        vals = [k + 1, a, f"=B{r}*$G$5", f"=B{r}/$D$7*$G$5", "=" + band_f(r), f"=D{r}*$D$5", f"=D{r}*($D$5-$D$6)"]
        for i, v in enumerate(vals, 1):
            c = ws.cell(r, i, v); c.font = Font(name=F, size=9.5, color=INK, bold=(i == 1)); c.border = BOX
            c.alignment = Alignment(horizontal="center" if i in (1, 5) else "right")
            c.number_format = {2: "0.00", 3: "0.0", 4: "0.0", 6: "#,##,##0", 7: "#,##,##0"}.get(i, "General")
            if k % 2: c.fill = fill(CREAM)
    last = first + len(B.AREAS) - 1
    # band colour chip on the plot number column, by SBU size
    for lo, hi, lab, col in SBU_BANDS:
        ws.conditional_formatting.add(f"E{first}:E{last}", FormulaRule(formula=[f'$E{first}="{lab}"'], fill=fill(col)))
    t = last + 1
    tot = [("Total", None), (f"=SUM(B{first}:B{last})", "#,##0.00"), (f"=SUM(C{first}:C{last})", "#,##0.0"),
           (f"=SUM(D{first}:D{last})", "#,##0.0"), (f"=COUNT(A{first}:A{last})&\" plots\"", None),
           (f"=SUM(F{first}:F{last})", "#,##,##0"), (f"=SUM(G{first}:G{last})", "#,##,##0")]
    for i, (v, fmt) in enumerate(tot, 1):
        c = ws.cell(t, i, v); c.font = Font(name=F, size=10, bold=True, color=GREEN); c.fill = fill("E8F0EC"); c.border = BOX
        c.alignment = Alignment(horizontal="center" if i in (1, 5) else "right")
        if fmt: c.number_format = fmt
    notes = ["SBU area = plot area / 0.61 (your plot plus its share of roads and common plots). Prices are on SBU area.",
             "Development charges (currently Rs 1,500 per sq yd), stamp duty, registration and GST are extra.",
             "* This project is conceptualised and should not be treated as a live or ready project. Areas, layout and prices are indicative and may change."]
    for j, n in enumerate(notes):
        c = ws.cell(t + 2 + j, 1, n); c.font = Font(name=F, size=8, italic=True, color=MUT)
    ws.freeze_panes = ws.cell(first, 2)
    ws.auto_filter.ref = f"A{H}:G{last}"
    ws.print_title_rows = f"{H}:{H}"
    ws.page_setup.orientation = "portrait"; ws.page_setup.paperSize = ws.PAPERSIZE_A4
    ws.page_setup.fitToWidth, ws.page_setup.fitToHeight = 1, 0; ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_margins = PageMargins(left=0.4, right=0.4, top=0.5, bottom=0.5)
    ws.oddFooter.left.text = DC.text("PS"); ws.oddFooter.right.text = "Page &P of &N"

    # ---------------- Sheet 2: summary ----------------
    s = wb.create_sheet("Summary")
    title_block(s, "Summary: area statement and plot sizes", "Live totals from the Plot schedule sheet", 5)
    for col, w in zip("ABCDE", (40, 16, 16, 18, 16)): s.column_dimensions[col].width = w
    def head(r, labels):
        for i, h in enumerate(labels, 1):
            c = s.cell(r, i, h); c.font = Font(name=F, size=9, bold=True, color="FFFFFF"); c.fill = fill(GREEN)
            c.alignment = Alignment(horizontal="left" if i == 1 else "right"); c.border = BOX
    def row(r, vals, fmts, bold=False, bg=None):
        for i, (v, f) in enumerate(zip(vals, fmts), 1):
            c = s.cell(r, i, v); c.font = Font(name=F, size=10, bold=bold, color=GREEN if bold else INK); c.border = BOX
            c.alignment = Alignment(horizontal="left" if i == 1 else "right")
            if f: c.number_format = f
            if bg: c.fill = fill(bg)
    s["A5"] = "Area statement"; s["A5"].font = Font(name=F, size=12, bold=True, color=GREEN)
    head(6, ["Item", "Area (sq m)", "Area (sq yd)", "% of site", ""])
    P = "'Plot schedule'!"
    rows = [("172 residential plots", f"=SUM({P}B{first}:B{last})"), ("RCC internal roads", B.road), ("4 common plots", B.cop),
            ("Other landscaped open spaces (balance)", "=B11-SUM(B7:B9)")]
    for j, (lab, v) in enumerate(rows):
        r = 7 + j
        row(r, [lab, v, f"=B{r}*{P}$G$5", f"=B{r}/$B$11", None], [None, "#,##0", "#,##0", "0.0%", None], bg=CREAM if j % 2 else None)
    row(11, ["Total site area", B.land, f"=B11*{P}$G$5", "=SUM(D7:D10)", None], [None, "#,##0", "#,##0", "0.0%", None], bold=True, bg="E8F0EC")
    s["A13"] = "Plots by size (SBU sq yd)"; s["A13"].font = Font(name=F, size=12, bold=True, color=GREEN)
    head(14, ["Size band (SBU sq yd)", "No. of plots", "SBU sq yd", "Value at rate (Rs)", "Share of plots"])
    for j, (lo, hi, lab, col) in enumerate(SBU_BANDS):
        r = 15 + j
        rng = f"{P}$E${first}:$E${last}"
        row(r, [lab, f'=COUNTIF({rng},"{lab}")', f'=SUMIF({rng},"{lab}",{P}$D${first}:$D${last})',
                f'=SUMIF({rng},"{lab}",{P}$F${first}:$F${last})', f"=B{r}/$B$21"],
            [None, "0", "#,##0.0", "#,##,##0", "0.0%"])
        s.cell(r, 1).fill = fill(col)
    row(21, ["Total", "=SUM(B15:B20)", "=SUM(C15:C20)", "=SUM(D15:D20)", "=SUM(E15:E20)"],
        [None, "0", "#,##0.0", "#,##,##0", "0%"], bold=True, bg="E8F0EC")
    s["A23"] = "Quick facts"; s["A23"].font = Font(name=F, size=12, bold=True, color=GREEN)
    facts = [("Smallest plot (SBU sq yd)", f"=MIN({P}D{first}:D{last})", "0.0"),
             ("Largest plot (SBU sq yd)", f"=MAX({P}D{first}:D{last})", "0.0"),
             ("Most common plot (SBU sq yd)", f"=MODE({P}D{first}:D{last})", "0.0"),
             ("Lowest plot price (Rs)", f"=MIN({P}F{first}:F{last})", "#,##,##0"),
             ("Rate (Rs per sq yd SBU)", f"={P}D5", "#,##0")]
    for j, (lab, v, fmt) in enumerate(facts):
        row(24 + j, [lab, v, None, None, None], [None, fmt, None, None, None], bg=CREAM if j % 2 else None)
    s.cell(30, 1, DC.text("PS") + " · source: architect's area table, Option 5 (r1, 18-12-2026)").font = Font(name=F, size=8, italic=True, color=MUT)
    s.page_setup.orientation = "portrait"; s.page_setup.fitToWidth = 1; s.sheet_properties.pageSetUpPr.fitToPage = True
    s.oddFooter.left.text = DC.text("PS")
    wb.active = 0
    wb.save(OUT); print("wrote", OUT)

if __name__ == "__main__":
    main()
