import json
import sys
from pathlib import Path
from dotenv import load_dotenv

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

load_dotenv(BACKEND_DIR / ".env")

from db.connection import get_connection


def fmt_inr(n: int) -> str:
    """Format integer in Indian numbering style (e.g. 1,20,000)."""
    neg = n < 0
    s = str(abs(n))
    if len(s) <= 3:
        res = s
    else:
        res = s[-3:]
        s = s[:-3]
        while len(s) > 2:
            res = s[-2:] + "," + res
            s = s[:-2]
        if s:
            res = s + "," + res
    return f"-{res}" if neg else res


def text_cell(en: str, ta: str) -> dict:
    return {"type": "text", "en": en, "ta": ta}


def input_cell(cell_id: str, expected: int) -> dict:
    return {"type": "input", "cell_id": cell_id, "expected": expected}


def empty_cell() -> dict:
    return {"type": "empty"}


# ---------------------------------------------------------------------------
# Archetype 1: Statement of Profit or Loss (Q1 - Q5)
# ---------------------------------------------------------------------------
def build_pl_set(
    q_num: int,
    set_num: int,
    opening_cap: int,
    closing_cap: int,
    add_cap: int,
    drawings: int,
    missing_field: str | None,
    year_label_en: str,
    year_label_ta: str,
    open_date_en: str,
    open_date_ta: str,
    close_date_en: str,
    close_date_ta: str,
    drawings_label_en: str = "Drawings during the year",
    drawings_label_ta: str = "அவ்வாண்டின் எடுப்புகள்",
) -> dict:
    adjusted_closing = closing_cap + drawings - add_cap
    profit_or_loss = adjusted_closing - opening_cap
    is_profit = profit_or_loss >= 0

    def given_val(field: str, val: int) -> str:
        return "?" if missing_field == field else fmt_inr(val)

    given_rows = [
        {
            "en": [f"Capital at the beginning ({open_date_en})", given_val("opening", opening_cap)],
            "ta": [f"தொடக்க முதல் ({open_date_ta})", given_val("opening", opening_cap)],
        },
        {
            "en": [f"Capital at the end ({close_date_en})", given_val("closing", closing_cap)],
            "ta": [f"இறுதி முதல் ({close_date_ta})", given_val("closing", closing_cap)],
        },
        {
            "en": ["Additional capital introduced during the year", given_val("add_cap", add_cap)],
            "ta": ["அவ்வாண்டில் கொண்டுவந்த கூடுதல் முதல்", given_val("add_cap", add_cap)],
        },
        {
            "en": [drawings_label_en, given_val("drawings", drawings)],
            "ta": [drawings_label_ta, given_val("drawings", drawings)],
        },
    ]
    if missing_field in ("opening", "closing", "drawings"):
        pl_text_en = f"{'Profit' if is_profit else 'Loss'} for the year ending {close_date_en}"
        pl_text_ta = f"{close_date_ta} ஆம் நாளோடு முடிவடையும் ஆண்டில் {'இலாபம்' if is_profit else 'நட்டம்'}"
        given_rows.append(
            {
                "en": [pl_text_en, fmt_inr(abs(profit_or_loss))],
                "ta": [pl_text_ta, fmt_inr(abs(profit_or_loss))],
            }
        )

    prompt_en = (
        f"From the following particulars, find out the {'missing figure' if missing_field else 'profit or loss'}:"
    )
    prompt_ta = (
        f"பின்வரும் விவரங்களிலிருந்து {'விடுபட்ட தகவலைக் காணவும்' if missing_field else 'இலாபம் அல்லது நட்டம் கண்டறியவும்'}:"
    )

    total_after_drawings = closing_cap + drawings
    result_label_en = "Profit for the year" if is_profit else "Loss for the year"
    result_label_ta = "அவ்வாண்டின் இலாபம்" if is_profit else "அவ்வாண்டின் நட்டம்"

    answer_tables = [
        {
            "id": "statement_pl",
            "title_en": f"Statement of Profit or Loss for the year ended {close_date_en}",
            "title_ta": f"{year_label_ta} இலாப நட்ட அறிக்கை",
            "columns": [
                {"key": "particulars", "label_en": "Particulars", "label_ta": "விவரம்", "type": "label"},
                {"key": "amount", "label_en": "Amount (₹)", "label_ta": "தொகை (₹)", "type": "amount"},
            ],
            "rows": [
                [
                    text_cell(f"Closing capital ({close_date_en})", f"இறுதி முதல் ({close_date_ta})"),
                    input_cell("closing_cap", closing_cap),
                ],
                [
                    text_cell(f"Add: {drawings_label_en}", f"கூட்டுக: {drawings_label_ta}"),
                    input_cell("drawings", drawings),
                ],
                [
                    text_cell("Total", "மொத்தம்"),
                    input_cell("total_after_drawings", total_after_drawings),
                ],
                [
                    text_cell("Less: Additional capital", "கழிக்க: கூடுதல் முதல்"),
                    input_cell("add_cap", add_cap),
                ],
                [
                    text_cell("Adjusted closing capital", "சரிக்கட்டப்பட்ட இறுதி முதல்"),
                    input_cell("adjusted_closing", adjusted_closing),
                ],
                [
                    text_cell(f"Less: Opening capital ({open_date_en})", f"கழிக்க: தொடக்க முதல் ({open_date_ta})"),
                    input_cell("opening_cap", opening_cap),
                ],
                [
                    text_cell(result_label_en, result_label_ta),
                    input_cell("profit_or_loss", profit_or_loss),
                ],
            ],
        }
    ]

    if missing_field is None:
        exp_en = (
            f"1. Start with Closing Capital = ₹{fmt_inr(closing_cap)}.\n"
            f"2. Add Drawings = ₹{fmt_inr(closing_cap)} + ₹{fmt_inr(drawings)} = ₹{fmt_inr(total_after_drawings)}.\n"
            f"3. Less Additional Capital = ₹{fmt_inr(total_after_drawings)} - ₹{fmt_inr(add_cap)} = ₹{fmt_inr(adjusted_closing)} (Adjusted Closing Capital).\n"
            f"4. Less Opening Capital = ₹{fmt_inr(adjusted_closing)} - ₹{fmt_inr(opening_cap)} = ₹{fmt_inr(profit_or_loss)} "
            f"({'Profit' if is_profit else 'Loss'})."
        )
        exp_ta = (
            f"1. இறுதி முதல் = ₹{fmt_inr(closing_cap)}.\n"
            f"2. எடுப்புகளைக் கூட்டவும் = ₹{fmt_inr(closing_cap)} + ₹{fmt_inr(drawings)} = ₹{fmt_inr(total_after_drawings)}.\n"
            f"3. கூடுதல் முதலைக் கழிக்கவும் = ₹{fmt_inr(total_after_drawings)} - ₹{fmt_inr(add_cap)} = ₹{fmt_inr(adjusted_closing)} (சரிக்கட்டப்பட்ட இறுதி முதல்).\n"
            f"4. தொடக்க முதலைக் கழிக்கவும் = ₹{fmt_inr(adjusted_closing)} - ₹{fmt_inr(opening_cap)} = ₹{fmt_inr(profit_or_loss)} "
            f"({'இலாபம்' if is_profit else 'நட்டம்'})."
        )
        exp_tanglish = (
            f"1. First Closing Capital ₹{fmt_inr(closing_cap)} eduthukonga.\n"
            f"2. Adhoda Drawings ₹{fmt_inr(drawings)} add pannunga → ₹{fmt_inr(total_after_drawings)} varum.\n"
            f"3. Additional Capital ₹{fmt_inr(add_cap)} minus pannunga → Adjusted Closing Capital ₹{fmt_inr(adjusted_closing)} kidaikum.\n"
            f"4. Idhula irundhu Opening Capital ₹{fmt_inr(opening_cap)} minus panna, answer ₹{fmt_inr(profit_or_loss)} "
            f"({'Profit' if is_profit else 'Loss'})!"
        )
    else:
        exp_en = (
            f"Write the Statement of Profit or Loss with known values and work backwards:\n"
            f"• Adjusted Closing Capital = Opening Capital (₹{fmt_inr(opening_cap)}) + Profit/Loss (₹{fmt_inr(profit_or_loss)}) = ₹{fmt_inr(adjusted_closing)}.\n"
            f"• Closing Capital + Drawings = ₹{fmt_inr(adjusted_closing)} + ₹{fmt_inr(add_cap)} = ₹{fmt_inr(total_after_drawings)}.\n"
            f"• Hence, Opening Capital = ₹{fmt_inr(opening_cap)}, Closing Capital = ₹{fmt_inr(closing_cap)}, Drawings = ₹{fmt_inr(drawings)}."
        )
        exp_ta = (
            f"தெரிந்த மதிப்புகளை இலாப நட்ட அறிக்கையில் இட்டு பின்னோக்கி கணக்கிடவும்:\n"
            f"• சரிக்கட்டப்பட்ட இறுதி முதல் = ₹{fmt_inr(adjusted_closing)}.\n"
            f"• இறுதி முதல் + எடுப்புகள் = ₹{fmt_inr(total_after_drawings)}.\n"
            f"• எனவே தொடக்க முதல் = ₹{fmt_inr(opening_cap)}, இறுதி முதல் = ₹{fmt_inr(closing_cap)}, எடுப்புகள் = ₹{fmt_inr(drawings)}."
        )
        exp_tanglish = (
            f"Therinja values-a Statement of P&L format-la podunga, apram reverse-la missing value kandupidinga:\n"
            f"• Adjusted Closing Capital = ₹{fmt_inr(adjusted_closing)}.\n"
            f"• Closing Capital + Drawings = ₹{fmt_inr(total_after_drawings)}.\n"
            f"• So missing value: Opening Capital = ₹{fmt_inr(opening_cap)}, Closing Capital = ₹{fmt_inr(closing_cap)}, Drawings = ₹{fmt_inr(drawings)}."
        )

    return {
        "set_number": set_num,
        "prompt_en": prompt_en,
        "prompt_ta": prompt_ta,
        "given_data": {
            "tables": [
                {
                    "title_en": "Particulars",
                    "title_ta": "விவரம்",
                    "headers_en": ["Particulars", "Amount (₹)"],
                    "headers_ta": ["விவரம்", "தொகை (₹)"],
                    "rows": given_rows,
                }
            ],
            "notes_en": [],
            "notes_ta": [],
        },
        "answer_tables": answer_tables,
        "explanation_en": exp_en,
        "explanation_ta": exp_ta,
        "explanation_tanglish": exp_tanglish,
    }


# ---------------------------------------------------------------------------
# Archetype 2: Statement of Affairs (+ Profit/Loss) (Q6 - Q9)
# ---------------------------------------------------------------------------
def build_soa_table(
    table_id: str,
    title_en: str,
    title_ta: str,
    liabilities: list[tuple[str, str, int]],
    assets: list[tuple[str, str, int]],
    capital_key: str,
    capital_val: int,
) -> dict:
    # Pair liabilities (plus capital as balancing figure) with assets
    all_liab = liabilities + [("Capital (Balancing figure)", "முதல் (இருப்பு கட்டும் தொகை)", capital_val)]
    total = sum(x[2] for x in assets)
    max_len = max(len(all_liab), len(assets))
    rows = []
    for i in range(max_len):
        row = []
        if i < len(all_liab):
            en, ta, val = all_liab[i]
            cid = capital_key if i == len(all_liab) - 1 else f"{table_id}_l_{i}"
            row.extend([text_cell(en, ta), input_cell(cid, val)])
        else:
            row.extend([empty_cell(), empty_cell()])
        if i < len(assets):
            en, ta, val = assets[i]
            row.extend([text_cell(en, ta), input_cell(f"{table_id}_a_{i}", val)])
        else:
            row.extend([empty_cell(), empty_cell()])
        rows.append(row)

    rows.append([
        text_cell("Total", "மொத்தம்"),
        input_cell(f"{table_id}_total_l", total),
        text_cell("Total", "மொத்தம்"),
        input_cell(f"{table_id}_total_a", total),
    ])

    return {
        "id": table_id,
        "title_en": title_en,
        "title_ta": title_ta,
        "columns": [
            {"key": "liabilities", "label_en": "Liabilities", "label_ta": "பொறுப்புகள்", "type": "label"},
            {"key": "l_amt", "label_en": "Amount (₹)", "label_ta": "தொகை (₹)", "type": "amount"},
            {"key": "assets", "label_en": "Assets", "label_ta": "சொத்துகள்", "type": "label"},
            {"key": "a_amt", "label_en": "Amount (₹)", "label_ta": "தொகை (₹)", "type": "amount"},
        ],
        "rows": rows,
    }


def build_ledger_table(
    table_id: str,
    title_en: str,
    title_ta: str,
    debit_items: list[tuple[str, str, str, int]],
    credit_items: list[tuple[str, str, str, int]],
    total: int,
) -> dict:
    max_len = max(len(debit_items), len(credit_items))
    rows = []
    for i in range(max_len):
        row = []
        if i < len(debit_items):
            cid, en, ta, val = debit_items[i]
            row.extend([text_cell(en, ta), input_cell(cid, val)])
        else:
            row.extend([empty_cell(), empty_cell()])
        if i < len(credit_items):
            cid, en, ta, val = credit_items[i]
            row.extend([text_cell(en, ta), input_cell(cid, val)])
        else:
            row.extend([empty_cell(), empty_cell()])
        rows.append(row)

    rows.append([
        text_cell("Total", "மொத்தம்"),
        input_cell(f"{table_id}_total_dr", total),
        text_cell("Total", "மொத்தம்"),
        input_cell(f"{table_id}_total_cr", total),
    ])

    return {
        "id": table_id,
        "title_en": title_en,
        "title_ta": title_ta,
        "columns": [
            {"key": "dr_part", "label_en": "Dr. Particulars", "label_ta": "பற்று விவரம்", "type": "label"},
            {"key": "dr_amt", "label_en": "Amount (₹)", "label_ta": "தொகை (₹)", "type": "amount"},
            {"key": "cr_part", "label_en": "Cr. Particulars", "label_ta": "வரவு விவரம்", "type": "label"},
            {"key": "cr_amt", "label_en": "Amount (₹)", "label_ta": "தொகை (₹)", "type": "amount"},
        ],
        "rows": rows,
    }


def make_pl_table(
    table_id: str,
    title_en: str,
    title_ta: str,
    closing_cap: int,
    drawings: int,
    add_cap: int,
    opening_cap: int,
) -> dict:
    total_d = closing_cap + drawings
    adj = total_d - add_cap
    pl = adj - opening_cap
    return {
        "id": table_id,
        "title_en": title_en,
        "title_ta": title_ta,
        "columns": [
            {"key": "particulars", "label_en": "Particulars", "label_ta": "விவரம்", "type": "label"},
            {"key": "amount", "label_en": "Amount (₹)", "label_ta": "தொகை (₹)", "type": "amount"},
        ],
        "rows": [
            [text_cell("Closing Capital", "இறுதி முதல்"), input_cell(f"{table_id}_close", closing_cap)],
            [text_cell("Add: Drawings", "கூட்டுக: எடுப்புகள்"), input_cell(f"{table_id}_draw", drawings)],
            [text_cell("Total", "மொத்தம்"), input_cell(f"{table_id}_tot", total_d)],
            [text_cell("Less: Additional Capital", "கழிக்க: கூடுதல் முதல்"), input_cell(f"{table_id}_add", add_cap)],
            [text_cell("Adjusted Closing Capital", "சரிக்கட்டப்பட்ட இறுதி முதல்"), input_cell(f"{table_id}_adj", adj)],
            [text_cell("Less: Opening Capital", "கழிக்க: தொடக்க முதல்"), input_cell(f"{table_id}_open", opening_cap)],
            [
                text_cell("Profit / (Loss)", "இலாபம் / (நட்டம்)"),
                input_cell(f"{table_id}_pl", pl),
            ],
        ],
    }


def scale_val(val: int, factor: float) -> int:
    return int(round(val * factor / 500.0) * 500)


