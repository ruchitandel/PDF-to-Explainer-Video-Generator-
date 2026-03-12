import re


DEFAULTS = {
    # Scene 0: Overview
    "Borrower": "N/A",
    "Bank": "N/A",  
    "Branch": "N/A",
    "Location": "N/A",
    "Loan Account No": "N/A",
    "Date of Signing": "N/A",

    # Scene 1: Financials
    "Loan Amount": "N/A",
    "Loan Tenor": "N/A",
    "Installment Frequency": "N/A",
    "EMI Scheme": "N/A",
    "Interest Rate": "N/A",
    "Advance EMI Count": "N/A",  
    "Advance EMI Amount": "N/A",
    "EMI Amount": "N/A",

    # Scene 2: Timeline
    "EMI Start Date": "N/A",
    "EMI End Date": "N/A",

    # Scene 3: Charges
    "Processing Charges": "N/A",
    "Return Charges": "N/A",
    "Overdue EMI Interest": "N/A",
    "Statement Date": "N/A",
    "Collateral": "N/A"
}


def clean_text(text):
    return re.sub(r'\s+', ' ', text).strip()


def make_flexible(keyword):
    escaped = re.escape(keyword)
    return escaped.replace(r"\ ", r"[\s\n\"]+")


def extract_dynamic_bank_name(text):
    label_pattern = re.compile(r"(?:Lender|Bank Name)[\s:]+([A-Z][a-zA-Z\s\.]+)", re.IGNORECASE)
    match = label_pattern.search(text)
    if match:
        name = clean_text(match.group(1))
        if "branch" not in name.lower():
            return name

    bank_pattern = re.compile(r"\b((?:[A-Z][a-zA-Z]+\s+){0,3}Bank)\b")
    matches = bank_pattern.findall(text)
    for m in matches:
        clean_m = clean_text(m)
        lower_m = clean_m.lower()
        if "branch" in lower_m:
            continue
        if lower_m not in ["the bank", "reserve bank", "your bank", "any bank", "correspondent bank"]:
            return clean_m

    finance_pattern = re.compile(r"\b([A-Z][a-zA-Z]+\s+Finance)\b")
    match = finance_pattern.search(text)
    if match:
        return clean_text(match.group(1))

    return None


def extract_branch_name(text):
    pattern = re.compile(r"\b((?:[A-Za-z0-9]+\s+){1,4}Branch)\b", re.IGNORECASE)
    matches = pattern.findall(text)
    for m in matches:
        clean_m = clean_text(m)
        if clean_m.lower() not in ["bank branch", "your branch", "nearest branch"]:
            clean_m = re.sub(r"^\d{4}\s+", "", clean_m)
            return clean_m
    return None


def extract_money(text, keyword):
    regex = make_flexible(keyword) + r"[^\d]{0,200}?(?:Rs\.?|₹)\s*([\d,]+)"
    match = re.search(regex, text, re.IGNORECASE | re.DOTALL)
    if match:
        return f"₹{match.group(1)}"
    return None


def extract_date(text, keyword):
    regex = make_flexible(keyword) + r"[\s\"':,\|]*(\d{2}/\d{2}/\d{4})"
    match = re.search(regex, text, re.IGNORECASE | re.DOTALL)
    if match:
        return match.group(1)
    return None


def extract_percentage(text, keyword):
    if "rate" in keyword.lower():
        per_annum_match = re.search(r"(\d+(?:\.\d+)?\s*%)\s*Per Annum", text, re.IGNORECASE)
        if per_annum_match:
            return per_annum_match.group(1)

    regex = make_flexible(keyword) + r"[^\d]{0,150}?(\d+(?:\.\d+)?\s*%)"
    match = re.search(regex, text, re.IGNORECASE | re.DOTALL)
    if match:
        return match.group(1)
    return None


def extract_phrase(text, keyword):
    regex = make_flexible(keyword) + r"\s*[:\-\.]?\s*([^\n\r]+)"
    match = re.search(regex, text, re.IGNORECASE)
    if match:
        val = match.group(1)
        for stop_word in ["Loan", "Branch", "Date", "Rs.", "Signature", "(", "Lender", "Place"]:
            if stop_word in val:
                val = val.split(stop_word)[0]
        return clean_text(val)
    return None


