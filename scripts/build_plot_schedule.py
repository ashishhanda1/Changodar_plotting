"""Aashray Homes plot schedule (Excel): every plot number with its size, SBU area and price.

Source: Ashish's area table r1 (inputs/Area_table_SBU_r1_2026-12-18.xlsx): plot number and plot size in
sq yd SBU (super built-up), which is the size the plot is sold and priced on. Per Ashish, the
schedule shows SBU sizes only (no net plot area).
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
from openpyxl import load_workbook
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

def sbu_sizes():
    ws = load_workbook(os.path.join(B.ROOT, "inputs/Area_table_SBU_r1_2026-12-18.xlsx"), data_only=True).active
    rows = [(r[1], r[2]) for r in ws.iter_rows(values_only=True) if isinstance(r[1], int) and isinstance(r[2], (int, float))]
    assert [n for n, _ in rows] == list(range(1, 173)), "expected plots 1-172 in order"
    return [v for _, v in rows]

def main():
    SBU = sbu_sizes()
    wb = Workbook()
    # ---------------- Sheet 1: plot schedule ----------------
    ws = wb.active; ws.title = "Plot schedule"
    cols = [("Plot no.", 11), ("Plot size\n(sq yd SBU)", 16), ("Size band\n(sq yd SBU)", 16),
            ("Regular price\n(Rs)", 18), ("DP price, pay in\n14 days (Rs)", 19)]
    title_block(ws, "Plot schedule: number, size and price of every plot",
                "Changodar, Ahmedabad · 172 residential plots · final layout (Option 5, re1)", len(cols))
    # inputs
    ws["A5"], ws["D5"] = "Rate (Rs per sq yd SBU)", B.SELL
    ws["A6"], ws["D6"] = "DP discount (Rs per sq yd SBU)", B.DPDISC
    for ref in ("A5", "A6"): ws[ref].font = Font(name=F, size=9, color=MUT)
    for ref, fmt in (("D5", '#,##0'), ("D6", '#,##0')):
        ws[ref].font = Font(name=F, size=10, bold=True, color="0000FF"); ws[ref].number_format = fmt
        ws[ref].fill = fill("FFF6DC"); ws[ref].border = BOX
    for r in (5, 6): ws.merge_cells(f"A{r}:C{r}")
    ws["A7"] = "Blue cells are inputs; change them and every price updates."
    ws["A7"].font = Font(name=F, size=8, italic=True, color=MUT)
    H = 9
    for i, (h, w) in enumerate(cols, 1):
        c = ws.cell(H, i, h); c.font = Font(name=F, size=9, bold=True, color="FFFFFF"); c.fill = fill(GREEN)
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True); c.border = BOX
        ws.column_dimensions[chr(64 + i)].width = w
    ws.row_dimensions[H].height = 32
    first = H + 1
    band_f = lambda r: (f'IF(B{r}<=140,"Up to 140",IF(B{r}<=150,"141 – 150",IF(B{r}<=160,"151 – 160",'
                        f'IF(B{r}<=170,"161 – 170",IF(B{r}<=180,"171 – 180","Above 180")))))')
    for k, a in enumerate(SBU):
        r = first + k
        vals = [k + 1, a, "=" + band_f(r), f"=B{r}*$D$5", f"=B{r}*($D$5-$D$6)"]
        for i, v in enumerate(vals, 1):
            c = ws.cell(r, i, v); c.font = Font(name=F, size=9.5, color=INK, bold=(i == 1)); c.border = BOX
            c.alignment = Alignment(horizontal="center" if i in (1, 3) else "right")
            c.number_format = {2: "0.00", 4: "#,##,##0", 5: "#,##,##0"}.get(i, "General")
            if k % 2: c.fill = fill(CREAM)
    last = first + len(SBU) - 1
    # band colour chip on the plot number column, by SBU size
    for lo, hi, lab, col in SBU_BANDS:
        ws.conditional_formatting.add(f"C{first}:C{last}", FormulaRule(formula=[f'$C{first}="{lab}"'], fill=fill(col)))
    t = last + 1
    tot = [("Total", None), (f"=SUM(B{first}:B{last})", "#,##0.00"), (f"=COUNT(A{first}:A{last})&\" plots\"", None),
           (f"=SUM(D{first}:D{last})", "#,##,##0"), (f"=SUM(E{first}:E{last})", "#,##,##0")]
    for i, (v, fmt) in enumerate(tot, 1):
        c = ws.cell(t, i, v); c.font = Font(name=F, size=10, bold=True, color=GREEN); c.fill = fill("E8F0EC"); c.border = BOX
        c.alignment = Alignment(horizontal="center" if i in (1, 3) else "right")
        if fmt: c.number_format = fmt
    notes = ["Plot sizes are in sq yd SBU (super built-up). Prices are on the SBU size.",
             "Development charges (currently Rs 1,500 per sq yd), stamp duty, registration and GST are extra.",
             "* This project is conceptualised and should not be treated as a live or ready project. Areas, layout and prices are indicative and may change."]
    for j, n in enumerate(notes):
        c = ws.cell(t + 2 + j, 1, n); c.font = Font(name=F, size=8, italic=True, color=MUT)
    ws.freeze_panes = ws.cell(first, 2)
    ws.auto_filter.ref = f"A{H}:E{last}"
    ws.print_title_rows = f"{H}:{H}"
    ws.page_setup.orientation = "portrait"; ws.page_setup.paperSize = ws.PAPERSIZE_A4
    ws.page_setup.fitToWidth, ws.page_setup.fitToHeight = 1, 0; ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_margins = PageMargins(left=0.4, right=0.4, top=0.5, bottom=0.5)
    ws.oddFooter.left.text = DC.text("PS"); ws.oddFooter.right.text = "Page &P of &N"

    # ---------------- Sheet 2: summary ----------------
    s = wb.create_sheet("Summary")
    title_block(s, "Summary: plot sizes and value", "Live totals from the Plot schedule sheet", 5)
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
    P = "'Plot schedule'!"
    s["A5"] = "Plots by size (sq yd SBU)"; s["A5"].font = Font(name=F, size=12, bold=True, color=GREEN)
    head(6, ["Size band (sq yd SBU)", "No. of plots", "Total sq yd SBU", "Value at rate (Rs)", "Share of plots"])
    for j, (lo, hi, lab, col) in enumerate(SBU_BANDS):
        r = 7 + j
        rng = f"{P}$C${first}:$C${last}"
        row(r, [lab, f'=COUNTIF({rng},"{lab}")', f'=SUMIF({rng},"{lab}",{P}$B${first}:$B${last})',
                f'=SUMIF({rng},"{lab}",{P}$D${first}:$D${last})', f"=B{r}/$B$13"],
            [None, "0", "#,##0.0", "#,##,##0", "0.0%"])
        s.cell(r, 1).fill = fill(col)
    row(13, ["Total", "=SUM(B7:B12)", "=SUM(C7:C12)", "=SUM(D7:D12)", "=SUM(E7:E12)"],
        [None, "0", "#,##0.0", "#,##,##0", "0%"], bold=True, bg="E8F0EC")
    s["A15"] = "Quick facts"; s["A15"].font = Font(name=F, size=12, bold=True, color=GREEN)
    facts = [("Smallest plot (sq yd SBU)", f"=MIN({P}B{first}:B{last})", "0.0"),
             ("Largest plot (sq yd SBU)", f"=MAX({P}B{first}:B{last})", "0.0"),
             ("Most common plot (sq yd SBU)", f"=MODE({P}B{first}:B{last})", "0.0"),
             ("Lowest plot price (Rs)", f"=MIN({P}D{first}:D{last})", "#,##,##0"),
             ("Rate (Rs per sq yd SBU)", f"={P}D5", "#,##0")]
    for j, (lab, v, fmt) in enumerate(facts):
        row(16 + j, [lab, v, None, None, None], [None, fmt, None, None, None], bg=CREAM if j % 2 else None)
    s.cell(22, 1, DC.text("PS") + " · source: area table r1 (sq yd SBU), 18-12-2026").font = Font(name=F, size=8, italic=True, color=MUT)
    s.page_setup.orientation = "portrait"; s.page_setup.fitToWidth = 1; s.sheet_properties.pageSetUpPr.fitToPage = True
    s.oddFooter.left.text = DC.text("PS")
    wb.active = 0
    wb.save(OUT); print("wrote", OUT)

if __name__ == "__main__":
    main()