def build_chapter1_data() -> list[dict]:
    questions = []
    factors = [1.0, 1.2, 0.8, 1.5, 1.1]

    # Q1: Profit or Loss (from PDF p.2)
    q1_sets = []
    for idx, f in enumerate(factors, start=1):
        oc = 500000 if idx == 1 else scale_val(500000, f)
        cc = 850000 if idx == 1 else scale_val(850000, f)
        ac = 120000 if idx == 1 else scale_val(120000, f)
        dr = 70000 if idx == 1 else scale_val(70000, f)
        q1_sets.append(
            build_pl_set(
                1, idx, oc, cc, ac, dr, None,
                "31st March 2019", "2019, மார்ச் 31",
                "April 1, 2018", "ஏப்ரல் 1, 2018",
                "March 31, 2019", "மார்ச் 31, 2019",
            )
        )
    questions.append({
        "question_number": 1,
        "template_type": "statement_pl",
        "title_en": "Q1. Statement of Profit or Loss (Basic)",
        "title_ta": "வினா 1. இலாப நட்ட அறிக்கை (அடிப்படை)",
        "sets": q1_sets,
    })

    # Q2: Profit or Loss resulting in Loss (PDF p.3)
    q2_sets = []
    for idx, f in enumerate(factors, start=1):
        oc = 220000 if idx == 1 else scale_val(220000, f)
        cc = 180000 if idx == 1 else scale_val(180000, f)
        ac = 40000 if idx == 1 else scale_val(40000, f)
        dr = 50000 if idx == 1 else scale_val(50000, f)
        q2_sets.append(
            build_pl_set(
                2, idx, oc, cc, ac, dr, None,
                "31st December 2018", "2018, டிசம்பர் 31",
                "Jan 1, 2018", "ஜனவரி 1, 2018",
                "Dec 31, 2018", "டிசம்பர் 31, 2018",
            )
        )
    questions.append({
        "question_number": 2,
        "template_type": "statement_pl",
        "title_en": "Q2. Statement of Profit or Loss (Loss Case)",
        "title_ta": "வினா 2. இலாப நட்ட அறிக்கை (நட்டம்)",
        "sets": q2_sets,
    })

    # Q3: Missing Opening Capital (PDF p.3-4)
    q3_sets = []
    for idx, f in enumerate(factors, start=1):
        oc = 90000 if idx == 1 else scale_val(90000, f)
        cc = 80000 if idx == 1 else scale_val(80000, f)
        ac = 30000 if idx == 1 else scale_val(30000, f)
        dr = 15000 if idx == 1 else scale_val(15000, f)
        q3_sets.append(
            build_pl_set(
                3, idx, oc, cc, ac, dr, "opening",
                "31st March 2018", "2018, மார்ச் 31",
                "01.04.2017", "01.04.2017",
                "31.03.2018", "31.03.2018",
            )
        )
    questions.append({
        "question_number": 3,
        "template_type": "statement_pl",
        "title_en": "Q3. Find Missing Opening Capital",
        "title_ta": "வினா 3. விடுபட்ட தொடக்க முதல் காண்க",
        "sets": q3_sets,
    })

    # Q4: Missing Closing Capital (PDF p.4-5)
    q4_sets = []
    for idx, f in enumerate(factors, start=1):
        oc = 100000 if idx == 1 else scale_val(100000, f)
        cc = 145000 if idx == 1 else scale_val(145000, f)
        ac = 15000 if idx == 1 else scale_val(15000, f)
        dr = 30000 if idx == 1 else scale_val(30000, f)
        q4_sets.append(
            build_pl_set(
                4, idx, oc, cc, ac, dr, "closing",
                "31st December 2018", "2018, டிசம்பர் 31",
                "Jan 1, 2018", "ஜனவரி 1, 2018",
                "Dec 31, 2018", "டிசம்பர் 31, 2018",
                drawings_label_en="Goods withdrawn for personal use",
                drawings_label_ta="சொந்த பயனுக்காக சரக்கு எடுத்தது",
            )
        )
    questions.append({
        "question_number": 4,
        "template_type": "statement_pl",
        "title_en": "Q4. Find Missing Closing Capital",
        "title_ta": "வினா 4. விடுபட்ட இறுதி முதல் காண்க",
        "sets": q4_sets,
    })

    # Q5: Missing Drawings (PDF p.5)
    q5_sets = []
    for idx, f in enumerate(factors, start=1):
        oc = 40000 if idx == 1 else scale_val(40000, f)
        cc = 50000 if idx == 1 else scale_val(50000, f)
        ac = 7000 if idx == 1 else scale_val(7000, f)
        dr = 5000 if idx == 1 else scale_val(5000, f)
        q5_sets.append(
            build_pl_set(
                5, idx, oc, cc, ac, dr, "drawings",
                "31st March 2019", "2019, மார்ச் 31",
                "April 1, 2018", "ஏப்ரல் 1, 2018",
                "March 31, 2019", "மார்ச் 31, 2019",
            )
        )
    questions.append({
        "question_number": 5,
        "template_type": "statement_pl",
        "title_en": "Q5. Find Missing Drawings",
        "title_ta": "வினா 5. விடுபட்ட எடுப்புகள் காண்க",
        "sets": q5_sets,
    })

    # Q6: Statement of Affairs (Thomas) (PDF p.5-6)
    q6_sets = []
    for idx, f in enumerate(factors, start=1):
        cred = 600000 if idx == 1 else scale_val(600000, f)
        bp = 120000 if idx == 1 else scale_val(120000, f)
        furn = 80000 if idx == 1 else scale_val(80000, f)
        lb = 300000 if idx == 1 else scale_val(300000, f)
        debt = 320000 if idx == 1 else scale_val(320000, f)
        cash = 20000 if idx == 1 else scale_val(20000, f)
        br = 60000 if idx == 1 else scale_val(60000, f)
        stock = 220000 if idx == 1 else scale_val(220000, f)
        tot_a = furn + lb + debt + cash + br + stock
        cap = tot_a - (cred + bp)
        soa = build_soa_table(
            "soa",
            "Statement of Affairs of Thomas as on 31st March 2019",
            "தாமஸ் என்பவரின் 2019, மார்ச் 31 ஆம் நாளைய நிலையறிக்கை",
            [("Sundry creditors", "பற்பல கடனீந்தோர்", cred), ("Bills payable", "செலுத்தற்குரிய மாற்றுச்சீட்டு", bp)],
            [
                ("Furniture", "அறைகலன்", furn),
                ("Land and building", "நிலம் மற்றும் கட்டடம்", lb),
                ("Sundry debtors", "பற்பல கடனாளிகள்", debt),
                ("Cash in hand", "கைரொக்கம்", cash),
                ("Bills receivable", "பெறுதற்குரிய மாற்றுச்சீட்டு", br),
                ("Stock", "சரக்கிருப்பு", stock),
            ],
            "soa_cap",
            cap,
        )
        q6_sets.append({
            "set_number": idx,
            "prompt_en": "Following are the balances extracted from the books of Thomas as on 31st March 2019. Prepare a Statement of Affairs and find out his capital.",
            "prompt_ta": "2019, மார்ச் 31 அன்று தாமஸ் என்பவரின் ஏடுகளிலிருந்து பெறப்பட்ட இருப்புகளிலிருந்து நிலையறிக்கை தயாரித்து அந்நாளைய முதல் கண்டறியவும்.",
            "given_data": {
                "tables": [{
                    "title_en": "Balances as on 31.03.2019",
                    "title_ta": "31.03.2019 அன்று இருப்புகள்",
                    "headers_en": ["Particulars", "Amount (₹)"],
                    "headers_ta": ["விவரம்", "தொகை (₹)"],
                    "rows": [
                        {"en": ["Sundry creditors", fmt_inr(cred)], "ta": ["பற்பல கடனீந்தோர்", fmt_inr(cred)]},
                        {"en": ["Furniture", fmt_inr(furn)], "ta": ["அறைகலன்", fmt_inr(furn)]},
                        {"en": ["Land and building", fmt_inr(lb)], "ta": ["நிலம் மற்றும் கட்டடம்", fmt_inr(lb)]},
                        {"en": ["Sundry debtors", fmt_inr(debt)], "ta": ["பற்பல கடனாளிகள்", fmt_inr(debt)]},
                        {"en": ["Bills payable", fmt_inr(bp)], "ta": ["செலுத்தற்குரிய மாற்றுச்சீட்டு", fmt_inr(bp)]},
                        {"en": ["Cash in hand", fmt_inr(cash)], "ta": ["கைரொக்கம்", fmt_inr(cash)]},
                        {"en": ["Bills receivable", fmt_inr(br)], "ta": ["பெறுதற்குரிய மாற்றுச்சீட்டு", fmt_inr(br)]},
                        {"en": ["Stock", fmt_inr(stock)], "ta": ["சரக்கிருப்பு", fmt_inr(stock)]},
                    ],
                }],
                "notes_en": [],
                "notes_ta": [],
            },
            "answer_tables": [soa],
            "explanation_en": f"Total Assets = ₹{fmt_inr(tot_a)}. Total Liabilities (Creditors + Bills Payable) = ₹{fmt_inr(cred + bp)}. Capital = Assets - Liabilities = ₹{fmt_inr(cap)}.",
            "explanation_ta": f"மொத்த சொத்துகள் = ₹{fmt_inr(tot_a)}. மொத்த பொறுப்புகள் = ₹{fmt_inr(cred + bp)}. முதல் = சொத்துகள் - பொறுப்புகள் = ₹{fmt_inr(cap)}.",
            "explanation_tanglish": f"Assets side ellam add panna ₹{fmt_inr(tot_a)} varum. Liabilities side (Creditors + Bills Payable) ₹{fmt_inr(cred + bp)} minus panna, balancing figure Capital = ₹{fmt_inr(cap)}!",
        })
    questions.append({
        "question_number": 6,
        "template_type": "statement_of_affairs",
        "title_en": "Q6. Statement of Affairs (Capital Calculation)",
        "title_ta": "வினா 6. நிலையறிக்கை (முதல் கணக்கிடுதல்)",
        "sets": q6_sets,
    })

    # Q7: Suba - Statement of Affairs + P&L (PDF p.6-7)
    q7_sets = []
    for idx, f in enumerate(factors, start=1):
        oc = 120000 if idx == 1 else scale_val(120000, f)
        dr = 30000 if idx == 1 else scale_val(30000, f)
        ac = 40000 if idx == 1 else scale_val(40000, f)
        od = 50000 if idx == 1 else scale_val(50000, f)
        debt = 180000 if idx == 1 else scale_val(180000, f)
        br = 70000 if idx == 1 else scale_val(70000, f)
        comp = 30000 if idx == 1 else scale_val(30000, f)
        mach = 300000 if idx == 1 else scale_val(300000, f)
        stock = 160000 if idx == 1 else scale_val(160000, f)
        cred = 90000 if idx == 1 else scale_val(90000, f)
        bp = 240000 if idx == 1 else scale_val(240000, f)
        cash = 60000 if idx == 1 else scale_val(60000, f)
        tot_a = debt + br + comp + mach + stock + cash
        cc = tot_a - (cred + od + bp)
        pl = cc + dr - ac - oc
        soa = build_soa_table(
            "closing_soa",
            "Statement of Affairs of Suba as on 31st March 2019",
            "சுபா என்பவரின் 2019, மார்ச் 31 ஆம் நாளைய நிலையறிக்கை",
            [
                ("Sundry creditors", "கடனீந்தோர்", cred),
                ("Bank overdraft", "வங்கி மேல்வரைப்பற்று", od),
                ("Bills payable", "செலுத்தற்குரிய மாற்றுச்சீட்டு", bp),
            ],
            [
                ("Debtors", "கடனாளிகள்", debt),
                ("Bills receivable", "பெறுதற்குரிய மாற்றுச்சீட்டு", br),
                ("Computer", "கணினி", comp),
                ("Machinery", "இயந்திரம்", mach),
                ("Stock", "சரக்கிருப்பு", stock),
                ("Cash in hand", "கைரொக்கம்", cash),
            ],
            "closing_cap",
            cc,
        )
        pl_tbl = make_pl_table(
            "pl",
            "Statement of Profit or Loss for the year ended 31st March 2019",
            "2019, மார்ச் 31 ஆம் நாளோடு முடிவடையும் ஆண்டிற்கான இலாப நட்ட அறிக்கை",
            cc, dr, ac, oc,
        )
        q7_sets.append({
            "set_number": idx,
            "prompt_en": f"On 1st April 2018, Suba started business with a capital of ₹{fmt_inr(oc)}. She did not maintain proper books of accounts. Find out her profit or loss for the year ended 31st March 2019.",
            "prompt_ta": f"2018, ஏப்ரல் 1 அன்று சுபா ₹{fmt_inr(oc)} முதலுடன் தொழிலைத் தொடங்கினார். முறையான கணக்கேடுகளைப் பராமரிக்கவில்லை. 2019, மார்ச் 31 அன்று இலாபம் அல்லது நட்டம் கண்டறியவும்.",
            "given_data": {
                "tables": [{
                    "title_en": "Balances as on 31.03.2019",
                    "title_ta": "31.03.2019 அன்று விவரங்கள்",
                    "headers_en": ["Particulars", "Amount (₹)"],
                    "headers_ta": ["விவரம்", "தொகை (₹)"],
                    "rows": [
                        {"en": ["Bank overdraft", fmt_inr(od)], "ta": ["வங்கி மேல்வரைப்பற்று", fmt_inr(od)]},
                        {"en": ["Debtors", fmt_inr(debt)], "ta": ["கடனாளிகள்", fmt_inr(debt)]},
                        {"en": ["Bills receivable", fmt_inr(br)], "ta": ["பெறுதற்குரிய மாற்றுச்சீட்டு", fmt_inr(br)]},
                        {"en": ["Computer", fmt_inr(comp)], "ta": ["கணினி", fmt_inr(comp)]},
                        {"en": ["Machinery", fmt_inr(mach)], "ta": ["இயந்திரம்", fmt_inr(mach)]},
                        {"en": ["Stock", fmt_inr(stock)], "ta": ["சரக்கிருப்பு", fmt_inr(stock)]},
                        {"en": ["Creditors", fmt_inr(cred)], "ta": ["கடனீந்தோர்", fmt_inr(cred)]},
                        {"en": ["Bills payable", fmt_inr(bp)], "ta": ["செலுத்தற்குரிய மாற்றுச்சீட்டு", fmt_inr(bp)]},
                        {"en": ["Cash in hand", fmt_inr(cash)], "ta": ["கைரொக்கம்", fmt_inr(cash)]},
                    ],
                }],
                "notes_en": [f"Drawings: ₹{fmt_inr(dr)}", f"Additional capital: ₹{fmt_inr(ac)}"],
                "notes_ta": [f"எடுப்புகள்: ₹{fmt_inr(dr)}", f"கூடுதல் முதல்: ₹{fmt_inr(ac)}"],
            },
            "answer_tables": [soa, pl_tbl],
            "explanation_en": f"1. Closing Statement of Affairs gives Closing Capital = ₹{fmt_inr(tot_a)} - ₹{fmt_inr(cred + od + bp)} = ₹{fmt_inr(cc)}.\n2. Profit = Closing Capital (₹{fmt_inr(cc)}) + Drawings (₹{fmt_inr(dr)}) - Additional Capital (₹{fmt_inr(ac)}) - Opening Capital (₹{fmt_inr(oc)}) = ₹{fmt_inr(pl)}.",
            "explanation_ta": f"1. இறுதி நிலையறிக்கை மூலம் இறுதி முதல் = ₹{fmt_inr(cc)}.\n2. இலாபம் = ₹{fmt_inr(cc)} + ₹{fmt_inr(dr)} - ₹{fmt_inr(ac)} - ₹{fmt_inr(oc)} = ₹{fmt_inr(pl)}.",
            "explanation_tanglish": f"First Closing Statement of Affairs pottu Closing Capital ₹{fmt_inr(cc)} kandupidinga. Apram P&L statement-la Drawings ₹{fmt_inr(dr)} add panni, Additional Capital ₹{fmt_inr(ac)} & Opening Capital ₹{fmt_inr(oc)} minus panna Profit = ₹{fmt_inr(pl)}!",
        })
    questions.append({
        "question_number": 7,
        "template_type": "soa_and_pl",
        "title_en": "Q7. Closing Capital & Profit/Loss (Suba)",
        "title_ta": "வினா 7. இறுதி முதல் மற்றும் இலாப நட்டம் (சுபா)",
        "sets": q7_sets,
    })

    # Q8: Raju - Opening SOA + Closing SOA + P&L (PDF p.7-9)
    q8_sets = []
    for idx, f in enumerate(factors, start=1):
        c1, c2 = (80000, 90000) if idx == 1 else (scale_val(80000, f), scale_val(90000, f))
        s1, s2 = (180000, 140000) if idx == 1 else (scale_val(180000, f), scale_val(140000, f))
        d1, d2 = (90000, 200000) if idx == 1 else (scale_val(90000, f), scale_val(200000, f))
        cr1, cr2 = (130000, 195000) if idx == 1 else (scale_val(130000, f), scale_val(195000, f))
        bl1, bl2 = (60000, 60000) if idx == 1 else (scale_val(60000, f), scale_val(60000, f))
        bp1, bp2 = (80000, 45000) if idx == 1 else (scale_val(80000, f), scale_val(45000, f))
        pm1, pm2 = (170000, 170000) if idx == 1 else (scale_val(170000, f), scale_val(170000, f))
        ac = 50000 if idx == 1 else scale_val(50000, f)
        m_draw = 2500 if idx == 1 else scale_val(2500, f)
        dr = m_draw * 12
        oc = (c1 + s1 + d1 + pm1) - (cr1 + bl1 + bp1)
        cc = (c2 + s2 + d2 + pm2) - (cr2 + bl2 + bp2)
        pl = cc + dr - ac - oc
        t1 = build_soa_table(
            "open_soa", "Opening Statement of Affairs (01.01.2018)", "தொடக்க நிலையறிக்கை (01.01.2018)",
            [("Sundry creditors", "பற்பல கடனீந்தோர்", cr1), ("Bank loan", "வங்கி கடன்", bl1), ("Bills payable", "செலுத்தற்குரிய மாற்றுச்சீட்டு", bp1)],
            [("Cash in hand", "கைரொக்கம்", c1), ("Stock", "சரக்கிருப்பு", s1), ("Debtors", "கடனாளிகள்", d1), ("Plant & machinery", "பொறி மற்றும் இயந்திரம்", pm1)],
            "open_cap", oc,
        )
        t2 = build_soa_table(
            "close_soa", "Closing Statement of Affairs (31.12.2018)", "இறுதி நிலையறிக்கை (31.12.2018)",
            [("Sundry creditors", "பற்பல கடனீந்தோர்", cr2), ("Bank loan", "வங்கி கடன்", bl2), ("Bills payable", "செலுத்தற்குரிய மாற்றுச்சீட்டு", bp2)],
            [("Cash in hand", "கைரொக்கம்", c2), ("Stock", "சரக்கிருப்பு", s2), ("Debtors", "கடனாளிகள்", d2), ("Plant & machinery", "பொறி மற்றும் இயந்திரம்", pm2)],
            "close_cap", cc,
        )
        t3 = make_pl_table("pl", "Statement of Profit or Loss", "இலாப நட்ட அறிக்கை", cc, dr, ac, oc)
        q8_sets.append({
            "set_number": idx,
            "prompt_en": "Raju does not keep proper books of accounts. Prepare Statement of Profit or Loss from the following details.",
            "prompt_ta": "திரு. ராஜூ முறையான கணக்கேடுகளைப் பின்பற்றுவதில்லை. கீழ்க்கண்ட தகவல்களிலிருந்து இலாப நட்ட அறிக்கை தயாரிக்கவும்.",
            "given_data": {
                "tables": [{
                    "title_en": "Balances", "title_ta": "இருப்புகள்",
                    "headers_en": ["Particulars", "01.01.2018 (₹)", "31.12.2018 (₹)"],
                    "headers_ta": ["விவரம்", "01.01.2018 (₹)", "31.12.2018 (₹)"],
                    "rows": [
                        {"en": ["Cash in hand", fmt_inr(c1), fmt_inr(c2)], "ta": ["கைரொக்கம்", fmt_inr(c1), fmt_inr(c2)]},
                        {"en": ["Stock", fmt_inr(s1), fmt_inr(s2)], "ta": ["சரக்கிருப்பு", fmt_inr(s1), fmt_inr(s2)]},
                        {"en": ["Debtors", fmt_inr(d1), fmt_inr(d2)], "ta": ["கடனாளிகள்", fmt_inr(d1), fmt_inr(d2)]},
                        {"en": ["Sundry creditors", fmt_inr(cr1), fmt_inr(cr2)], "ta": ["பற்பல கடனீந்தோர்", fmt_inr(cr1), fmt_inr(cr2)]},
                        {"en": ["Bank loan", fmt_inr(bl1), fmt_inr(bl2)], "ta": ["வங்கி கடன்", fmt_inr(bl1), fmt_inr(bl2)]},
                        {"en": ["Bills payable", fmt_inr(bp1), fmt_inr(bp2)], "ta": ["செலுத்தற்குரிய மாற்றுச்சீட்டு", fmt_inr(bp1), fmt_inr(bp2)]},
                        {"en": ["Plant & machinery", fmt_inr(pm1), fmt_inr(pm2)], "ta": ["பொறி மற்றும் இயந்திரம்", fmt_inr(pm1), fmt_inr(pm2)]},
                    ],
                }],
                "notes_en": [f"Additional capital: ₹{fmt_inr(ac)}", f"Monthly drawings: ₹{fmt_inr(m_draw)} per month (× 12 = ₹{fmt_inr(dr)})"],
                "notes_ta": [f"கூடுதல் முதல்: ₹{fmt_inr(ac)}", f"மாதாந்திர எடுப்புகள்: ₹{fmt_inr(m_draw)} (× 12 = ₹{fmt_inr(dr)})"],
            },
            "answer_tables": [t1, t2, t3],
            "explanation_en": f"1. Opening Capital = ₹{fmt_inr(oc)}.\n2. Closing Capital = ₹{fmt_inr(cc)}.\n3. Annual Drawings = ₹{fmt_inr(m_draw)} × 12 = ₹{fmt_inr(dr)}.\n4. Profit = ₹{fmt_inr(cc)} + ₹{fmt_inr(dr)} - ₹{fmt_inr(ac)} - ₹{fmt_inr(oc)} = ₹{fmt_inr(pl)}.",
            "explanation_ta": f"1. தொடக்க முதல் = ₹{fmt_inr(oc)}.\n2. இறுதி முதல் = ₹{fmt_inr(cc)}.\n3. ஆண்டு எடுப்புகள் = ₹{fmt_inr(dr)}.\n4. இலாபம் = ₹{fmt_inr(pl)}.",
            "explanation_tanglish": f"Opening SOA-la Opening Capital = ₹{fmt_inr(oc)}. Closing SOA-la Closing Capital = ₹{fmt_inr(cc)}. Drawings month-ku ₹{fmt_inr(m_draw)} na 12 months-ku ₹{fmt_inr(dr)}. P&L statement-la Profit = ₹{fmt_inr(pl)}!",
        })
    questions.append({
        "question_number": 8,
        "template_type": "two_soa_and_pl",
        "title_en": "Q8. Opening & Closing Capital + Profit/Loss (Raju)",
        "title_ta": "வினா 8. தொடக்க, இறுதி முதல் மற்றும் இலாப நட்டம் (ராஜூ)",
        "sets": q8_sets,
    })

    # Q9: Anand - Two SOAs with adjustments (5% RDD, 10% Dep) (PDF p.9-11)
    q9_sets = []
    for idx, f in enumerate(factors, start=1):
        b_dr = 5000 if idx == 1 else scale_val(5000, f)
        b_od = 60000 if idx == 1 else scale_val(60000, f)
        c1, c2 = (3000, 4500) if idx == 1 else (scale_val(3000, f), scale_val(4500, f))
        s1, s2 = (35000, 45000) if idx == 1 else (scale_val(35000, f), scale_val(45000, f))
        d1, d2 = (100000, 90000) if idx == 1 else (scale_val(100000, f), scale_val(90000, f))
        pm1, pm2 = (80000, 80000) if idx == 1 else (scale_val(80000, f), scale_val(80000, f))
        lb1, lb2 = (140000, 140000) if idx == 1 else (scale_val(140000, f), scale_val(140000, f))
        cr1, cr2 = (170000, 130000) if idx == 1 else (scale_val(170000, f), scale_val(130000, f))
        dr = 60000 if idx == 1 else scale_val(60000, f)
        ac = 17000 if idx == 1 else scale_val(17000, f)
        rdd = int(round(d2 * 0.05))
        net_d2 = d2 - rdd
        dep = int(round(pm2 * 0.10))
        net_pm2 = pm2 - dep
        oc = (b_dr + c1 + s1 + d1 + pm1 + lb1) - cr1
        cc = (c2 + s2 + net_d2 + net_pm2 + lb2) - (b_od + cr2)
        pl = cc + dr - ac - oc
        t1 = build_soa_table(
            "open_soa", "Opening Statement of Affairs (31.03.2018)", "தொடக்க நிலையறிக்கை (31.03.2018)",
            [("Sundry creditors", "பற்பல கடனீந்தோர்", cr1)],
            [("Cash at bank", "வங்கி ரொக்கம்", b_dr), ("Cash in hand", "கைரொக்கம்", c1), ("Stock", "சரக்கிருப்பு", s1), ("Debtors", "கடனாளிகள்", d1), ("Plant & machinery", "பொறி & இயந்திரம்", pm1), ("Land & buildings", "நிலம் & கட்டடங்கள்", lb1)],
            "open_cap", oc,
        )
        t2 = build_soa_table(
            "close_soa", "Closing Statement of Affairs (31.03.2019)", "இறுதி நிலையறிக்கை (31.03.2019)",
            [("Bank overdraft", "வங்கி மேல்வரைப்பற்று", b_od), ("Sundry creditors", "பற்பல கடனீந்தோர்", cr2)],
            [("Cash in hand", "கைரொக்கம்", c2), ("Stock", "சரக்கிருப்பு", s2), ("Debtors (after 5% RDD)", "கடனாளிகள் (5% ஒதுக்கு நீக்கி)", net_d2), ("Plant & machinery (after 10% dep)", "பொறி & இயந்திரம் (10% தேய்மானம் நீக்கி)", net_pm2), ("Land & buildings", "நிலம் & கட்டடங்கள்", lb2)],
            "close_cap", cc,
        )
        t3 = make_pl_table("pl", "Statement of Profit or Loss (31.03.2019)", "இலாப நட்ட அறிக்கை (31.03.2019)", cc, dr, ac, oc)
        q9_sets.append({
            "set_number": idx,
            "prompt_en": "Anand does not keep his books under double entry system. Find the profit or loss for the year ended 31.03.2019 after adjustments.",
            "prompt_ta": "ஆனந்த் தன் கணக்கேடுகளை இரட்டைப்பதிவு முறையில் பராமரிக்கவில்லை. சரிக்கட்டுதல்களுக்குப் பின் 31.03.2019 ஆம் ஆண்டின் இலாபம் அல்லது நட்டம் கண்டறியவும்.",
            "given_data": {
                "tables": [{
                    "title_en": "Balances", "title_ta": "இருப்புகள்",
                    "headers_en": ["Particulars", "31.03.2018 (₹)", "31.03.2019 (₹)"],
                    "headers_ta": ["விவரம்", "31.03.2018 (₹)", "31.03.2019 (₹)"],
                    "rows": [
                        {"en": ["Cash at bank", f"{fmt_inr(b_dr)} (Dr)", f"{fmt_inr(b_od)} (Cr)"], "ta": ["வங்கி ரொக்கம்", f"{fmt_inr(b_dr)} (ப)", f"{fmt_inr(b_od)} (வ)"]},
                        {"en": ["Cash in hand", fmt_inr(c1), fmt_inr(c2)], "ta": ["கைரொக்கம்", fmt_inr(c1), fmt_inr(c2)]},
                        {"en": ["Stock", fmt_inr(s1), fmt_inr(s2)], "ta": ["சரக்கிருப்பு", fmt_inr(s1), fmt_inr(s2)]},
                        {"en": ["Sundry debtors", fmt_inr(d1), fmt_inr(d2)], "ta": ["பற்பல கடனாளிகள்", fmt_inr(d1), fmt_inr(d2)]},
                        {"en": ["Plant & machinery", fmt_inr(pm1), fmt_inr(pm2)], "ta": ["பொறி & இயந்திரம்", fmt_inr(pm1), fmt_inr(pm2)]},
                        {"en": ["Land & buildings", fmt_inr(lb1), fmt_inr(lb2)], "ta": ["நிலம் & கட்டடங்கள்", fmt_inr(lb1), fmt_inr(lb2)]},
                        {"en": ["Sundry creditors", fmt_inr(cr1), fmt_inr(cr2)], "ta": ["பற்பல கடனீந்தோர்", fmt_inr(cr1), fmt_inr(cr2)]},
                    ],
                }],
                "notes_en": [f"Drawings: ₹{fmt_inr(dr)}", f"Additional capital: ₹{fmt_inr(ac)}", "Create 5% provision for doubtful debts on debtors and 10% depreciation on plant & machinery."],
                "notes_ta": [f"எடுப்புகள்: ₹{fmt_inr(dr)}", f"கூடுதல் முதல்: ₹{fmt_inr(ac)}", "கடனாளிகள் மீது 5% ஒதுக்கு மற்றும் பொறி இயந்திரம் மீது 10% தேய்மானம் நீக்கவும்."],
            },
            "answer_tables": [t1, t2, t3],
            "explanation_en": f"1. Opening Capital = ₹{fmt_inr(oc)}.\n2. In Closing SOA: Net Debtors = ₹{fmt_inr(d2)} - 5% (₹{fmt_inr(rdd)}) = ₹{fmt_inr(net_d2)}; Net Plant = ₹{fmt_inr(pm2)} - 10% (₹{fmt_inr(dep)}) = ₹{fmt_inr(net_pm2)}; Bank (Cr) is Bank Overdraft on Liabilities side. Closing Capital = ₹{fmt_inr(cc)}.\n3. Profit = ₹{fmt_inr(pl)}.",
            "explanation_ta": f"1. தொடக்க முதல் = ₹{fmt_inr(oc)}.\n2. இறுதி நிலையறிக்கையில்: நிகர கடனாளிகள் = ₹{fmt_inr(net_d2)}, நிகர பொறி & இயந்திரம் = ₹{fmt_inr(net_pm2)}. இறுதி முதல் = ₹{fmt_inr(cc)}.\n3. இலாபம் = ₹{fmt_inr(pl)}.",
            "explanation_tanglish": f"31.03.2019-la Bank (Cr) na Bank Overdraft, adha Liabilities-la podanum! Debtors-la 5% (₹{fmt_inr(rdd)}) minus panna ₹{fmt_inr(net_d2)}, Machinery-la 10% (₹{fmt_inr(dep)}) minus panna ₹{fmt_inr(net_pm2)}. Closing Capital = ₹{fmt_inr(cc)}, Profit = ₹{fmt_inr(pl)}!",
        })
    questions.append({
        "question_number": 9,
        "template_type": "two_soa_and_pl_adj",
        "title_en": "Q9. Statement of Affairs with Adjustments (Anand)",
        "title_ta": "வினா 9. சரிக்கட்டுதல்களுடன் நிலையறிக்கை (ஆனந்த்)",
        "sets": q9_sets,
    })

    # Q10: Credit Sales from Total Debtors A/c (PDF p.11)
    q10_sets = []
    for idx, f in enumerate(factors, start=1):
        od = 100000 if idx == 1 else scale_val(100000, f)
        cash = 230000 if idx == 1 else scale_val(230000, f)
        disc = 5000 if idx == 1 else scale_val(5000, f)
        ret = 25000 if idx == 1 else scale_val(25000, f)
        cd = 120000 if idx == 1 else scale_val(120000, f)
        tot = cash + disc + ret + cd
        csales = tot - od
        tbl = build_ledger_table(
            "debtors", "Total Debtors Account", "மொத்த கடனாளிகள் கணக்கு",
            [("d_open", "To Balance b/d (Opening)", "இருப்பு கீ/கொ (தொடக்க இருப்பு)", od), ("d_csales", "To Sales A/c (Credit sales - Bal. fig.)", "விற்பனை க/கு (கடன் - இருப்பு கட்டும் தொகை)", csales)],
            [("d_cash", "By Cash A/c (Received)", "ரொக்க க/கு (பெற்றது)", cash), ("d_disc", "By Discount allowed A/c", "அளித்த தள்ளுபடி க/கு", disc), ("d_ret", "By Sales returns A/c", "உள் திருப்பம் க/கு", ret), ("d_close", "By Balance c/d (Closing)", "இருப்பு கீ/இ (இறுதி இருப்பு)", cd)],
            tot,
        )
        q10_sets.append({
            "set_number": idx,
            "prompt_en": "From the following particulars, find out credit sales.",
            "prompt_ta": "பின்வரும் தகவல்களிலிருந்து கடன் விற்பனையைக் காணவும்.",
            "given_data": {
                "tables": [{
                    "title_en": "Particulars", "title_ta": "விவரம்",
                    "headers_en": ["Particulars", "Amount (₹)"], "headers_ta": ["விவரம்", "தொகை (₹)"],
                    "rows": [
                        {"en": ["Debtors on 1st April 2018", fmt_inr(od)], "ta": ["2018, ஏப்ரல் 1 அன்று பற்பல கடனாளிகள்", fmt_inr(od)]},
                        {"en": ["Cash received from debtors", fmt_inr(cash)], "ta": ["கடனாளிகளிடமிருந்து பெறப்பட்ட ரொக்கம்", fmt_inr(cash)]},
                        {"en": ["Discount allowed", fmt_inr(disc)], "ta": ["அளித்த தள்ளுபடி", fmt_inr(disc)]},
                        {"en": ["Returns inwards", fmt_inr(ret)], "ta": ["உள் திருப்பம்", fmt_inr(ret)]},
                        {"en": ["Debtors on 31st March 2019", fmt_inr(cd)], "ta": ["2019, மார்ச் 31 அன்று கடனாளிகள்", fmt_inr(cd)]},
                    ],
                }],
                "notes_en": [], "notes_ta": [],
            },
            "answer_tables": [tbl],
            "explanation_en": f"Credit side total = ₹{fmt_inr(cash)} + ₹{fmt_inr(disc)} + ₹{fmt_inr(ret)} + ₹{fmt_inr(cd)} = ₹{fmt_inr(tot)}. Credit Sales = ₹{fmt_inr(tot)} - Opening Debtors (₹{fmt_inr(od)}) = ₹{fmt_inr(csales)}.",
            "explanation_ta": f"வரவுப் பக்க மொத்தம் = ₹{fmt_inr(tot)}. கடன் விற்பனை = ₹{fmt_inr(tot)} - தொடக்க கடனாளிகள் (₹{fmt_inr(od)}) = ₹{fmt_inr(csales)}.",
            "explanation_tanglish": f"Total Debtors A/c-la Credit side ellam add panna ₹{fmt_inr(tot)} varum. Adhula irundhu Opening Debtors ₹{fmt_inr(od)} minus panna, Credit Sales = ₹{fmt_inr(csales)}!",
        })
    questions.append({
        "question_number": 10,
        "template_type": "debtors_account",
        "title_en": "Q10. Find Credit Sales (Total Debtors A/c)",
        "title_ta": "வினா 10. கடன் விற்பனை காண்க (மொத்த கடனாளிகள் க/கு)",
        "sets": q10_sets,
    })

    # Q11: Total Sales (Cash + Credit) (PDF p.12)
    q11_sets = []
    for idx, f in enumerate(factors, start=1):
        od = 130000 if idx == 1 else scale_val(130000, f)
        cash = 420000 if idx == 1 else scale_val(420000, f)
        ret = 35000 if idx == 1 else scale_val(35000, f)
        bad = 15000 if idx == 1 else scale_val(15000, f)
        cd = 200000 if idx == 1 else scale_val(200000, f)
        cash_sales = 460000 if idx == 1 else scale_val(460000, f)
        tot = cash + ret + bad + cd
        csales = tot - od
        tsales = cash_sales + csales
        tbl = build_ledger_table(
            "debtors", "Total Debtors Account", "மொத்த கடனாளிகள் கணக்கு",
            [("d_open", "To Balance b/d (Opening)", "இருப்பு கீ/கொ (தொடக்க இருப்பு)", od), ("d_csales", "To Sales A/c (Credit sales - Bal. fig.)", "விற்பனை க/கு (கடன் - இருப்பு கட்டும் தொகை)", csales)],
            [("d_cash", "By Cash A/c (Received)", "ரொக்க க/கு (பெற்றது)", cash), ("d_ret", "By Sales returns A/c", "விற்பனைத் திருப்பம் க/கு", ret), ("d_bad", "By Bad debts A/c", "வாராக்கடன் க/கு", bad), ("d_close", "By Balance c/d (Closing)", "இருப்பு கீ/இ (இறுதி இருப்பு)", cd)],
            tot,
        )
        summary_tbl = {
            "id": "total_sales",
            "title_en": "Total Sales Calculation",
            "title_ta": "மொத்த விற்பனை கணக்கீடு",
            "columns": [
                {"key": "p", "label_en": "Particulars", "label_ta": "விவரம்", "type": "label"},
                {"key": "a", "label_en": "Amount (₹)", "label_ta": "தொகை (₹)", "type": "amount"},
            ],
            "rows": [
                [text_cell("Cash sales", "ரொக்க விற்பனை"), input_cell("cash_sales", cash_sales)],
                [text_cell("Add: Credit sales", "கூட்டுக: கடன் விற்பனை"), input_cell("credit_sales", csales)],
                [text_cell("Total sales", "மொத்த விற்பனை"), input_cell("total_sales", tsales)],
            ],
        }
        q11_sets.append({
            "set_number": idx,
            "prompt_en": "From the following details, find out total sales made during the year.",
            "prompt_ta": "பின்வரும் விவரங்களிலிருந்து அவ்வாண்டில் மேற்கொண்ட மொத்த விற்பனையைக் கண்டறியவும்.",
            "given_data": {
                "tables": [{
                    "title_en": "Particulars", "title_ta": "விவரம்",
                    "headers_en": ["Particulars", "Amount (₹)"], "headers_ta": ["விவரம்", "தொகை (₹)"],
                    "rows": [
                        {"en": ["Debtors on 1st Jan 2018", fmt_inr(od)], "ta": ["2018, ஜனவரி 1 அன்று பற்பல கடனாளிகள்", fmt_inr(od)]},
                        {"en": ["Cash received from debtors", fmt_inr(cash)], "ta": ["கடனாளிகளிடமிருந்து ரொக்கம் பெற்றது", fmt_inr(cash)]},
                        {"en": ["Sales returns", fmt_inr(ret)], "ta": ["விற்பனைத் திருப்பம்", fmt_inr(ret)]},
                        {"en": ["Bad debts", fmt_inr(bad)], "ta": ["வாராக்கடன்", fmt_inr(bad)]},
                        {"en": ["Debtors on 31st Dec 2018", fmt_inr(cd)], "ta": ["2018, டிசம்பர் 31 அன்று பற்பல கடனாளிகள்", fmt_inr(cd)]},
                        {"en": ["Cash sales", fmt_inr(cash_sales)], "ta": ["ரொக்க விற்பனை", fmt_inr(cash_sales)]},
                    ],
                }],
                "notes_en": [], "notes_ta": [],
            },
            "answer_tables": [tbl, summary_tbl],
            "explanation_en": f"1. Credit Sales = ₹{fmt_inr(tot)} - ₹{fmt_inr(od)} = ₹{fmt_inr(csales)}.\n2. Total Sales = Cash Sales (₹{fmt_inr(cash_sales)}) + Credit Sales (₹{fmt_inr(csales)}) = ₹{fmt_inr(tsales)}.",
            "explanation_ta": f"1. கடன் விற்பனை = ₹{fmt_inr(csales)}.\n2. மொத்த விற்பனை = ரொக்க விற்பனை (₹{fmt_inr(cash_sales)}) + கடன் விற்பனை (₹{fmt_inr(csales)}) = ₹{fmt_inr(tsales)}.",
            "explanation_tanglish": f"Debtors A/c-la Credit Sales = ₹{fmt_inr(csales)} varum. Adhoda Cash Sales ₹{fmt_inr(cash_sales)} add panna Total Sales = ₹{fmt_inr(tsales)}!",
        })
    questions.append({
        "question_number": 11,
        "template_type": "total_sales",
        "title_en": "Q11. Find Total Sales",
        "title_ta": "வினா 11. மொத்த விற்பனை காண்க",
        "sets": q11_sets,
    })

    # Q12: Bills Receivable A/c (PDF p.12-13)
    q12_sets = []
    for idx, f in enumerate(factors, start=1):
        obr = 140000 if idx == 1 else scale_val(140000, f)
        cbr = 200000 if idx == 1 else scale_val(200000, f)
        cash_br = 390000 if idx == 1 else scale_val(390000, f)
        dish = 30000 if idx == 1 else scale_val(30000, f)
        tot = cash_br + dish + cbr
        br_rec = tot - obr
        tbl = build_ledger_table(
            "br", "Bills Receivable Account", "பெறுதற்குரிய மாற்றுச்சீட்டுக் கணக்கு",
            [("br_open", "To Balance b/d (Opening)", "இருப்பு கீ/கொ", obr), ("br_rec", "To Sundry debtors A/c (Bills received)", "பற்பல கடனாளிகள் க/கு (பெற்றது)", br_rec)],
            [("br_cash", "By Cash A/c (Bills realised)", "ரொக்க க/கு (பெற்றது)", cash_br), ("br_dish", "By Sundry debtors A/c (Dishonoured)", "பற்பல கடனாளிகள் க/கு (மறுக்கப்பட்டது)", dish), ("br_close", "By Balance c/d (Closing)", "இருப்பு கீ/இ", cbr)],
            tot,
        )
        q12_sets.append({
            "set_number": idx,
            "prompt_en": "Prepare Bills Receivable Account and find out the bills received from debtors.",
            "prompt_ta": "பெறுதற்குரிய மாற்றுச்சீட்டுக் கணக்கினைத் தயாரித்து கடனாளிகளிடமிருந்து பெற்ற மாற்றுச்சீட்டு தொகையினைக் கணக்கிடவும்.",
            "given_data": {
                "tables": [{
                    "title_en": "Particulars", "title_ta": "விவரம்",
                    "headers_en": ["Particulars", "Amount (₹)"], "headers_ta": ["விவரம்", "தொகை (₹)"],
                    "rows": [
                        {"en": ["Bills receivable at the beginning", fmt_inr(obr)], "ta": ["ஆண்டு தொடக்கத்தில் பெறுதற்குரிய மாற்றுச்சீட்டு", fmt_inr(obr)]},
                        {"en": ["Bills receivable at the end", fmt_inr(cbr)], "ta": ["ஆண்டு முடிவில் பெறுதற்குரிய மாற்றுச்சீட்டு", fmt_inr(cbr)]},
                        {"en": ["Cash received for bills receivable", fmt_inr(cash_br)], "ta": ["பெறுதற்குரிய மாற்றுச்சீட்டுக்காக ரொக்கம் பெற்றது", fmt_inr(cash_br)]},
                        {"en": ["Bills receivable dishonoured", fmt_inr(dish)], "ta": ["பெறுதற்குரிய மாற்றுச்சீட்டு மறுக்கப்பட்டது", fmt_inr(dish)]},
                    ],
                }],
                "notes_en": [], "notes_ta": [],
            },
            "answer_tables": [tbl],
            "explanation_en": f"Credit side total = ₹{fmt_inr(tot)}. Bills received from debtors = ₹{fmt_inr(tot)} - Opening B/R (₹{fmt_inr(obr)}) = ₹{fmt_inr(br_rec)}.",
            "explanation_ta": f"வரவுப் பக்க மொத்தம் = ₹{fmt_inr(tot)}. பெற்ற மாற்றுச்சீட்டு = ₹{fmt_inr(tot)} - தொடக்க இருப்பு (₹{fmt_inr(obr)}) = ₹{fmt_inr(br_rec)}.",
            "explanation_tanglish": f"B/R Account Credit side total ₹{fmt_inr(tot)} la irundhu Opening B/R ₹{fmt_inr(obr)} minus panna, Bills received = ₹{fmt_inr(br_rec)}!",
        })
    questions.append({
        "question_number": 12,
        "template_type": "br_account",
        "title_en": "Q12. Bills Receivable Account",
        "title_ta": "வினா 12. பெறுதற்குரிய மாற்றுச்சீட்டுக் கணக்கு",
        "sets": q12_sets,
    })

    # Q13: B/R Account + Debtors Account -> Total Sales (PDF p.13-14)
    q13_sets = []
    for idx, f in enumerate(factors, start=1):
        od = 250000 if idx == 1 else scale_val(250000, f)
        obr = 60000 if idx == 1 else scale_val(60000, f)
        cash_d = 725000 if idx == 1 else scale_val(725000, f)
        cash_br = 160000 if idx == 1 else scale_val(160000, f)
        bad = 30000 if idx == 1 else scale_val(30000, f)
        dish = 15000 if idx == 1 else scale_val(15000, f)
        ret = 50000 if idx == 1 else scale_val(50000, f)
        cbr = 90000 if idx == 1 else scale_val(90000, f)
        cd = 240000 if idx == 1 else scale_val(240000, f)
        cash_sales = 315000 if idx == 1 else scale_val(315000, f)
        tot_br = cash_br + dish + cbr
        br_rec = tot_br - obr
        tot_d = cash_d + ret + br_rec + bad + cd
        csales = tot_d - (od + dish)
        tsales = cash_sales + csales
        br_tbl = build_ledger_table(
            "br", "Bills Receivable Account", "பெறுதற்குரிய மாற்றுச்சீட்டுக் கணக்கு",
            [("br_open", "To Balance b/d", "இருப்பு கீ/கொ", obr), ("br_rec", "To Sundry debtors A/c (Bal. fig.)", "பற்பல கடனாளிகள் க/கு", br_rec)],
            [("br_cash", "By Cash A/c", "ரொக்க க/கு", cash_br), ("br_dish", "By Sundry debtors A/c (Dishonoured)", "பற்பல கடனாளிகள் க/கு (மறுக்கப்பட்டது)", dish), ("br_close", "By Balance c/d", "இருப்பு கீ/இ", cbr)],
            tot_br,
        )
        d_tbl = build_ledger_table(
            "debtors", "Total Debtors Account", "மொத்த கடனாளிகள் கணக்கு",
            [("d_open", "To Balance b/d", "இருப்பு கீ/கொ", od), ("d_dish", "To B/R A/c (Dishonoured)", "பெ.மா.சீட்டு க/கு (மறுக்கப்பட்டது)", dish), ("d_csales", "To Sales A/c (Credit sales)", "விற்பனை க/கு (கடன்)", csales)],
            [("d_cash", "By Cash A/c", "ரொக்க க/கு", cash_d), ("d_ret", "By Sales returns A/c", "உள் திருப்பம் க/கு", ret), ("d_br", "By B/R A/c (Received)", "பெ.மா.சீட்டு க/கு (பெற்றது)", br_rec), ("d_bad", "By Bad debts A/c", "வாராக்கடன் க/கு", bad), ("d_close", "By Balance c/d", "இருப்பு கீ/இ", cd)],
            tot_d,
        )
        s_tbl = {
            "id": "total_sales", "title_en": "Total Sales", "title_ta": "மொத்த விற்பனை",
            "columns": [{"key": "p", "label_en": "Particulars", "label_ta": "விவரம்", "type": "label"}, {"key": "a", "label_en": "Amount (₹)", "label_ta": "தொகை (₹)", "type": "amount"}],
            "rows": [
                [text_cell("Cash sales", "ரொக்க விற்பனை"), input_cell("cash_sales", cash_sales)],
                [text_cell("Add: Credit sales", "கூட்டுக: கடன் விற்பனை"), input_cell("credit_sales", csales)],
                [text_cell("Total sales", "மொத்த விற்பனை"), input_cell("total_sales", tsales)],
            ],
        }
        q13_sets.append({
            "set_number": idx,
            "prompt_en": "From the following details, calculate total sales.",
            "prompt_ta": "கீழ்க்கண்ட விவரங்களைக் கொண்டு மொத்த விற்பனையைக் காண்க.",
            "given_data": {
                "tables": [{
                    "title_en": "Particulars", "title_ta": "விவரம்",
                    "headers_en": ["Particulars", "Amount (₹)"], "headers_ta": ["விவரம்", "தொகை (₹)"],
                    "rows": [
                        {"en": ["Debtors (01.04.2018)", fmt_inr(od)], "ta": ["தொடக்க கடனாளிகள்", fmt_inr(od)]},
                        {"en": ["Bills receivable (01.04.2018)", fmt_inr(obr)], "ta": ["தொடக்க பெறுதற்குரிய மாற்றுச்சீட்டு", fmt_inr(obr)]},
                        {"en": ["Cash received from debtors", fmt_inr(cash_d)], "ta": ["கடனாளிகளிடமிருந்து பெற்ற ரொக்கம்", fmt_inr(cash_d)]},
                        {"en": ["Cash received for B/R", fmt_inr(cash_br)], "ta": ["பெ.மா.சீட்டுக்காக ரொக்கம் பெற்றது", fmt_inr(cash_br)]},
                        {"en": ["Bad debts", fmt_inr(bad)], "ta": ["வாராக்கடன்", fmt_inr(bad)]},
                        {"en": ["B/R dishonoured", fmt_inr(dish)], "ta": ["பெ.மா.சீட்டு மறுக்கப்பட்டது", fmt_inr(dish)]},
                        {"en": ["Returns inwards", fmt_inr(ret)], "ta": ["உள் திருப்பம்", fmt_inr(ret)]},
                        {"en": ["B/R (31.03.2019)", fmt_inr(cbr)], "ta": ["இறுதி பெறுதற்குரிய மாற்றுச்சீட்டு", fmt_inr(cbr)]},
                        {"en": ["Debtors (31.03.2019)", fmt_inr(cd)], "ta": ["இறுதி கடனாளிகள்", fmt_inr(cd)]},
                        {"en": ["Cash sales", fmt_inr(cash_sales)], "ta": ["ரொக்க விற்பனை", fmt_inr(cash_sales)]},
                    ],
                }],
                "notes_en": [], "notes_ta": [],
            },
            "answer_tables": [br_tbl, d_tbl, s_tbl],
            "explanation_en": f"1. B/R A/c gives Bills Received = ₹{fmt_inr(br_rec)}.\n2. Debtors A/c gives Credit Sales = ₹{fmt_inr(csales)}.\n3. Total Sales = ₹{fmt_inr(cash_sales)} + ₹{fmt_inr(csales)} = ₹{fmt_inr(tsales)}.",
            "explanation_ta": f"1. பெ.மா.சீட்டு க/கு மூலம் பெற்ற சீட்டு = ₹{fmt_inr(br_rec)}.\n2. கடனாளிகள் க/கு மூலம் கடன் விற்பனை = ₹{fmt_inr(csales)}.\n3. மொத்த விற்பனை = ₹{fmt_inr(tsales)}.",
            "explanation_tanglish": f"First B/R A/c pottu Bills Received = ₹{fmt_inr(br_rec)} kandupidinga. Apram adha Debtors A/c Credit-la podunga, Dishonoured-a Debit-la podunga. Credit Sales = ₹{fmt_inr(csales)}, Total Sales = ₹{fmt_inr(tsales)}!",
        })
    questions.append({
        "question_number": 13,
        "template_type": "br_and_debtors",
        "title_en": "Q13. Total Sales with Bills Receivable",
        "title_ta": "வினா 13. மாற்றுச்சீட்டுடன் மொத்த விற்பனை",
        "sets": q13_sets,
    })

    # Q14: Credit Purchases from Total Creditors A/c (PDF p.14)
    q14_sets = []
    for idx, f in enumerate(factors, start=1):
        ocr = 170000 if idx == 1 else scale_val(170000, f)
        ret = 20000 if idx == 1 else scale_val(20000, f)
        cash = 450000 if idx == 1 else scale_val(450000, f)
        ccr = 190000 if idx == 1 else scale_val(190000, f)
        tot = cash + ret + ccr
        cpur = tot - ocr
        tbl = build_ledger_table(
            "creditors", "Total Creditors Account", "மொத்த கடனீந்தோர் கணக்கு",
            [("c_cash", "To Cash A/c (Paid)", "ரொக்க க/கு (செலுத்தியது)", cash), ("c_ret", "To Purchase returns A/c", "கொள்முதல் திருப்பம் க/கு", ret), ("c_close", "To Balance c/d", "இருப்பு கீ/இ", ccr)],
            [("c_open", "By Balance b/d", "இருப்பு கீ/கொ", ocr), ("c_cpur", "By Purchases A/c (Credit purchases)", "கொள்முதல் க/கு (கடன்)", cpur)],
            tot,
        )
        q14_sets.append({
            "set_number": idx,
            "prompt_en": "From the following details, find out credit purchases.",
            "prompt_ta": "பின்வரும் தகவல்களிலிருந்து கடன் கொள்முதலைக் காணவும்.",
            "given_data": {
                "tables": [{
                    "title_en": "Particulars", "title_ta": "விவரம்",
                    "headers_en": ["Particulars", "Amount (₹)"], "headers_ta": ["விவரம்", "தொகை (₹)"],
                    "rows": [
                        {"en": ["Opening creditors", fmt_inr(ocr)], "ta": ["தொடக்க கடனீந்தோர்", fmt_inr(ocr)]},
                        {"en": ["Purchase returns", fmt_inr(ret)], "ta": ["கொள்முதல் திருப்பம்", fmt_inr(ret)]},
                        {"en": ["Cash paid to creditors", fmt_inr(cash)], "ta": ["கடனீந்தோருக்கு செலுத்தியது", fmt_inr(cash)]},
                        {"en": ["Closing creditors", fmt_inr(ccr)], "ta": ["இறுதி கடனீந்தோர்", fmt_inr(ccr)]},
                    ],
                }],
                "notes_en": [], "notes_ta": [],
            },
            "answer_tables": [tbl],
            "explanation_en": f"Debit side total = ₹{fmt_inr(tot)}. Credit Purchases = ₹{fmt_inr(tot)} - Opening Creditors (₹{fmt_inr(ocr)}) = ₹{fmt_inr(cpur)}.",
            "explanation_ta": f"பற்றுப் பக்க மொத்தம் = ₹{fmt_inr(tot)}. கடன் கொள்முதல் = ₹{fmt_inr(tot)} - தொடக்க கடனீந்தோர் (₹{fmt_inr(ocr)}) = ₹{fmt_inr(cpur)}.",
            "explanation_tanglish": f"Creditors A/c Debit side add panna ₹{fmt_inr(tot)} varum. Opening Creditors ₹{fmt_inr(ocr)} minus panna Credit Purchases = ₹{fmt_inr(cpur)}!",
        })
    questions.append({
        "question_number": 14,
        "template_type": "creditors_account",
        "title_en": "Q14. Find Credit Purchases (Total Creditors A/c)",
        "title_ta": "வினா 14. கடன் கொள்முதல் காண்க (மொத்த கடனீந்தோர் க/கு)",
        "sets": q14_sets,
    })

    # Q15: Bills Payable + Creditors -> Total Purchases (PDF p.15)
    q15_sets = []
    for idx, f in enumerate(factors, start=1):
        ocr = 30000 if idx == 1 else scale_val(30000, f)
        obp = 25000 if idx == 1 else scale_val(25000, f)
        cash_cr = 120000 if idx == 1 else scale_val(120000, f)
        cash_bp = 30000 if idx == 1 else scale_val(30000, f)
        ret = 15000 if idx == 1 else scale_val(15000, f)
        cash_pur = 225000 if idx == 1 else scale_val(225000, f)
        ccr = 25000 if idx == 1 else scale_val(25000, f)
        cbp = 20000 if idx == 1 else scale_val(20000, f)
        tot_bp = cash_bp + cbp
        bp_acc = tot_bp - obp
        tot_cr = cash_cr + ret + bp_acc + ccr
        cpur = tot_cr - ocr
        tpur = cash_pur + cpur
        bp_tbl = build_ledger_table(
            "bp", "Bills Payable Account", "செலுத்தற்குரிய மாற்றுச்சீட்டுக் கணக்கு",
            [("bp_cash", "To Cash A/c (Paid)", "ரொக்க க/கு", cash_bp), ("bp_close", "To Balance c/d", "இருப்பு கீ/இ", cbp)],
            [("bp_open", "By Balance b/d", "இருப்பு கீ/கொ", obp), ("bp_acc", "By Sundry creditors A/c (Accepted)", "பற்பல கடனீந்தோர் க/கு (ஏற்கப்பட்டது)", bp_acc)],
            tot_bp,
        )
        cr_tbl = build_ledger_table(
            "creditors", "Total Creditors Account", "மொத்த கடனீந்தோர் கணக்கு",
            [("c_cash", "To Cash A/c", "ரொக்க க/கு", cash_cr), ("c_ret", "To Purchase returns A/c", "கொள்முதல் திருப்பம் க/கு", ret), ("c_bp", "To B/P A/c (Accepted)", "செ.மா.சீட்டு க/கு", bp_acc), ("c_close", "To Balance c/d", "இருப்பு கீ/இ", ccr)],
            [("c_open", "By Balance b/d", "இருப்பு கீ/கொ", ocr), ("c_cpur", "By Purchases A/c (Credit)", "கொள்முதல் க/கு (கடன்)", cpur)],
            tot_cr,
        )
        p_tbl = {
            "id": "total_pur", "title_en": "Total Purchases", "title_ta": "மொத்த கொள்முதல்",
            "columns": [{"key": "p", "label_en": "Particulars", "label_ta": "விவரம்", "type": "label"}, {"key": "a", "label_en": "Amount (₹)", "label_ta": "தொகை (₹)", "type": "amount"}],
            "rows": [
                [text_cell("Cash purchases", "ரொக்க கொள்முதல்"), input_cell("cash_pur", cash_pur)],
                [text_cell("Add: Credit purchases", "கூட்டுக: கடன் கொள்முதல்"), input_cell("credit_pur", cpur)],
                [text_cell("Total purchases", "மொத்த கொள்முதல்"), input_cell("total_pur", tpur)],
            ],
        }
        q15_sets.append({
            "set_number": idx,
            "prompt_en": "From the following particulars, calculate total purchases.",
            "prompt_ta": "பின்வரும் விவரங்களிலிருந்து மொத்த கொள்முதலைக் கணக்கிடவும்.",
            "given_data": {
                "tables": [{
                    "title_en": "Particulars", "title_ta": "விவரம்",
                    "headers_en": ["Particulars", "Amount (₹)"], "headers_ta": ["விவரம்", "தொகை (₹)"],
                    "rows": [
                        {"en": ["Creditors on 01.01.2018", fmt_inr(ocr)], "ta": ["தொடக்க கடனீந்தோர்", fmt_inr(ocr)]},
                        {"en": ["Bills payable on 01.01.2018", fmt_inr(obp)], "ta": ["தொடக்க செ.மா.சீட்டு", fmt_inr(obp)]},
                        {"en": ["Cash paid to creditors", fmt_inr(cash_cr)], "ta": ["கடனீந்தோருக்கு ரொக்கம் செலுத்தியது", fmt_inr(cash_cr)]},
                        {"en": ["Cash paid for B/P", fmt_inr(cash_bp)], "ta": ["செ.மா.சீட்டுக்காக செலுத்தியது", fmt_inr(cash_bp)]},
                        {"en": ["Purchase returns", fmt_inr(ret)], "ta": ["கொள்முதல் திருப்பம்", fmt_inr(ret)]},
                        {"en": ["Cash purchases", fmt_inr(cash_pur)], "ta": ["ரொக்க கொள்முதல்", fmt_inr(cash_pur)]},
                        {"en": ["Creditors on 31.12.2018", fmt_inr(ccr)], "ta": ["இறுதி கடனீந்தோர்", fmt_inr(ccr)]},
                        {"en": ["Bills payable on 31.12.2018", fmt_inr(cbp)], "ta": ["இறுதி செ.மா.சீட்டு", fmt_inr(cbp)]},
                    ],
                }],
                "notes_en": [], "notes_ta": [],
            },
            "answer_tables": [bp_tbl, cr_tbl, p_tbl],
            "explanation_en": f"1. B/P A/c gives Bills Accepted = ₹{fmt_inr(bp_acc)}.\n2. Creditors A/c gives Credit Purchases = ₹{fmt_inr(cpur)}.\n3. Total Purchases = ₹{fmt_inr(cash_pur)} + ₹{fmt_inr(cpur)} = ₹{fmt_inr(tpur)}.",
            "explanation_ta": f"1. செ.மா.சீட்டு க/கு மூலம் ஏற்ற சீட்டு = ₹{fmt_inr(bp_acc)}.\n2. கடனீந்தோர் க/கு மூலம் கடன் கொள்முதல் = ₹{fmt_inr(cpur)}.\n3. மொத்த கொள்முதல் = ₹{fmt_inr(tpur)}.",
            "explanation_tanglish": f"First B/P A/c pottu Bills Accepted = ₹{fmt_inr(bp_acc)} kandupidinga. Apram Creditors A/c Debit-la adha potta Credit Purchases = ₹{fmt_inr(cpur)} varum. Cash Purchases ₹{fmt_inr(cash_pur)} add panna Total Purchases = ₹{fmt_inr(tpur)}!",
        })
    questions.append({
        "question_number": 15,
        "template_type": "bp_and_creditors",
        "title_en": "Q15. Total Purchases with Bills Payable",
        "title_ta": "வினா 15. மாற்றுச்சீட்டுடன் மொத்த கொள்முதல்",
        "sets": q15_sets,
    })

    # Q16: All 4 Accounts (B/R, Debtors, B/P, Creditors) (PDF p.16-17)
    q16_sets = []
    for idx, f in enumerate(factors, start=1):
        od, cd = (240000, 220000) if idx == 1 else (scale_val(240000, f), scale_val(220000, f))
        obr, cbr = (30000, 8000) if idx == 1 else (scale_val(30000, f), scale_val(8000, f))
        ocr, ccr = (120000, 150000) if idx == 1 else (scale_val(120000, f), scale_val(150000, f))
        obp, cbp = (10000, 20000) if idx == 1 else (scale_val(10000, f), scale_val(20000, f))
        cash_d = 600000 if idx == 1 else scale_val(600000, f)
        disc_a = 25000 if idx == 1 else scale_val(25000, f)
        cash_cr = 320000 if idx == 1 else scale_val(320000, f)
        disc_r = 10000 if idx == 1 else scale_val(10000, f)
        cash_bp = 30000 if idx == 1 else scale_val(30000, f)
        cash_br = 60000 if idx == 1 else scale_val(60000, f)
        dish = 4000 if idx == 1 else scale_val(4000, f)
        bad = 16000 if idx == 1 else scale_val(16000, f)

        tot_br = cash_br + dish + cbr
        br_rec = tot_br - obr
        tot_d = cash_d + br_rec + disc_a + bad + cd
        csales = tot_d - (od + dish)
        tot_bp = cash_bp + cbp
        bp_acc = tot_bp - obp
        tot_cr = cash_cr + bp_acc + disc_r + ccr
        cpur = tot_cr - ocr

        br_tbl = build_ledger_table(
            "br", "Bills Receivable Account", "பெறுதற்குரிய மாற்றுச்சீட்டுக் கணக்கு",
            [("br_open", "To Balance b/d", "இருப்பு கீ/கொ", obr), ("br_rec", "To Sundry debtors A/c", "பற்பல கடனாளிகள் க/கு", br_rec)],
            [("br_cash", "By Cash A/c", "ரொக்க க/கு", cash_br), ("br_dish", "By Sundry debtors A/c (Dishonoured)", "கடனாளிகள் க/கு (மறுக்கப்பட்டது)", dish), ("br_close", "By Balance c/d", "இருப்பு கீ/இ", cbr)],
            tot_br,
        )
        d_tbl = build_ledger_table(
            "debtors", "Total Debtors Account", "மொத்த கடனாளிகள் கணக்கு",
            [("d_open", "To Balance b/d", "இருப்பு கீ/கொ", od), ("d_dish", "To B/R A/c (Dishonoured)", "பெ.மா.சீட்டு க/கு", dish), ("d_csales", "To Sales A/c (Credit)", "விற்பனை க/கு (கடன்)", csales)],
            [("d_cash", "By Cash A/c", "ரொக்க க/கு", cash_d), ("d_br", "By B/R A/c", "பெ.மா.சீட்டு க/கு", br_rec), ("d_disc", "By Discount allowed", "அளித்த தள்ளுபடி", disc_a), ("d_bad", "By Bad debts", "வாராக்கடன்", bad), ("d_close", "By Balance c/d", "இருப்பு கீ/இ", cd)],
            tot_d,
        )
        bp_tbl = build_ledger_table(
            "bp", "Bills Payable Account", "செலுத்தற்குரிய மாற்றுச்சீட்டுக் கணக்கு",
            [("bp_cash", "To Cash A/c", "ரொக்க க/கு", cash_bp), ("bp_close", "To Balance c/d", "இருப்பு கீ/இ", cbp)],
            [("bp_open", "By Balance b/d", "இருப்பு கீ/கொ", obp), ("bp_acc", "By Sundry creditors A/c", "பற்பல கடனீந்தோர் க/கு", bp_acc)],
            tot_bp,
        )
        cr_tbl = build_ledger_table(
            "creditors", "Total Creditors Account", "மொத்த கடனீந்தோர் கணக்கு",
            [("c_cash", "To Cash A/c", "ரொக்க க/கு", cash_cr), ("c_bp", "To B/P A/c", "செ.மா.சீட்டு க/கு", bp_acc), ("c_disc", "To Discount received", "பெற்ற தள்ளுபடி", disc_r), ("c_close", "To Balance c/d", "இருப்பு கீ/இ", ccr)],
            [("c_open", "By Balance b/d", "இருப்பு கீ/கொ", ocr), ("c_cpur", "By Purchases A/c (Credit)", "கொள்முதல் க/கு (கடன்)", cpur)],
            tot_cr,
        )
        q16_sets.append({
            "set_number": idx,
            "prompt_en": "Prepare Total Debtors A/c, Total Creditors A/c, Bills Receivable A/c and Bills Payable A/c.",
            "prompt_ta": "மொத்த கடனாளிகள், மொத்த கடனீந்தோர், பெறுதற்குரிய மற்றும் செலுத்தற்குரிய மாற்றுச்சீட்டு கணக்குகளைத் தயாரிக்கவும்.",
            "given_data": {
                "tables": [{
                    "title_en": "Balances", "title_ta": "இருப்புகள்",
                    "headers_en": ["Particulars", "01.04.2018 (₹)", "31.03.2019 (₹)"],
                    "headers_ta": ["விவரம்", "01.04.2018 (₹)", "31.03.2019 (₹)"],
                    "rows": [
                        {"en": ["Sundry debtors", fmt_inr(od), fmt_inr(cd)], "ta": ["பற்பல கடனாளிகள்", fmt_inr(od), fmt_inr(cd)]},
                        {"en": ["Bills receivable", fmt_inr(obr), fmt_inr(cbr)], "ta": ["பெ.மா.சீட்டு", fmt_inr(obr), fmt_inr(cbr)]},
                        {"en": ["Sundry creditors", fmt_inr(ocr), fmt_inr(ccr)], "ta": ["பற்பல கடனீந்தோர்", fmt_inr(ocr), fmt_inr(ccr)]},
                        {"en": ["Bills payable", fmt_inr(obp), fmt_inr(cbp)], "ta": ["செ.மா.சீட்டு", fmt_inr(obp), fmt_inr(cbp)]},
                    ],
                }],
                "notes_en": [
                    f"Cash received from debtors: ₹{fmt_inr(cash_d)}, Discount allowed: ₹{fmt_inr(disc_a)}, Bad debts: ₹{fmt_inr(bad)}",
                    f"Cash paid to creditors: ₹{fmt_inr(cash_cr)}, Discount received: ₹{fmt_inr(disc_r)}",
                    f"Cash received for B/R: ₹{fmt_inr(cash_br)}, B/R dishonoured: ₹{fmt_inr(dish)}, Cash paid for B/P: ₹{fmt_inr(cash_bp)}",
                ],
                "notes_ta": [
                    f"கடனாளிகளிடமிருந்து ரொக்கம்: ₹{fmt_inr(cash_d)}, அளித்த தள்ளுபடி: ₹{fmt_inr(disc_a)}, வாராக்கடன்: ₹{fmt_inr(bad)}",
                    f"கடனீந்தோருக்கு ரொக்கம்: ₹{fmt_inr(cash_cr)}, பெற்ற தள்ளுபடி: ₹{fmt_inr(disc_r)}",
                    f"பெ.மா.சீட்டு ரொக்கம்: ₹{fmt_inr(cash_br)}, மறுக்கப்பட்டது: ₹{fmt_inr(dish)}, செ.மா.சீட்டு செலுத்தியது: ₹{fmt_inr(cash_bp)}",
                ],
            },
            "answer_tables": [br_tbl, d_tbl, bp_tbl, cr_tbl],
            "explanation_en": f"B/R received = ₹{fmt_inr(br_rec)}; Credit Sales = ₹{fmt_inr(csales)}; B/P accepted = ₹{fmt_inr(bp_acc)}; Credit Purchases = ₹{fmt_inr(cpur)}.",
            "explanation_ta": f"பெற்ற சீட்டு = ₹{fmt_inr(br_rec)}; கடன் விற்பனை = ₹{fmt_inr(csales)}; ஏற்ற சீட்டு = ₹{fmt_inr(bp_acc)}; கடன் கொள்முதல் = ₹{fmt_inr(cpur)}.",
            "explanation_tanglish": f"1) B/R A/c -> Bills received = ₹{fmt_inr(br_rec)}. 2) Debtors A/c -> Credit Sales = ₹{fmt_inr(csales)}. 3) B/P A/c -> Bills accepted = ₹{fmt_inr(bp_acc)}. 4) Creditors A/c -> Credit Purchases = ₹{fmt_inr(cpur)}.",
        })
    questions.append({
        "question_number": 16,
        "template_type": "all_four_accounts",
        "title_en": "Q16. Debtors, Creditors, B/R & B/P Accounts",
        "title_ta": "வினா 16. நான்கு கணக்குகள் (கடனாளி, கடனீந்தோர், மாற்றுச்சீட்டு)",
        "sets": q16_sets,
    })

    # Q17: Rakesh - Final Accounts (Debtors + Creditors + Trading & P&L + Balance Sheet) (PDF p.18-19)
    q17_sets = []
    for idx, f in enumerate(factors, start=1):
        s1, s2 = (220000, 160000) if idx == 1 else (scale_val(220000, f), scale_val(160000, f))
        d1, d2 = (530000, 640000) if idx == 1 else (scale_val(530000, f), scale_val(640000, f))
        b1, b2 = (60000, 10000) if idx == 1 else (scale_val(60000, f), scale_val(10000, f))
        m1, m2 = (80000, 80000) if idx == 1 else (scale_val(80000, f), scale_val(80000, f))
        cr1, cr2 = (370000, 420000) if idx == 1 else (scale_val(370000, f), scale_val(420000, f))
        rent = 120000 if idx == 1 else scale_val(120000, f)
        disc_r = 35000 if idx == 1 else scale_val(35000, f)
        disc_a = 25000 if idx == 1 else scale_val(25000, f)
        cash_cr = 1100000 if idx == 1 else scale_val(1100000, f)
        cash_d = 1250000 if idx == 1 else scale_val(1250000, f)
        dr = 100000 if idx == 1 else scale_val(100000, f)
        cash_sales = 20000 if idx == 1 else scale_val(20000, f)
        oc = 520000 if idx == 1 else scale_val(520000, f)

        tot_d = cash_d + disc_a + d2
        csales = tot_d - d1
        tot_cr = cash_cr + disc_r + cr2
        cpur = tot_cr - cr1
        tsales = cash_sales + csales
        tr_tot = tsales + s2
        gp = tr_tot - (s1 + cpur)
        pl_tot = gp + disc_r
        np = pl_tot - (rent + disc_a)
        close_cap = oc + np - dr
        bs_tot = close_cap + cr2

        d_tbl = build_ledger_table(
            "debtors", "Total Debtors Account", "மொத்த கடனாளிகள் கணக்கு",
            [("d_open", "To Balance b/d", "இருப்பு கீ/கொ", d1), ("d_csales", "To Sales A/c (Credit)", "விற்பனை க/கு (கடன்)", csales)],
            [("d_cash", "By Cash A/c", "ரொக்க க/கு", cash_d), ("d_disc", "By Discount allowed", "அளித்த தள்ளுபடி", disc_a), ("d_close", "By Balance c/d", "இருப்பு கீ/இ", d2)],
            tot_d,
        )
        cr_tbl = build_ledger_table(
            "creditors", "Total Creditors Account", "மொத்த கடனீந்தோர் கணக்கு",
            [("c_cash", "To Cash A/c", "ரொக்க க/கு", cash_cr), ("c_disc", "To Discount received", "பெற்ற தள்ளுபடி", disc_r), ("c_close", "To Balance c/d", "இருப்பு கீ/இ", cr2)],
            [("c_open", "By Balance b/d", "இருப்பு கீ/கொ", cr1), ("c_cpur", "By Purchases A/c (Credit)", "கொள்முதல் க/கு (கடன்)", cpur)],
            tot_cr,
        )
        tpl_tbl = build_ledger_table(
            "trading_pl", "Trading & Profit and Loss Account (31.03.2019)", "வியாபார மற்றும் இலாப நட்டக் கணக்கு (31.03.2019)",
            [
                ("t_os", "To Opening stock", "தொடக்கச் சரக்கிருப்பு", s1),
                ("t_pur", "To Purchases", "கொள்முதல்", cpur),
                ("t_gp", "To Gross Profit c/d", "மொத்த இலாபம் கீ/இ", gp),
                ("p_rent", "To Rent paid", "வாடகை செலுத்தியது", rent),
                ("p_disc", "To Discount allowed", "அளித்த தள்ளுபடி", disc_a),
                ("p_np", "To Net Profit", "நிகர இலாபம்", np),
            ],
            [
                ("t_sales", "By Total Sales (Cash + Credit)", "மொத்த விற்பனை", tsales),
                ("t_cs", "By Closing stock", "இறுதிச் சரக்கிருப்பு", s2),
                ("p_gp", "By Gross Profit b/d", "மொத்த இலாபம் கீ/கொ", gp),
                ("p_disc", "By Discount received", "பெற்ற தள்ளுபடி", disc_r),
            ],
            tr_tot + pl_tot,
        )
        bs_tbl = build_ledger_table(
            "balance_sheet", "Balance Sheet as on 31.03.2019", "இருப்பு நிலைக் குறிப்பு (31.03.2019)",
            [
                ("b_oc", "Opening Capital", "தொடக்க முதல்", oc),
                ("b_np", "Add: Net Profit", "கூட்டுக: நிகர இலாபம்", np),
                ("b_dr", "Less: Drawings", "கழிக்க: எடுப்புகள்", dr),
                ("b_cc", "Closing Capital", "இறுதி முதல்", close_cap),
                ("b_cr", "Sundry creditors", "கடனீந்தோர்", cr2),
            ],
            [
                ("b_cash", "Cash at bank", "வங்கி ரொக்கம்", b2),
                ("b_d", "Debtors", "கடனாளிகள்", d2),
                ("b_m", "Machinery", "இயந்திரம்", m2),
                ("b_s", "Closing stock", "இறுதிச் சரக்கிருப்பு", s2),
            ],
            bs_tot,
        )
        q17_sets.append({
            "set_number": idx,
            "prompt_en": "From the following details of Rakesh, prepare Trading and Profit & Loss Account and Balance Sheet as on 31st March 2019.",
            "prompt_ta": "இராகேஷ் என்பவரின் பின்வரும் விவரங்களிலிருந்து 2019, மார்ச் 31 ஆம் நாளைய வியாபார, இலாப நட்டக் கணக்கு மற்றும் இருப்பு நிலைக் குறிப்பு தயாரிக்கவும்.",
            "given_data": {
                "tables": [{
                    "title_en": "Balances", "title_ta": "இருப்புகள்",
                    "headers_en": ["Particulars", "31.03.2018 (₹)", "31.03.2019 (₹)"],
                    "headers_ta": ["விவரம்", "31.03.2018 (₹)", "31.03.2019 (₹)"],
                    "rows": [
                        {"en": ["Stock", fmt_inr(s1), fmt_inr(s2)], "ta": ["சரக்கிருப்பு", fmt_inr(s1), fmt_inr(s2)]},
                        {"en": ["Debtors", fmt_inr(d1), fmt_inr(d2)], "ta": ["கடனாளிகள்", fmt_inr(d1), fmt_inr(d2)]},
                        {"en": ["Cash at bank", fmt_inr(b1), fmt_inr(b2)], "ta": ["வங்கி ரொக்கம்", fmt_inr(b1), fmt_inr(b2)]},
                        {"en": ["Machinery", fmt_inr(m1), fmt_inr(m2)], "ta": ["இயந்திரம்", fmt_inr(m1), fmt_inr(m2)]},
                        {"en": ["Sundry creditors", fmt_inr(cr1), fmt_inr(cr2)], "ta": ["பற்பல கடனீந்தோர்", fmt_inr(cr1), fmt_inr(cr2)]},
                    ],
                }],
                "notes_en": [
                    f"Rent paid: ₹{fmt_inr(rent)}, Discount received: ₹{fmt_inr(disc_r)}, Discount allowed: ₹{fmt_inr(disc_a)}",
                    f"Cash paid to creditors: ₹{fmt_inr(cash_cr)}, Cash received from debtors: ₹{fmt_inr(cash_d)}",
                    f"Drawings: ₹{fmt_inr(dr)}, Cash sales: ₹{fmt_inr(cash_sales)}, Capital on 01.04.2018: ₹{fmt_inr(oc)}",
                ],
                "notes_ta": [
                    f"வாடகை: ₹{fmt_inr(rent)}, பெற்ற தள்ளுபடி: ₹{fmt_inr(disc_r)}, அளித்த தள்ளுபடி: ₹{fmt_inr(disc_a)}",
                    f"கடனீந்தோருக்கு ரொக்கம்: ₹{fmt_inr(cash_cr)}, கடனாளிகளிடமிருந்து ரொக்கம்: ₹{fmt_inr(cash_d)}",
                    f"எடுப்புகள்: ₹{fmt_inr(dr)}, ரொக்க விற்பனை: ₹{fmt_inr(cash_sales)}, 01.04.2018 முதல்: ₹{fmt_inr(oc)}",
                ],
            },
            "answer_tables": [d_tbl, cr_tbl, tpl_tbl, bs_tbl],
            "explanation_en": f"1. Debtors A/c -> Credit Sales = ₹{fmt_inr(csales)} (Total Sales = ₹{fmt_inr(tsales)}).\n2. Creditors A/c -> Credit Purchases = ₹{fmt_inr(cpur)}.\n3. Gross Profit = ₹{fmt_inr(gp)}; Net Profit = ₹{fmt_inr(np)}.\n4. Balance Sheet Total = ₹{fmt_inr(bs_tot)}.",
            "explanation_ta": f"1. கடன் விற்பனை = ₹{fmt_inr(csales)}.\n2. கடன் கொள்முதல் = ₹{fmt_inr(cpur)}.\n3. மொத்த இலாபம் = ₹{fmt_inr(gp)}; நிகர இலாபம் = ₹{fmt_inr(np)}.\n4. இருப்பு நிலைக் குறிப்பு மொத்தம் = ₹{fmt_inr(bs_tot)}.",
            "explanation_tanglish": f"Debtors A/c -> Credit Sales ₹{fmt_inr(csales)}; Creditors A/c -> Credit Purchases ₹{fmt_inr(cpur)}. Trading A/c-la Gross Profit = ₹{fmt_inr(gp)}, P&L-la Net Profit = ₹{fmt_inr(np)}, Balance Sheet tally = ₹{fmt_inr(bs_tot)}!",
        })
    questions.append({
        "question_number": 17,
        "template_type": "final_accounts",
        "title_en": "Q17. Final Accounts (Rakesh)",
        "title_ta": "வினா 17. இறுதிக் கணக்குகள் (இராகேஷ்)",
        "sets": q17_sets,
    })

    # Q18: Mary (Cash Book given -> find Closing Debtors -> Trading & P&L + BS) (PDF p.20-21)
    q18_sets = []
    for idx, f in enumerate(factors, start=1):
        cash_open = 120000 if idx == 1 else scale_val(120000, f)
        cash_sales = 360000 if idx == 1 else scale_val(360000, f)
        cash_d = 340000 if idx == 1 else scale_val(340000, f)
        cash_pur = 150000 if idx == 1 else scale_val(150000, f)
        cash_cr = 250000 if idx == 1 else scale_val(250000, f)
        wages = 70000 if idx == 1 else scale_val(70000, f)
        sundry_exp = 127000 if idx == 1 else scale_val(127000, f)
        cash_close = (cash_open + cash_sales + cash_d) - (cash_pur + cash_cr + wages + sundry_exp)
        s1, s2 = (110000, 180000) if idx == 1 else (scale_val(110000, f), scale_val(180000, f))
        d1 = 130000 if idx == 1 else scale_val(130000, f)
        cr1, cr2 = (160000, 90000) if idx == 1 else (scale_val(160000, f), scale_val(90000, f))
        ff = 80000 if idx == 1 else scale_val(80000, f)
        cpur = 180000 if idx == 1 else scale_val(180000, f)
        csales = 290000 if idx == 1 else scale_val(290000, f)
        oc = 280000 if idx == 1 else scale_val(280000, f)

        d2 = (d1 + csales) - cash_d
        tsales = cash_sales + csales
        tpur = cash_pur + cpur
        gp = (tsales + s2) - (s1 + tpur + wages)
        dep = int(round(ff * 0.10))
        net_ff = ff - dep
        np = gp - (sundry_exp + dep)
        close_cap = oc + np
        bs_tot = close_cap + cr2

        d_tbl = build_ledger_table(
            "debtors", "Total Debtors Account", "மொத்த கடனாளிகள் கணக்கு",
            [("d_open", "To Balance b/d", "இருப்பு கீ/கொ", d1), ("d_csales", "To Sales A/c (Credit)", "விற்பனை க/கு (கடன்)", csales)],
            [("d_cash", "By Cash A/c", "ரொக்க க/கு", cash_d), ("d_close", "By Balance c/d (Bal. fig.)", "இருப்பு கீ/இ", d2)],
            d1 + csales,
        )
        tpl_tbl = build_ledger_table(
            "trading_pl", "Trading & P&L Account (31.03.2019)", "வியாபார மற்றும் இலாப நட்டக் கணக்கு (31.03.2019)",
            [
                ("t_os", "To Opening stock", "தொடக்கச் சரக்கிருப்பு", s1),
                ("t_pur", "To Total Purchases (Cash + Credit)", "மொத்த கொள்முதல்", tpur),
                ("t_wag", "To Wages", "கூலி", wages),
                ("t_gp", "To Gross Profit c/d", "மொத்த இலாபம் கீ/இ", gp),
                ("p_exp", "To Sundry expenses", "பற்பலச் செலவுகள்", sundry_exp),
                ("p_dep", "To Depreciation on Furniture (10%)", "அறைகலன் தேய்மானம் (10%)", dep),
                ("p_np", "To Net Profit", "நிகர இலாபம்", np),
            ],
            [
                ("t_sales", "By Total Sales (Cash + Credit)", "மொத்த விற்பனை", tsales),
                ("t_cs", "By Closing stock", "இறுதிச் சரக்கிருப்பு", s2),
                ("p_gp", "By Gross Profit b/d", "மொத்த இலாபம் கீ/கொ", gp),
            ],
            tsales + s2 + gp,
        )
        bs_tbl = build_ledger_table(
            "balance_sheet", "Balance Sheet as on 31.03.2019", "இருப்பு நிலைக் குறிப்பு (31.03.2019)",
            [("b_cc", "Closing Capital (Opening + NP)", "இறுதி முதல்", close_cap), ("b_cr", "Sundry creditors", "கடனீந்தோர்", cr2)],
            [("b_cash", "Cash", "ரொக்கம்", cash_close), ("b_d", "Debtors", "பற்பல கடனாளிகள்", d2), ("b_ff", "Furniture & fittings (net)", "அறைகலன் (தேய்மானம் நீக்கி)", net_ff), ("b_s", "Closing stock", "இறுதிச் சரக்கிருப்பு", s2)],
            bs_tot,
        )
        q18_sets.append({
            "set_number": idx,
            "prompt_en": "Mary does not keep books under double entry. Prepare Trading & P&L Account and Balance Sheet as on 31st March 2019.",
            "prompt_ta": "மேரி இரட்டைப்பதிவு முறையில் பராமரிப்பதில்லை. 2019, மார்ச் 31 அன்று வியாபார, இலாப நட்டக் கணக்கு மற்றும் இருப்பு நிலைக் குறிப்பு தயாரிக்கவும்.",
            "given_data": {
                "tables": [{
                    "title_en": "Cash Book Summary & Balances", "title_ta": "ரொக்க ஏடு மற்றும் இருப்புகள்",
                    "headers_en": ["Particulars", "Amount (₹)"], "headers_ta": ["விவரம்", "தொகை (₹)"],
                    "rows": [
                        {"en": ["Cash (Opening / Closing)", f"{fmt_inr(cash_open)} / {fmt_inr(cash_close)}"], "ta": ["ரொக்கம் (தொடக்கம் / இறுதி)", f"{fmt_inr(cash_open)} / {fmt_inr(cash_close)}"]},
                        {"en": ["Cash sales / Credit sales", f"{fmt_inr(cash_sales)} / {fmt_inr(csales)}"], "ta": ["ரொக்க / கடன் விற்பனை", f"{fmt_inr(cash_sales)} / {fmt_inr(csales)}"]},
                        {"en": ["Cash received from debtors", fmt_inr(cash_d)], "ta": ["கடனாளிகளிடமிருந்து ரொக்கம்", fmt_inr(cash_d)]},
                        {"en": ["Cash purchases / Credit purchases", f"{fmt_inr(cash_pur)} / {fmt_inr(cpur)}"], "ta": ["ரொக்க / கடன் கொள்முதல்", f"{fmt_inr(cash_pur)} / {fmt_inr(cpur)}"]},
                        {"en": ["Wages / Sundry expenses", f"{fmt_inr(wages)} / {fmt_inr(sundry_exp)}"], "ta": ["கூலி / பற்பல செலவுகள்", f"{fmt_inr(wages)} / {fmt_inr(sundry_exp)}"]},
                        {"en": ["Stock (Opening / Closing)", f"{fmt_inr(s1)} / {fmt_inr(s2)}"], "ta": ["சரக்கிருப்பு (தொடக்கம் / இறுதி)", f"{fmt_inr(s1)} / {fmt_inr(s2)}"]},
                        {"en": ["Opening Debtors / Opening Capital", f"{fmt_inr(d1)} / {fmt_inr(oc)}"], "ta": ["தொடக்க கடனாளிகள் / முதல்", f"{fmt_inr(d1)} / {fmt_inr(oc)}"]},
                        {"en": ["Closing Creditors / Furniture", f"{fmt_inr(cr2)} / {fmt_inr(ff)}"], "ta": ["இறுதி கடனீந்தோர் / அறைகலன்", f"{fmt_inr(cr2)} / {fmt_inr(ff)}"]},
                    ],
                }],
                "notes_en": ["Depreciate furniture & fittings by 10% p.a."],
                "notes_ta": ["அறைகலன் மற்றும் பொருத்துகைகள் மீது 10% தேய்மானம் நீக்கவும்."],
            },
            "answer_tables": [d_tbl, tpl_tbl, bs_tbl],
            "explanation_en": f"1. Closing Debtors = ₹{fmt_inr(d2)}.\n2. Gross Profit = ₹{fmt_inr(gp)}.\n3. Net Profit (after ₹{fmt_inr(dep)} depreciation) = ₹{fmt_inr(np)}.\n4. Balance Sheet Total = ₹{fmt_inr(bs_tot)}.",
            "explanation_ta": f"1. இறுதி கடனாளிகள் = ₹{fmt_inr(d2)}.\n2. மொத்த இலாபம் = ₹{fmt_inr(gp)}.\n3. நிகர இலாபம் = ₹{fmt_inr(np)}.\n4. இருப்பு நிலைக் குறிப்பு = ₹{fmt_inr(bs_tot)}.",
            "explanation_tanglish": f"Debtors A/c-la Closing Debtors = ₹{fmt_inr(d2)} kandupidinga. Trading A/c GP = ₹{fmt_inr(gp)}, P&L-la 10% dep (₹{fmt_inr(dep)}) minus panna NP = ₹{fmt_inr(np)}, Balance Sheet = ₹{fmt_inr(bs_tot)}!",
        })
    questions.append({
        "question_number": 18,
        "template_type": "final_accounts_cashbook",
        "title_en": "Q18. Final Accounts with Cash Book (Mary)",
        "title_ta": "வினா 18. ரொக்க ஏடுடன் இறுதிக் கணக்குகள் (மேரி)",
        "sets": q18_sets,
    })

    # Q19: Arun - Opening SOA + Creditors + Trading & P&L + BS (PDF p.22-23)
    q19_sets = []
    for idx, f in enumerate(factors, start=1):
        lb = 240000 if idx == 1 else scale_val(240000, f)
        s1, s2 = (120000, 170000) if idx == 1 else (scale_val(120000, f), scale_val(170000, f))
        d1, d2 = (40000, 51500) if idx == 1 else (scale_val(40000, f), scale_val(51500, f))
        cr1, cr2 = (50000, 45000) if idx == 1 else (scale_val(50000, f), scale_val(45000, f))
        c1, c2 = (30000, 53000) if idx == 1 else (scale_val(30000, f), scale_val(53000, f))
        wages = 65000 if idx == 1 else scale_val(65000, f)
        carr_out = 7500 if idx == 1 else scale_val(7500, f)
        sundry_exp = 28000 if idx == 1 else scale_val(28000, f)
        cash_cr = 600000 if idx == 1 else scale_val(600000, f)
        dr = 10000 if idx == 1 else scale_val(10000, f)
        tsales_gross = 770000 if idx == 1 else scale_val(770000, f)
        pret = 30000 if idx == 1 else scale_val(30000, f)
        sret = 25000 if idx == 1 else scale_val(25000, f)
        rdd = 1500 if idx == 1 else scale_val(1500, f)

        oc = (lb + s1 + d1 + c1) - cr1
        tot_cr = cash_cr + pret + cr2
        cpur = tot_cr - cr1
        net_pur = cpur - pret
        net_sales = tsales_gross - sret
        gp = (net_sales + s2) - (s1 + net_pur + wages)
        dep = int(round(lb * 0.05))
        net_lb = lb - dep
        net_d2 = d2 - rdd
        np = gp - (carr_out + sundry_exp + dep + rdd)
        close_cap = oc + np - dr
        bs_tot = close_cap + cr2

        soa_tbl = build_soa_table(
            "open_soa", "Opening Statement of Affairs (31.12.2017)", "தொடக்க நிலையறிக்கை (31.12.2017)",
            [("Sundry creditors", "கடனீந்தோர்", cr1)],
            [("Land & building", "நிலம் & கட்டடம்", lb), ("Stock", "சரக்கிருப்பு", s1), ("Debtors", "கடனாளிகள்", d1), ("Cash at bank", "வங்கி ரொக்கம்", c1)],
            "open_cap", oc,
        )
        cr_tbl = build_ledger_table(
            "creditors", "Total Creditors Account", "மொத்த கடனீந்தோர் கணக்கு",
            [("c_cash", "To Cash A/c", "ரொக்க க/கு", cash_cr), ("c_ret", "To Purchase returns", "கொள்முதல் திருப்பம்", pret), ("c_close", "To Balance c/d", "இருப்பு கீ/இ", cr2)],
            [("c_open", "By Balance b/d", "இருப்பு கீ/கொ", cr1), ("c_cpur", "By Purchases A/c (Credit)", "கொள்முதல் க/கு (கடன்)", cpur)],
            tot_cr,
        )
        tpl_tbl = build_ledger_table(
            "trading_pl", "Trading & P&L Account (31.12.2018)", "வியாபார மற்றும் இலாப நட்டக் கணக்கு (31.12.2018)",
            [
                ("t_os", "To Opening stock", "தொடக்கச் சரக்கிருப்பு", s1),
                ("t_pur", "To Net Purchases", "நிகர கொள்முதல்", net_pur),
                ("t_wag", "To Wages", "கூலி", wages),
                ("t_gp", "To Gross Profit c/d", "மொத்த இலாபம் கீ/இ", gp),
                ("p_co", "To Carriage outwards", "வெளித்தூக்குக் கூலி", carr_out),
                ("p_exp", "To Sundry expenses", "பற்பல செலவுகள்", sundry_exp),
                ("p_dep", "To Depreciation on L&B (5%)", "நிலம் & கட்டட தேய்மானம் (5%)", dep),
                ("p_rdd", "To Provision for doubtful debts", "ஐயக்கடன் ஒதுக்கு", rdd),
                ("p_np", "To Net Profit", "நிகர இலாபம்", np),
            ],
            [
                ("t_sales", "By Net Sales", "நிகர விற்பனை", net_sales),
                ("t_cs", "By Closing stock", "இறுதிச் சரக்கிருப்பு", s2),
                ("p_gp", "By Gross Profit b/d", "மொத்த இலாபம் கீ/கொ", gp),
            ],
            net_sales + s2 + gp,
        )
        bs_tbl = build_ledger_table(
            "balance_sheet", "Balance Sheet as on 31.12.2018", "இருப்பு நிலைக் குறிப்பு (31.12.2018)",
            [("b_cc", "Closing Capital", "இறுதி முதல்", close_cap), ("b_cr", "Sundry creditors", "கடனீந்தோர்", cr2)],
            [("b_lb", "Land & building (net)", "நிலம் & கட்டடம் (நிகர)", net_lb), ("b_d", "Debtors (net)", "கடனாளிகள் (நிகர)", net_d2), ("b_s", "Closing stock", "இறுதிச் சரக்கிருப்பு", s2), ("b_c", "Cash at bank", "வங்கி ரொக்கம்", c2)],
            bs_tot,
        )
        q19_sets.append({
            "set_number": idx,
            "prompt_en": "Arun keeps his books by single entry. Prepare Trading & P&L Account and Balance Sheet as on 31st December 2018.",
            "prompt_ta": "அருண் தன் ஏடுகளை இரட்டைப்பதிவு முறையில் பராமரிப்பதில்லை. 2018, டிசம்பர் 31 அன்று வியாபார, இலாப நட்டக் கணக்கு மற்றும் இருப்பு நிலைக் குறிப்பு தயாரிக்கவும்.",
            "given_data": {
                "tables": [{
                    "title_en": "Balances", "title_ta": "இருப்புகள்",
                    "headers_en": ["Particulars", "31.12.2017 (₹)", "31.12.2018 (₹)"],
                    "headers_ta": ["விவரம்", "31.12.2017 (₹)", "31.12.2018 (₹)"],
                    "rows": [
                        {"en": ["Land & building", fmt_inr(lb), fmt_inr(lb)], "ta": ["நிலம் & கட்டடம்", fmt_inr(lb), fmt_inr(lb)]},
                        {"en": ["Stock", fmt_inr(s1), fmt_inr(s2)], "ta": ["சரக்கிருப்பு", fmt_inr(s1), fmt_inr(s2)]},
                        {"en": ["Debtors", fmt_inr(d1), fmt_inr(d2)], "ta": ["கடனாளிகள்", fmt_inr(d1), fmt_inr(d2)]},
                        {"en": ["Creditors", fmt_inr(cr1), fmt_inr(cr2)], "ta": ["கடனீந்தோர்", fmt_inr(cr1), fmt_inr(cr2)]},
                        {"en": ["Cash at bank", fmt_inr(c1), fmt_inr(c2)], "ta": ["வங்கி ரொக்கம்", fmt_inr(c1), fmt_inr(c2)]},
                    ],
                }],
                "notes_en": [
                    f"Wages: ₹{fmt_inr(wages)}, Carriage outwards: ₹{fmt_inr(carr_out)}, Sundry expenses: ₹{fmt_inr(sundry_exp)}",
                    f"Cash paid to creditors: ₹{fmt_inr(cash_cr)}, Drawings: ₹{fmt_inr(dr)}",
                    f"Total sales: ₹{fmt_inr(tsales_gross)}, Purchase returns: ₹{fmt_inr(pret)}, Sales returns: ₹{fmt_inr(sret)}",
                    f"Depreciate Land & building by 5% and create ₹{fmt_inr(rdd)} reserve for doubtful debts.",
                ],
                "notes_ta": [
                    f"கூலி: ₹{fmt_inr(wages)}, வெளித்தூக்குக் கூலி: ₹{fmt_inr(carr_out)}, பற்பல செலவுகள்: ₹{fmt_inr(sundry_exp)}",
                    f"கடனீந்தோருக்கு ரொக்கம்: ₹{fmt_inr(cash_cr)}, எடுப்புகள்: ₹{fmt_inr(dr)}",
                    f"மொத்த விற்பனை: ₹{fmt_inr(tsales_gross)}, கொள்முதல் திருப்பம்: ₹{fmt_inr(pret)}, விற்பனைத் திருப்பம்: ₹{fmt_inr(sret)}",
                    f"நிலம் & கட்டடம் மீது 5% தேய்மானம் மற்றும் ₹{fmt_inr(rdd)} ஐயக்கடன் ஒதுக்கு உருவாக்கவும்.",
                ],
            },
            "answer_tables": [soa_tbl, cr_tbl, tpl_tbl, bs_tbl],
            "explanation_en": f"1. Opening Capital = ₹{fmt_inr(oc)}.\n2. Credit Purchases = ₹{fmt_inr(cpur)} (Net = ₹{fmt_inr(net_pur)}).\n3. GP = ₹{fmt_inr(gp)}, NP = ₹{fmt_inr(np)}.\n4. Balance Sheet = ₹{fmt_inr(bs_tot)}.",
            "explanation_ta": f"1. தொடக்க முதல் = ₹{fmt_inr(oc)}.\n2. கடன் கொள்முதல் = ₹{fmt_inr(cpur)}.\n3. மொத்த இலாபம் = ₹{fmt_inr(gp)}, நிகர இலாபம் = ₹{fmt_inr(np)}.\n4. இருப்பு நிலைக் குறிப்பு = ₹{fmt_inr(bs_tot)}.",
            "explanation_tanglish": f"Opening SOA-la Opening Capital = ₹{fmt_inr(oc)}. Creditors A/c-la Purchases = ₹{fmt_inr(cpur)}. Trading GP = ₹{fmt_inr(gp)}, P&L NP = ₹{fmt_inr(np)}, Balance Sheet tally = ₹{fmt_inr(bs_tot)}!",
        })
    questions.append({
        "question_number": 19,
        "template_type": "final_accounts_arun",
        "title_en": "Q19. Final Accounts with Adjustments (Arun)",
        "title_ta": "வினா 19. சரிக்கட்டுதல்களுடன் இறுதிக் கணக்குகள் (அருண்)",
        "sets": q19_sets,
    })

    # Q20: Selvam - Opening SOA + Trading & P&L + Balance Sheet (PDF p.24-25)
    q20_sets = []
    for idx, f in enumerate(factors, start=1):
        mach = 60000 if idx == 1 else scale_val(60000, f)
        b1, b2 = (25000, 33000) if idx == 1 else (scale_val(25000, f), scale_val(33000, f))
        d1, d2 = (70000, 100000) if idx == 1 else (scale_val(70000, f), scale_val(100000, f))
        s1, s2 = (45000, 22000) if idx == 1 else (scale_val(45000, f), scale_val(22000, f))
        br1, br2 = (20000, 38000) if idx == 1 else (scale_val(20000, f), scale_val(38000, f))
        bl = 45000 if idx == 1 else scale_val(45000, f)
        cr1, cr2 = (25000, 21000) if idx == 1 else (scale_val(25000, f), scale_val(21000, f))

        cash_sales = 20000 if idx == 1 else scale_val(20000, f)
        csales = 180000 if idx == 1 else scale_val(180000, f)
        cash_pur = 8000 if idx == 1 else scale_val(8000, f)
        cpur = 52000 if idx == 1 else scale_val(52000, f)
        wages = 6000 if idx == 1 else scale_val(6000, f)
        sal = 23500 if idx == 1 else scale_val(23500, f)
        adv = 7000 if idx == 1 else scale_val(7000, f)
        int_bl = 4500 if idx == 1 else scale_val(4500, f)
        dr = 60000 if idx == 1 else scale_val(60000, f)
        ac = 21000 if idx == 1 else scale_val(21000, f)

        oc = (mach + b1 + d1 + s1 + br1) - (bl + cr1)
        tsales = cash_sales + csales
        tpur = cash_pur + cpur
        gp = (tsales + s2) - (s1 + tpur + wages)
        dep = int(round(mach * 0.10))
        rdd = int(round(d2 * 0.01))
        net_mach = mach - dep
        net_d2 = d2 - rdd
        np = gp - (adv + sal + dep + rdd + int_bl)
        close_cap = oc + np + ac - dr
        bs_tot = close_cap + bl + cr2

        soa_tbl = build_soa_table(
            "open_soa", "Opening Statement of Affairs (01.01.2018)", "தொடக்க நிலையறிக்கை (01.01.2018)",
            [("Bank loan", "வங்கி கடன்", bl), ("Sundry creditors", "பற்பல கடனீந்தோர்", cr1)],
            [("Machinery", "இயந்திரம்", mach), ("Cash at bank", "வங்கி ரொக்கம்", b1), ("Sundry debtors", "பற்பல கடனாளிகள்", d1), ("Stock", "சரக்கிருப்பு", s1), ("Bills receivable", "பெ.மா.சீட்டு", br1)],
            "open_cap", oc,
        )
        tpl_tbl = build_ledger_table(
            "trading_pl", "Trading & P&L Account (31.12.2018)", "வியாபார மற்றும் இலாப நட்டக் கணக்கு (31.12.2018)",
            [
                ("t_os", "To Opening stock", "தொடக்கச் சரக்கிருப்பு", s1),
                ("t_pur", "To Total Purchases (Cash + Credit)", "மொத்த கொள்முதல்", tpur),
                ("t_wag", "To Wages", "கூலி", wages),
                ("t_gp", "To Gross Profit c/d", "மொத்த இலாபம் கீ/இ", gp),
                ("p_adv", "To Advertisement", "விளம்பரம்", adv),
                ("p_sal", "To Salaries", "சம்பளம்", sal),
                ("p_dep", "To Depreciation on Machinery (10%)", "இயந்திரம் தேய்மானம் (10%)", dep),
                ("p_rdd", "To Provision for doubtful debts (1%)", "ஐயக்கடன் ஒதுக்கு (1%)", rdd),
                ("p_int", "To Interest on bank loan", "வங்கிக்கடன் வட்டி", int_bl),
                ("p_np", "To Net Profit", "நிகர இலாபம்", np),
            ],
            [
                ("t_sales", "By Total Sales (Cash + Credit)", "மொத்த விற்பனை", tsales),
                ("t_cs", "By Closing stock", "இறுதிச் சரக்கிருப்பு", s2),
                ("p_gp", "By Gross Profit b/d", "மொத்த இலாபம் கீ/கொ", gp),
            ],
            tsales + s2 + gp,
        )
        bs_tbl = build_ledger_table(
            "balance_sheet", "Balance Sheet as on 31.12.2018", "இருப்பு நிலைக் குறிப்பு (31.12.2018)",
            [("b_cc", "Closing Capital (Opening + NP + Add.Cap - Drawings)", "இறுதி முதல்", close_cap), ("b_bl", "Bank loan", "வங்கிக்கடன்", bl), ("b_cr", "Sundry creditors", "பற்பல கடனீந்தோர்", cr2)],
            [("b_m", "Machinery (net)", "இயந்திரம் (நிகர)", net_mach), ("b_b", "Cash at bank", "வங்கி ரொக்கம்", b2), ("b_d", "Debtors (net)", "கடனாளிகள் (நிகர)", net_d2), ("b_s", "Closing stock", "இறுதிச் சரக்கிருப்பு", s2), ("b_br", "Bills receivable", "பெ.மா.சீட்டு", br2)],
            bs_tot,
        )
        q20_sets.append({
            "set_number": idx,
            "prompt_en": "Selvam does not keep his books under double entry system. Prepare Trading & P&L Account and Balance Sheet as on 31st December 2018.",
            "prompt_ta": "செல்வம் தன் ஏடுகளை இரட்டைப்பதிவு முறையில் பராமரிப்பதில்லை. 2018, டிசம்பர் 31 அன்று வியாபார, இலாப நட்டக் கணக்கு மற்றும் இருப்பு நிலைக் குறிப்பு தயாரிக்கவும்.",
            "given_data": {
                "tables": [{
                    "title_en": "Balances", "title_ta": "இருப்புகள்",
                    "headers_en": ["Particulars", "01.01.2018 (₹)", "31.12.2018 (₹)"],
                    "headers_ta": ["விவரம்", "01.01.2018 (₹)", "31.12.2018 (₹)"],
                    "rows": [
                        {"en": ["Machinery", fmt_inr(mach), fmt_inr(mach)], "ta": ["இயந்திரம்", fmt_inr(mach), fmt_inr(mach)]},
                        {"en": ["Cash at bank", fmt_inr(b1), fmt_inr(b2)], "ta": ["வங்கி ரொக்கம்", fmt_inr(b1), fmt_inr(b2)]},
                        {"en": ["Sundry debtors", fmt_inr(d1), fmt_inr(d2)], "ta": ["பற்பல கடனாளிகள்", fmt_inr(d1), fmt_inr(d2)]},
                        {"en": ["Stock", fmt_inr(s1), fmt_inr(s2)], "ta": ["சரக்கிருப்பு", fmt_inr(s1), fmt_inr(s2)]},
                        {"en": ["Bills receivable", fmt_inr(br1), fmt_inr(br2)], "ta": ["பெ.மா.சீட்டு", fmt_inr(br1), fmt_inr(br2)]},
                        {"en": ["Bank loan", fmt_inr(bl), fmt_inr(bl)], "ta": ["வங்கி கடன்", fmt_inr(bl), fmt_inr(bl)]},
                        {"en": ["Sundry creditors", fmt_inr(cr1), fmt_inr(cr2)], "ta": ["பற்பல கடனீந்தோர்", fmt_inr(cr1), fmt_inr(cr2)]},
                    ],
                }],
                "notes_en": [
                    f"Cash sales: ₹{fmt_inr(cash_sales)}, Credit sales: ₹{fmt_inr(csales)}, Cash purchases: ₹{fmt_inr(cash_pur)}, Credit purchases: ₹{fmt_inr(cpur)}",
                    f"Wages: ₹{fmt_inr(wages)}, Salaries: ₹{fmt_inr(sal)}, Advertisement: ₹{fmt_inr(adv)}, Interest on bank loan: ₹{fmt_inr(int_bl)}",
                    f"Drawings: ₹{fmt_inr(dr)}, Additional capital: ₹{fmt_inr(ac)}. Depreciate machinery by 10% & create 1% RDD on debtors.",
                ],
                "notes_ta": [
                    f"ரொக்க விற்பனை: ₹{fmt_inr(cash_sales)}, கடன் விற்பனை: ₹{fmt_inr(csales)}, ரொக்க கொள்முதல்: ₹{fmt_inr(cash_pur)}, கடன் கொள்முதல்: ₹{fmt_inr(cpur)}",
                    f"கூலி: ₹{fmt_inr(wages)}, சம்பளம்: ₹{fmt_inr(sal)}, விளம்பரம்: ₹{fmt_inr(adv)}, வங்கிக்கடன் வட்டி: ₹{fmt_inr(int_bl)}",
                    f"எடுப்புகள்: ₹{fmt_inr(dr)}, கூடுதல் முதல்: ₹{fmt_inr(ac)}. இயந்திரம் 10% தேய்மானம் & கடனாளிகள் மீது 1% ஐயக்கடன் ஒதுக்கு.",
                ],
            },
            "answer_tables": [soa_tbl, tpl_tbl, bs_tbl],
            "explanation_en": f"1. Opening Capital = ₹{fmt_inr(oc)}.\n2. Gross Profit = ₹{fmt_inr(gp)}.\n3. Net Profit = ₹{fmt_inr(np)}.\n4. Closing Capital = ₹{fmt_inr(close_cap)}; Balance Sheet Total = ₹{fmt_inr(bs_tot)}.",
            "explanation_ta": f"1. தொடக்க முதல் = ₹{fmt_inr(oc)}.\n2. மொத்த இலாபம் = ₹{fmt_inr(gp)}.\n3. நிகர இலாபம் = ₹{fmt_inr(np)}.\n4. இருப்பு நிலைக் குறிப்பு = ₹{fmt_inr(bs_tot)}.",
            "explanation_tanglish": f"Opening SOA-la Opening Capital = ₹{fmt_inr(oc)}. Trading GP = ₹{fmt_inr(gp)}. P&L-la 10% dep (₹{fmt_inr(dep)}) + 1% RDD (₹{fmt_inr(rdd)}) + expenses minus panna NP = ₹{fmt_inr(np)}. Balance Sheet = ₹{fmt_inr(bs_tot)}!",
        })
    questions.append({
        "question_number": 20,
        "template_type": "final_accounts_selvam",
        "title_en": "Q20. Final Accounts with Adjustments (Selvam)",
        "title_ta": "வினா 20. சரிக்கட்டுதல்களுடன் இறுதிக் கணக்குகள் (செல்வம்)",
        "sets": q20_sets,
    })

    return questions