def extract_specific_val(text, keywords_list):
    for keyword in keywords_list:
        regex = make_flexible(keyword) + r"[\"':,\s\n]*([A-Za-z0-9\s]+)"
        match = re.search(regex, text, re.IGNORECASE)
        if match:
            val = match.group(1).strip()
            for stop in ["EMI", "Interest", "Date", "Rs", "Advance", '"', ","]:
                if stop in val:
                    val = val.split(stop)[0]
            val = val.strip()
            if val and len(val) > 1:
                return val
    return None


# ================= MAIN LOGIC =================

def parse_pdf_data(text):
    if not text:
        return DEFAULTS.copy()

    flat_text = text.replace("\n", " ")
    data = DEFAULTS.copy()

    # --- Scene 0 ---
    bank = extract_dynamic_bank_name(flat_text)
    if bank:
        data["Bank"] = bank

    branch = extract_branch_name(flat_text)
    if branch:
        data["Branch"] = branch

    val = extract_phrase(text, "Name of the Borrower")
    if val:
        data["Borrower"] = val

    val = extract_phrase(text, "Place of signing")
    if val:
        data["Location"] = val

    val = extract_phrase(text, "Loan Account No")
    if val:
        data["Loan Account No"] = val.split(" ")[0]
    else:
        match = re.search(r"(PL-[A-Z]{3}-\d{4}-\d+)", text)
        if match:
            data["Loan Account No"] = match.group(1)

    val = extract_date(text, "Date of Signing")
    if val:
        data["Date of Signing"] = val

    # --- Scene 1 ---
    val = extract_money(text, "Loan Amount")
    if val:
        data["Loan Amount"] = val

    tenor_match = re.search(r"Loan[\s\n]+Tenor[\"':,\s]*(\d+\s*Months)", text, re.IGNORECASE)
    if tenor_match:
        data["Loan Tenor"] = tenor_match.group(1)

    freq_match = re.search(
        r"Installment[\s\n]+Frequency[\s\n]+(Monthly|Quarterly|Half[-\s]?Yearly|Yearly)",
        text,
        re.IGNORECASE
    )
    if freq_match:
        data["Installment Frequency"] = freq_match.group(1)

    val = extract_specific_val(text, ["EMI Scheme", "Scheme"])
    if val:
        data["EMI Scheme"] = val

    val = extract_percentage(text, "Interest Rate")
    if not val:
        val = extract_percentage(text, "Fixed Rate")
    if val:
        data["Interest Rate"] = val

    adv_count_match = re.search(
        r"Advance\s+EMI\s*\(No.?s\)[\s\n]*([0-9]+)",
        text,
        re.IGNORECASE
    )
    if adv_count_match:
        data["Advance EMI Count"] = adv_count_match.group(1)

    val = extract_money(text, "Advance EMI Amount")
    if val:
        data["Advance EMI Amount"] = val

    emi_match = re.search(
        r"(?<!Advance[\s\n])EMI[\s\n]+Amount[^\d]{0,50}?(?:Rs\.?|₹)\s*([\d,]+)",
        text,
        re.IGNORECASE
    )
    if emi_match:
        data["EMI Amount"] = f"₹{emi_match.group(1)}"

    # --- Scene 2 ---
    val = extract_date(text, "EMI Start Date")
    if val:
        data["EMI Start Date"] = val

    emi_end_match = re.search(
        r"EMI[\s\n]+End[\s\n]+Date[\s\n]+(\d{2}/\d{2}/\d{4})",
        text,
        re.IGNORECASE
    )
    if emi_end_match:
        data["EMI End Date"] = emi_end_match.group(1)

    # --- Scene 3 ---
    val = extract_money(text, "Processing")
    if val:
        data["Processing Charges"] = val

    val = extract_money(text, "Return Charges")
    if not val:
        val = extract_money(text, "dishonour")
    if not val:
        val = extract_money(text, "Bounce")
    if val:
        data["Return Charges"] = val + " + taxes"

    val = extract_percentage(text, "Overdue EMI interest")
    if val:
        data["Overdue EMI Interest"] = val + " per month"

    stmt_match = re.search(
        r"statement will be issued[:\s]*([0-9]+[a-z]*\s+[A-Za-z]+)",
        flat_text,
        re.IGNORECASE
    )
    if stmt_match:
        data["Statement Date"] = stmt_match.group(1)

    if "Unsecured" in text and "Security" in text:
        data["Collateral"] = "Unsecured"
    else:
        val = extract_phrase(text, "Details of Security")
        if not val:
            val = extract_phrase(text, "Collateral")
        if val:
            data["Collateral"] = val

    return data


