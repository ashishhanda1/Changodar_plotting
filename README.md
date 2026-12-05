# Changodar Plotting Project: Sales Plan

Plot sales plan for 25,000 sq yd of land divided into 150 sq yd plots (166 plots).

## Files

**v2 (actual layout, Option 5, Dec 2026):** `output/Plotting_Sales_Plan_v2.xlsx` and `output/Plotting_Sales_Plan_Summary_v2.pdf`
use the architect's layout in `inputs/` (172 plots, priced on SBU area = net area / 0.61; 26,712 sq yd to sell; Rs 53.42 Cr gross at Rs 20,000).
Adds a Plot Schedule sheet with every plot's area and price. Build: `python scripts/build_xlsx_v2.py`, recalculate with soffice, then `python scripts/build_pdf_v2.py`.
The v1 files below are kept for comparison.

**Brochure (affordable housing, Dec 2026):** `output/brochure/Changodar_Plots_Brochure_<English|Hindi|Gujarati>.pdf`, 4 A4 pages:
cover, project and amenities (RCC roads, water and power connection to each plot, entry gate), layout and plot sizes, price and payment.
Carries the disclaimer that the project is conceptualised and not a live or ready project. Copy is in `scripts/brochure_strings.py`.
**Site map (customer plot locator):** `output/brochure/Aashiyana_Homes_Site_Map_<Lang>.pdf`, A3 landscape: page 1 is a colour-coded map of all 172 plots
(numbers, size bands, RCC roads, 4 common plots, entry gate); page 2 is a plot directory with each plot's area and price.
The map is traced from the layout PDF into `assets/brochure/site_geometry.json` by `scripts/extract_site_geometry.py` (OpenCV + Tesseract, checked against the area table);
`python scripts/build_sitemap.py` draws it. The brochures' layout page uses the same map.
**Master plan (illustrated):** `output/brochure/Aashiyana_Homes_Master_Plan_<Lang>.pdf` and `.png`, A3 landscape: same plots and numbers, plus grand entry gate
and security cabin, tree-lined roads, boundary plantation, compound wall and landscaped common plots (proposed uses). Build: `python scripts/build_masterplan.py`.
Build: `pip install playwright openpyxl && python scripts/build_brochure.py` (uses Chromium; fonts Poppins, Hind, Hind Vadodara from Google Fonts).

- `output/Plotting_Sales_Plan.xlsx`: workbook with live formulas. Yellow cells are inputs.
  Sheets: Inputs, Commission Ladder, Plot & Revenue, Salesperson Tracker (30 people), Payment Plans (DP vs EMI), Profit Summary.
- `output/Plotting_Sales_Plan_Summary.pdf`: 3-page summary of the plan.
- `output/Changodar_Plots_Marketing.pptx`: 10-slide marketing deck for buyers and sales partners (layout, pricing, DP vs EMI, ladder income, how to book). Contact on the last slide: Harman Ram, +91 7777999896.
- `output/R2_Sales_Plan.xlsx`: R2 plan, salespeople earn a fixed INR per sq yd (1 plot Rs 1,700; 2 to 4 plots Rs 1,800; 5+ plots Rs 2,000, applied to all plots). 30-person tracker, R1 vs R2 comparison, developer margin.
- `output/R2_Sales_Partner_Plan.pptx`: 9-slide deck for sales partners only, explaining R2.
- Hindi and Gujarati versions of both decks: `*_Hindi.pptx`, `*_Gujarati.pptx`. They use the Nirmala UI font (included with Windows and Office).
- `output/Land_Deal_Payment_Plan.xlsx`: private plan for the landowners. Rs 37.5 Cr paid over 8 months (10% token at signing, then monthly), partner split, 1% TDS, a check of whether the developer's plot sales can fund each payment, and a safeguards checklist.
- `output/Land_Deal_Plan_for_Landowners.pptx`: 10-slide deck of the same plan for the two partners.
- `assets/<lang>/`: illustrations per language (en, hi, gu).
- `scripts/`: `build_xlsx.py`, `build_pdf.py`, `build_images.py`, `build_deck.py` regenerate everything.

## Key numbers (default inputs, sample sales split)

| Item | Figure |
|---|---|
| Plots | 166 x 150 sq yd (100 sq yd left over) |
| Landowner receives (25,000 x Rs 15,000) | Rs 37.50 Cr |
| Regular plot price (Rs 20,000/sq yd) | Rs 30.00 lakh |
| DP plot price (Rs 19,500/sq yd, pay in 14 days) | Rs 29.25 lakh |
| 4-month EMI, 15% p.a. flat | Rs 7,87,500 x 4 = Rs 31.50 lakh |
| Sales commission (30 people, 5% to 8% ladder) | Rs 3.69 Cr |
| Developer net profit (before costs and tax) | Rs 9.46 Cr |

## Regenerate

```bash
pip install openpyxl reportlab matplotlib python-pptx
python scripts/build_xlsx.py
# Recalculate so cached values are stored (needed by the PDF script):
soffice --headless --convert-to xlsx --outdir output/recalc output/Plotting_Sales_Plan.xlsx
mv output/recalc/Plotting_Sales_Plan.xlsx output/ && rmdir output/recalc
python scripts/build_pdf.py
for l in en hi gu; do python scripts/build_images.py $l; python scripts/build_deck.py $l; python scripts/build_r2_deck.py $l; done
python scripts/build_r2_xlsx.py   # then recalculate with soffice as above
python scripts/build_land_xlsx.py # recalculate with soffice, then:
python scripts/build_land_deck.py
```

Translations live in `scripts/strings_hi.py` and `scripts/strings_gu.py` (English text is the key). Images need Noto Sans Devanagari / Gujarati fonts (`apt install fonts-noto-core`) and Pillow with raqm.

## Premium brochure and 4-fold marketing brochure (Dec 2026)

- `scripts/build_premium.py` builds `output/brochure/Aashiyana_Homes_Premium_Brochure_<Lang>.pdf` (A4 landscape, 13 pages)
  and `Aashiyana_Homes_Marketing_Brochure_<Lang>.pdf` (4-fold, 2 sides x 4 panels of 100 x 210 mm) in English, Hindi and Gujarati.
- Copy lives in `scripts/premium_strings.py` (plus the shared `brochure_strings.py`).
- Images in `assets/brochure/premium/`: 3D master plan renders from `scripts/build_3d.py` (three.js, vendored in `assets/vendor/`),
  AI artist's impressions (gate, common plots, road, utilities, upscaled 4x with ESRGAN), and the villa / common-plot
  reference renders supplied by Ashish from the BTR project.