def seed():
    conn = get_connection()
    questions = build_chapter1_data()
    try:
        with conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO chapters (number, title_en, title_ta)
                    VALUES (%s, %s, %s)
                    ON CONFLICT (number) DO UPDATE
                    SET title_en = EXCLUDED.title_en, title_ta = EXCLUDED.title_ta
                    RETURNING id;
                    """,
                    (
                        1,
                        "Accounts from Incomplete Records",
                        "முழுமை பெறா பதிவேடுகளிலிருந்து கணக்குகள்",
                    ),
                )
                chapter_id = cur.fetchone()[0]

                for q in questions:
                    cur.execute(
                        """
                        INSERT INTO questions (chapter_id, question_number, template_type, title_en, title_ta, sort_order)
                        VALUES (%s, %s, %s, %s, %s, %s)
                        ON CONFLICT (chapter_id, question_number) DO UPDATE
                        SET template_type = EXCLUDED.template_type,
                            title_en = EXCLUDED.title_en,
                            title_ta = EXCLUDED.title_ta,
                            sort_order = EXCLUDED.sort_order
                        RETURNING id;
                        """,
                        (
                            chapter_id,
                            q["question_number"],
                            q["template_type"],
                            q["title_en"],
                            q["title_ta"],
                            q["question_number"],
                        ),
                    )
                    question_id = cur.fetchone()[0]

                    for s in q["sets"]:
                        cur.execute(
                            """
                            INSERT INTO question_sets (
                                question_id, set_number, prompt_en, prompt_ta,
                                given_data, answer_tables,
                                explanation_en, explanation_ta, explanation_tanglish
                            )
                            VALUES (%s, %s, %s, %s, %s::jsonb, %s::jsonb, %s, %s, %s)
                            ON CONFLICT (question_id, set_number) DO UPDATE
                            SET prompt_en = EXCLUDED.prompt_en,
                                prompt_ta = EXCLUDED.prompt_ta,
                                given_data = EXCLUDED.given_data,
                                answer_tables = EXCLUDED.answer_tables,
                                explanation_en = EXCLUDED.explanation_en,
                                explanation_ta = EXCLUDED.explanation_ta,
                                explanation_tanglish = EXCLUDED.explanation_tanglish;
                            """,
                            (
                                question_id,
                                s["set_number"],
                                s["prompt_en"],
                                s["prompt_ta"],
                                json.dumps(s["given_data"], ensure_ascii=False),
                                json.dumps(s["answer_tables"], ensure_ascii=False),
                                s["explanation_en"],
                                s["explanation_ta"],
                                s["explanation_tanglish"],
                            ),
                        )

        print(f"Seeded Chapter 1 with {len(questions)} questions (100 sets total).")
    finally:
        conn.close()


if __name__ == "__main__":
    seed()