def generate_scenes(text=None, language="en"):
    data = parse_pdf_data(text)

    scenes = []

    scenes.append({
        "scene_id": 0,
        "language": language,
        "title": "Agreement Details",
        "layout": "bullets",
        "image": "assets/images/cover.png",
        "bullets": [
            f"Borrower: {data['Borrower']}",
            f"Bank: {data['Bank']}",
            f"Branch: {data['Branch']}",
            f"Location: {data['Location']}",
            f"Loan Account No: {data['Loan Account No']}",
            f"Date of Signing: {data['Date of Signing']}"
        ],
        "narration": (
            f"Hello {data['Borrower']}. This is an overview of your loan with {data['Bank']} at the {data['Branch']} branch. "
            f"The loan account number is {data['Loan Account No'].replace('-', ' ')}. "
            f"The agreement was signed in {data['Location']} on {data['Date of Signing']}."
        )
    })

    scenes.append({
        "scene_id": 1,
        "language": language,
        "title": "Loan Financials",
        "layout": "bullets",
        "image": "assets/images/summary.png",
        "bullets": [
            f"Loan Amount: {data['Loan Amount']}",
            f"Loan Tenor: {data['Loan Tenor']}",
            f"Installment Frequency: {data['Installment Frequency']}",
            f"EMI Scheme: {data['EMI Scheme']}",
            f"Interest Rate: {data['Interest Rate']}",
            f"Advance EMI (No's): {data['Advance EMI Count']}",
            f"Advance EMI Amount: {data['Advance EMI Amount']}",
            f"EMI Amount: {data['EMI Amount']}"
        ],
        "narration": (
            f"The sanctioned loan amount is {data['Loan Amount']} for a total tenure of {data['Loan Tenor']}. "
            f"The installment frequency is {data['Installment Frequency']} and the EMI scheme followed is {data['EMI Scheme']}. "
            f"The applicable interest rate on this loan is {data['Interest Rate']}. "
            f"There are {data['Advance EMI Count']} advance EMIs amounting to {data['Advance EMI Amount']}. "
            f"The regular EMI amount payable is {data['EMI Amount']}."
        )
    })

    scenes.append({
        "scene_id": 2,
        "language": language,
        "title": "Repayment Timeline",
        "layout": "bullets",
        "image": "assets/images/calendar_next_month.png",
        "bullets": [
            f"EMI Start Date: {data['EMI Start Date']}",
            f"EMI End Date: {data['EMI End Date']}"
        ],
        "narration": (
            f"The EMI repayment will start from {data['EMI Start Date']} "
            f"and will end on {data['EMI End Date']}."
        )
    })

    scenes.append({
        "scene_id": 3,
        "language": language,
        "title": "Charges & Conditions",
        "layout": "bullets",
        "image": "assets/images/charges_summary.png",
        "bullets": [
            f"Processing Charges: {data['Processing Charges']}",
            f"Return Charges: {data['Return Charges']}",
            f"Overdue EMI Interest: {data['Overdue EMI Interest']}",
            f"Statement Date: {data['Statement Date']}",
            f"Collateral: {data['Collateral']}"
        ],
        "narration": (
            f"The processing charges applicable are {data['Processing Charges']}. "
            f"Return charges are {data['Return Charges']}. "
            f"In case of delay, overdue EMI interest will be charged at {data['Overdue EMI Interest']}. "
            f"The annual outstanding balance statement will be issued on {data['Statement Date']}. "
            f"The loan collateral status is {data['Collateral']}."
        )
    })

    return scenes