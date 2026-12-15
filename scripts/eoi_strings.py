"""Copy for the Aashray Homes Booking Form cum EOI (build_eoi.py).

Values used in tc / disc / decl / *note are inserted as HTML (they may hold <b>);
everything else is escaped. Add "hi" and "gu" dicts with the same keys to translate.
"""
CO = "Nebula Infraspace Pvt. Ltd."

# Document control: bump REV (and add a line to REV_HISTORY) every time the form changes.
DOC_NO = "AH-EOI-001"
REV_HISTORY = [
    ("00", "14 Dec 2026", "First draft"),
    ("01", "15 Dec 2026", "Added development charges (Rs 1,500 per sq yd) and home loan clause"),
    ("02", "15 Dec 2026", "Added document number and revision number"),
]
REV, REV_DATE = REV_HISTORY[-1][0], REV_HISTORY[-1][1]

E = {}
E["en"] = {
 "brand": "Aashray Homes",
 "place": "Residential plots · Changodar, Ahmedabad, Gujarat",
 "place_short": "Changodar, Ahmedabad",
 "title": "BOOKING FORM cum EXPRESSION OF INTEREST (EOI)",
 "company": CO,
 "promoter": "Company",
 "project": "Scheme",
 "form_no": "Form No.",
 "date": "Date",
 "page": "Page",
 "doc": f"Doc. No. {DOC_NO} · Rev. {REV} · {REV_DATE}",
 "draft": "DRAFT FOR REVIEW",
 "photo": "Affix recent<br>passport-size<br>photograph<br>of applicant",
 "optional": "(if any)",
 "sec1": "1. Applicant details",
 "sec2": "2. Co-applicant details",
 "sec3": "3. Plot details (tentative)",
 "sec4": "4. EOI amount paid",
 "sec5": "5. Sales partner / reference",
 "f": {
   "name": "Full name (as per PAN)", "rel": "S/o, D/o, W/o", "dob": "Date of birth",
   "occ": "Occupation", "pan": "PAN", "aadhaar": "Aadhaar no.",
   "addr": "Residential address", "city": "City", "state": "State", "pin": "PIN",
   "mob": "Mobile", "alt": "Alternate mobile", "email": "Email",
   "co_name": "Name", "co_rel": "Relation with applicant",
 },
 "p": {
   "plot": "Plot no. (tentative)", "alt": "Alternate plot no.", "area": "Approx. area (sq yd, SBU)",
   "rate": "Rate (Rs per sq yd, SBU)", "total": "Approx. consideration (Rs)",
   "dev": "Development charges: Rs 1,500 per sq yd (at present)", "devamt": "Approx. development charges (Rs)",
   "loan": "Home loan?", "loans": ["Yes", "No"],
   "plan": "Payment plan:", "plans": ["Down payment (full)", "EMI plan", "Not decided"],
   "note": "<b>Plot number and area are tentative.</b> The plot shown above is only the applicant's preference. "
           "Final plot number, plot area and consideration will be as per the final approved layout and the "
           "allotment letter. Development charges, stamp duty, registration charges, taxes and other charges are extra.",
 },
 "m": {
   "amt": "EOI amount (Rs)", "words": "In words",
   "mode": "Mode:", "modes": ["Cheque", "Demand draft", "RTGS / NEFT / IMPS"],
   "no": "Cheque / DD / UTR no.", "dt": "Dated", "bank": "Bank & branch",
   "note": f"All cheques / demand drafts must be drawn in favour of <b>“{CO}”</b> (account payee only). "
           "Bank transfers only to the company's own bank account. <b>No cash is accepted</b>, and the company is "
           "not responsible for any payment made to any individual or in any other name. Payment is subject to realisation.",
 },
 "s": {
   "name": "Sales partner name", "mob": "Mobile",
   "src": "How did you hear about us?",
   "srcs": ["Sales partner", "Friend / relative", "Site visit", "Social media", "Other"],
 },
 "tc_title": "TERMS & CONDITIONS OF EOI",
 "tc_head": "Terms and conditions",
 # (is_key, text)
 "tc": [
  (False, "<b>Nature of this form.</b> This form is only an Expression of Interest (EOI) by the applicant in the "
          "proposed scheme “Aashray Homes” at Changodar, Ahmedabad. It is not an allotment, an agreement to sell, "
          "or a sale of any plot, and it creates no right, title or interest in any plot or land in favour of the applicant."),
  (True,  "<b>Validity of 90 days.</b> This EOI is valid for <b>90 (ninety) days</b> from the date of this form "
          "(the “EOI Period”). Within the EOI Period the company will either invite the applicant to convert this EOI "
          "into a confirmed booking, or inform the applicant that it is not going ahead."),
  (True,  "<b>Full refund if the company does not go ahead.</b> If the company decides not to go ahead with the scheme, "
          "or with the allotment to the applicant, <b>for any reason whatsoever</b>, the <b>entire EOI amount will be "
          "refunded</b> to the applicant, without any deduction and without interest, within 30 days of such intimation. "
          "The same applies if no confirmed booking is offered by the end of the EOI Period. The applicant agrees to "
          "accept such refund as full and final settlement and shall have no other claim against the company."),
  (False, "<b>Conversion to booking.</b> On conversion, the EOI amount will be adjusted towards the booking amount / "
          "sale consideration of the plot allotted. Allotment will be by a separate allotment letter and agreement "
          "on the company's standard terms, which will then govern."),
  (False, "<b>Withdrawal by the applicant.</b> The applicant may withdraw this EOI by written request before it is "
          "converted into a booking. The EOI amount will then be refunded without interest within 30 days."),
  (False, "<b>Plot and rate.</b> The plot number is tentative and subject to availability on a first-come basis. "
          "The rate per sq yd entered on this form will apply to the final area of the plot allotted, if the booking "
          "is confirmed within the EOI Period. Stamp duty, registration, government taxes and levies, and other "
          "charges as per the allotment letter are payable extra by the applicant."),
  (True,  "<b>Development charges.</b> In addition to the plot rate, the applicant shall pay <b>development charges, "
          "at present Rs 1,500 (Rupees one thousand five hundred) per sq yd</b> of the plot area, towards roads, water, power "
          "and other common development. The rate applicable will be as stated in the allotment letter."),
  (False, "<b>Home loan.</b> A home loan is subject to the applicant's own eligibility and the lender's approval. "
          "The applicant has to apply for the loan himself / herself; the company will help by providing all required "
          "project and plot documents. Rejection or delay of a loan shall not relieve the applicant of the payment schedule."),
  (False, f"<b>Payments.</b> All payments shall be made only by cheque, demand draft or bank transfer in favour of "
          f"<b>“{CO}”</b>. Payments are subject to realisation. If a cheque is dishonoured, this EOI may be treated as "
          "cancelled. No cash shall be paid to any sales partner or employee."),
  (False, "<b>Approvals.</b> The scheme is subject to all required approvals and registrations, including under the "
          "Real Estate (Regulation and Development) Act, 2016 where applicable. No allotment or sale will be made "
          "before such approvals and registrations are in place."),
  (False, "<b>No transfer, no interest.</b> This EOI is personal to the applicant and cannot be transferred or "
          "assigned without the company's written consent. No interest is payable on the EOI amount."),
  (False, "<b>Communication and KYC.</b> The applicant will give true KYC documents (PAN, Aadhaar) and will inform "
          "the company of any change in address, mobile or email. Notices sent to the details on this form are valid."),
  (False, "<b>Jurisdiction.</b> This EOI is governed by the laws of India and courts at Ahmedabad shall have exclusive jurisdiction."),
 ],
 "disc_title": "Disclaimer: artistic presentation",
 "disc": "All brochures, layouts, master plans, site maps, pictures, renderings, 3D views and other marketing material "
         "are an <b>artistic presentation only</b> and shall not be construed as project data, drawings, specifications, "
         "amenities or any representation or offer whatsoever. <b>The final layout, plot numbers, plot areas, roads, "
         "common plots and amenities are subject to change</b> as per approvals from the competent authorities and the "
         "company's final plans. The applicant is well aware of this and has not relied on such material in signing this form.",
 "decl": "<b>Declaration.</b> I / We have read and understood the above terms and conditions and the disclaimer, "
         "in a language I / we understand, and I / we agree to them. The details given in this form are true and correct.",
 "sig1": "Signature of applicant", "sig2": "Signature of co-applicant", "sig3": f"For {CO} (Authorised signatory)",
 "place_lbl": "Place",
 "o": {
   "title": "FOR OFFICE USE AND RECEIPT",
   "sec": "For office use only",
   "recv_by": "Form received by", "recv_on": "Received on",
   "chk_head": ["Documents received", "Applicant", "Co-applicant"],
   "chk": ["PAN card (self-attested)", "Aadhaar card (self-attested)", "Passport-size photograph", "Address proof (if different)"],
   "realised": "Payment realised (Rs)", "realised_on": "Realised on",
   "status": "EOI status:", "statuses": ["Converted to booking", "Refunded", "Withdrawn"],
   "remarks": "Remarks",
   "sig_sales": "Sales partner / executive",
 },
 "r": {
   "cut": "cut here · applicant's copy",
   "title": "EOI RECEIPT",
   "from": "Received with thanks from Mr / Ms",
   "sum": "the sum of Rs", "words": "Rupees (in words)",
   "by": "by cheque / DD / UTR no.",
   "note": "towards the Expression of Interest for a plot in “Aashray Homes”, Changodar. This receipt is subject to "
           "realisation of the payment and to the terms and conditions of the EOI. It is not an allotment of any plot.",
 },
}
