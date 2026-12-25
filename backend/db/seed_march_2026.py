import json
import sys
from pathlib import Path
from dotenv import load_dotenv

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

load_dotenv(BACKEND_DIR / ".env")

from db.connection import get_connection
from db.seed_chapter1 import (
    fmt_inr,
    text_cell,
    input_cell,
    empty_cell,
    build_soa_table,
    build_ledger_table,
    make_pl_table,
    scale_val,
)


def make_mcq(
    q_num: int,
    prompt_en: str,
    prompt_ta: str,
    options: list[tuple[str, str, str]],
    correct_key: str,
    exp_en: str,
    exp_ta: str,
    exp_tanglish: str,
) -> dict:
    return {
        "question_number": q_num,
        "template_type": "mcq",
        "title_en": f"Q{q_num}. MCQ (1 Mark)",
        "title_ta": f"வினா {q_num}. பலவுள் தெரிவு (1 மதிப்பெண்)",
        "sets": [
            {
                "set_number": 1,
                "prompt_en": prompt_en,
                "prompt_ta": prompt_ta,
                "given_data": {
                    "mcq": {
                        "options": [
                            {"key": k, "en": en, "ta": ta} for k, en, ta in options
                        ],
                        "correct_key": correct_key,
                    },
                    "tables": [],
                    "notes_en": [],
                    "notes_ta": [],
                },
                "answer_tables": [],
                "explanation_en": exp_en,
                "explanation_ta": exp_ta,
                "explanation_tanglish": exp_tanglish,
            }
        ],
    }


def build_march_2026_mcqs() -> list[dict]:
    return [
        make_mcq(
            1,
            "Function key F11 is used for :",
            "F11 எனும் பயன்பாடு :",
            [
                ("a", "Accounting vouchers", "கணக்கியல் சான்றாவணங்கள்"),
                ("b", "Company configuration", "நிறுவன கட்டமைப்பு"),
                ("c", "Company features", "நிறுவனப் பண்புக்கூறுகள்"),
                ("d", "None of these", "இவைகளில் எதுவும் இல்லை"),
            ],
            "c",
            "In Tally.ERP9, F11 opens Company Features.",
            "Tally.ERP9-ல் F11 நிறுவனப் பண்புக்கூறுகளைத் (Company features) திறக்கப் பயன்படுகிறது.",
            "Tally-la F11 press panna Company Features open aagum (F12 dhaan Configuration).",
        ),
        make_mcq(
            2,
            "The amount received over and above the par value is credited to :",
            "முகமதிப்பை விட அதிகமாக பெற்ற தொகை வரவு வைக்கப்படும் கணக்கு :",
            [
                ("a", "Share capital account", "பங்கு முதல் கணக்கு"),
                ("b", "Securities premium account", "பத்திர முனைமக் கணக்கு"),
                ("c", "Forfeited shares account", "பங்கு ஒறுப்பிழப்புக் கணக்கு"),
                ("d", "Calls in advance account", "அழைப்பு முன்பணக் கணக்கு"),
            ],
            "b",
            "Amount received above face/par value of shares is credited to Securities Premium Account.",
            "முகமதிப்பை விட அதிகமாகப் பெற்ற தொகை பத்திர முனைமக் கணக்கில் வரவு வைக்கப்படும்.",
            "Face value-a vida extra vaangura amount Securities Premium A/c-la credit aagum!",
        ),
        make_mcq(
            3,
            "Incomplete records are generally maintained by :",
            "முழுமைபெறா பதிவேடுகளை பொதுவாக பராமரித்து வருவது :",
            [
                ("a", "Small sized Sole trader business", "சிறிய அளவிலான தனிஆள் வணிகம்"),
                ("b", "A Company", "நிறுமம்"),
                ("c", "Multinational enterprises", "பன்னாட்டு நிறுவனங்கள்"),
                ("d", "Government", "அரசு"),
            ],
            "a",
            "Small sized sole traders generally maintain incomplete records (single entry).",
            "சிறிய அளவிலான தனிஆள் வணிகர்கள் பொதுவாக முழுமைபெறா பதிவேடுகளைப் பராமரிக்கின்றனர்.",
            "Small sole trader business dhaan usually incomplete records (single entry) maintain pannuvanga.",
        ),
        make_mcq(
            4,
            "On Revaluation, the increase in the value of assets leads to :",
            "மறுமதிப்பீட்டில் சொத்துகளின் மதிப்பு உயர்வது :",
            [
                ("a", "Loss", "நட்டம்"),
                ("b", "Expense", "செலவு"),
                ("c", "Gain", "ஆதாயம்"),
                ("d", "None of these", "இவற்றுள் எதுவுமில்லை"),
            ],
            "c",
            "Increase in value of assets on revaluation is a Gain (credited to Revaluation A/c).",
            "மறுமதிப்பீட்டில் சொத்துகளின் மதிப்பு உயர்வது ஆதாயம் ஆகும்.",
            "Asset value increase aana adhu business-ku Gain (profit)!",
        ),
        make_mcq(
            5,
            'The term "fund" refers to :',
            "நிதி என்னும் சொல் குறிப்பிடுவது :",
            [
                ("a", "Fixed Assets", "நிலைச் சொத்துகள்"),
                ("b", "Current Liabilities", "நடப்புப் பொறுப்புகள்"),
                ("c", "Non-current Assets", "நீண்டகாலச் சொத்துகள்"),
                ("d", "Working Capital", "நடைமுறை முதல்"),
            ],
            "d",
            'In Fund Flow Analysis, "Fund" refers to Working Capital (Current Assets − Current Liabilities).',
            "நிதி என்னும் சொல் நடைமுறை முதலை (Working Capital) குறிக்கிறது.",
            "Accountancy-la 'Fund' na Working Capital (Current Assets - Current Liabilities) nu artham.",
        ),
        make_mcq(
            6,
            "Which of the following is shown in Profit and Loss appropriation account ?",
            "பின்வருவனவற்றில் எது இலாப நட்டப் பகிர்வு கணக்கில் காட்டப்படும் ?",
            [
                ("a", "Partner's salary", "கூட்டாளியின் ஊதியம்"),
                ("b", "Office expenses", "அலுவலகச் செலவுகள்"),
                ("c", "Interest on bank loan", "வங்கிக்கடன் மீதான வட்டி"),
                ("d", "Salary of staff", "பணியாளர் ஊதியம்"),
            ],
            "a",
            "Partner's salary is an appropriation of profit, shown in P&L Appropriation Account.",
            "கூட்டாளியின் ஊதியம் இலாப நட்டப் பகிர்வு கணக்கில் காட்டப்படும்.",
            "Partner's salary mattum dhaan P&L Appropriation A/c-la varum; matha ellam normal P&L A/c!",
        ),
        make_mcq(
            7,
            "Legacy is a :",
            "உயில்கொடை ஒரு :",
            [
                ("a", "Revenue receipt", "வருவாயின வரவு"),
                ("b", "Revenue expenditure", "வருவாயினச் செலவு"),
                ("c", "Capital receipt", "முதலின வரவு"),
                ("d", "Capital expenditure", "முதலினச் செலவு"),
            ],
            "c",
            "Legacy (amount received as per will) is non-recurring, so it is a Capital Receipt.",
            "உயில்கொடை என்பது முதலின வரவு (Capital receipt) ஆகும்.",
            "Legacy oru non-recurring receipt, adhanaala adhu Capital Receipt!",
        ),
        make_mcq(
            8,
            "On retirement of a partner, general reserve is transferred to the :",
            "கூட்டாளி விலகலின் போது பொதுக்காப்பு மாற்றப்படுவது :",
            [
                ("a", "Capital account of the continuing partners", "தொடரும் கூட்டாளிகளின் முதல் கணக்கிற்கு"),
                ("b", "Capital account of all the partners", "அனைத்து கூட்டாளிகளின் முதல் கணக்கிற்கு"),
                ("c", "Memorandum Revaluation account", "நினைவுக் குறிப்பு மறுமதிப்பீட்டு கணக்கிற்கு"),
                ("d", "Revaluation account", "மறுமதிப்பீட்டுக் கணக்கிற்கு"),
            ],
            "b",
            "Accumulated general reserve belongs to all partners in their old ratio, so it is transferred to Capital accounts of all the partners.",
            "பொதுக்காப்பு அனைத்து கூட்டாளிகளின் முதல் கணக்கிற்கு பழைய இலாப விகிதத்தில் மாற்றப்படும்.",
            "General Reserve pazhaya partners ellarukkum sondham, so all partners capital account-ku pogum.",
        ),
        make_mcq(
            9,
            "Wages account comes under which of the following heads ?",
            "கூலிக் கணக்கு பின்வரும் எந்த தலைப்பின் கீழ் வரும் ?",
            [
                ("a", "Indirect incomes", "மறைமுக வருமானங்கள்"),
                ("b", "Direct incomes", "நேரடி வருமானங்கள்"),
                ("c", "Indirect expenses", "மறைமுக செலவினங்கள்"),
                ("d", "Direct expenses", "நேரடி செலவினங்கள்"),
            ],
            "d",
            "Wages are directly related to production/trading, so they come under Direct expenses.",
            "கூலிக் கணக்கு நேரடி செலவினங்கள் (Direct expenses) தலைப்பின் கீழ் வரும்.",
            "Wages production-oda direct-a relate aaguradhala Direct Expenses!",
        ),
        make_mcq(
            10,
            "In the absence of an agreement, partners are entitled to :",
            "கூட்டாண்மை ஒப்பந்தம் இல்லாதபோது கூட்டாளிகள் பெறத் தகுதியுடையது :",
            [
                ("a", "Interest on loan", "கடன் மீது வட்டி"),
                ("b", "Salary", "சம்பளம்"),
                ("c", "Interest on capital", "முதல் மீது வட்டி"),
                ("d", "Commission", "கழிவு"),
            ],
            "a",
            "In the absence of a partnership deed, partners are entitled to 6% p.a. interest on loan only.",
            "ஒப்பந்தம் இல்லாதபோது கூட்டாளிகள் கடன் மீது வட்டி (ஆண்டுக்கு 6%) மட்டுமே பெற தகுதியுடையவர்.",
            "Partnership deed illana salary, commission, interest on capital kidaikadhu — Interest on Loan (6%) mattum dhaan!",
        ),
        make_mcq(
            11,
            "The mathematical expression that provides a measure of the relationship between two figures is called :",
            "ஒரு இனம் மற்றொரு இனத்தோடு பெற்றிருக்கும் தொடர்பினை கணிதவியல் முறையில் கூறுவது :",
            [
                ("a", "Model", "மாதிரி"),
                ("b", "Conclusion", "முடிவு"),
                ("c", "Decision", "தீர்மானம்"),
                ("d", "Ratio", "விகிதம்"),
            ],
            "d",
            "A Ratio expresses the mathematical relationship between two accounting figures.",
            "இரு எண்களுக்கிடையேயான கணிதத் தொடர்பு விகிதம் (Ratio) எனப்படும்.",
            "Two figures-oda mathematical relationship dhaan Ratio!",
        ),
        make_mcq(
            12,
            "If the old profit sharing ratio is more than the new profit sharing ratio of a partner, the difference is called :",
            "கூட்டாளியின் புதிய இலாபப்பகிர்வை விட பழைய இலாபப் பகிர்வு அதிகமாக இருந்தால் அவ்வேறுபாடு அழைக்கப்படுவது :",
            [
                ("a", "Sacrificing ratio", "தியாக விகிதம்"),
                ("b", "Gaining ratio", "ஆதாய விகிதம்"),
                ("c", "Capital ratio", "முதல் விகிதம்"),
                ("d", "None of these", "இவற்றுள் எதுவுமில்லை"),
            ],
            "a",
            "Sacrificing Ratio = Old Ratio − New Ratio (when old share > new share).",
            "பழைய விகிதம் − புதிய விகிதம் = தியாக விகிதம்.",
            "Old share > New share na, partner share-a vittu kodukkararu — adhu Sacrificing Ratio!",
        ),
        make_mcq(
            13,
            "Debt Equity Ratio is a measure of :",
            "புற அக பொறுப்புகள் அளவிடுவது :",
            [
                ("a", "Profitability", "இலாபம் ஈட்டும் திறன்"),
                ("b", "Short term solvency", "குறுகிய காலக் கடன் தீர்க்கும் திறன்"),
                ("c", "Efficiency", "செயல்திறன்"),
                ("d", "Long term solvency", "நீண்ட காலக் கடன் தீர்க்கும் திறன்"),
            ],
            "d",
            "Debt Equity Ratio measures the long-term financial solvency of a business.",
            "புற அக பொறுப்பு விகிதம் நீண்ட காலக் கடன் தீர்க்கும் திறனை அளவிடுகிறது.",
            "Debt Equity Ratio long-term loans-a thiruppi thara mudiyuma nu check pannum (Long term solvency).",
        ),
        make_mcq(
            14,
            "A Limited company's sales has increased from ₹ 1,00,000 to ₹ 1,25,000. How does this appear in comparative income statement ?",
            "ஒரு வரையறு நிறுமத்தின் விற்பனை ₹ 1,00,000-லிருந்து ₹ 1,25,000-க்கு அதிகரித்துள்ளது. இது ஒப்பீட்டு வருமான அறிக்கையில் எவ்வாறு தோன்றுகிறது ?",
            [
                ("a", "−120%", "−120%"),
                ("b", "+25%", "+25%"),
                ("c", "−25%", "−25%"),
                ("d", "+120%", "+120%"),
            ],
            "b",
            "Increase = ₹25,000. Percentage = (25,000 / 1,00,000) × 100 = +25%.",
            "அதிகரிப்பு = ₹25,000. சதவீதம் = (25,000 / 1,00,000) × 100 = +25%.",
            "1,00,000-la irundhu 1,25,000 aachuna +25,000 increase. (25,000 / 1,00,000) × 100 = +25%!",
        ),
        make_mcq(
            15,
            "If a share of ₹ 10 on which ₹ 8 has been paid up is forfeited, Minimum reissue price is :",
            "₹ 8 செலுத்தப்பட்ட, ₹ 10 மதிப்புள்ள பங்கு ஒறுப்பிழப்பு செய்யப்பட்டது எனில், அதன் குறைந்த அளவு மறு வெளியீட்டு விலை :",
            [
                ("a", "₹ 5 per share", "பங்கொன்று ₹ 5"),
                ("b", "₹ 10 per share", "பங்கொன்று ₹ 10"),
                ("c", "₹ 2 per share", "பங்கொன்று ₹ 2"),
                ("d", "₹ 8 per share", "பங்கொன்று ₹ 8"),
            ],
            "c",
            "Minimum reissue price = Unpaid amount = ₹10 − ₹8 = ₹2 per share.",
            "குறைந்தபட்ச மறுவெளியீட்டு விலை = செலுத்தப்படாத தொகை = ₹10 − ₹8 = ₹2.",
            "₹10 share-la ₹8 already kattiyachu. Balance ₹2 mattum dhaan minimum reissue price!",
        ),
        make_mcq(
            16,
            "The total capitalised value of a business is ₹ 1,00,000; Assets are ₹ 1,50,000 and Liabilities are ₹ 80,000. The value of Goodwill as per the capitalisation method will be :",
            "ஒரு வியாபாரத்தின் மொத்த மூலதன மதிப்பு ₹ 1,00,000; சொத்துகள் ₹ 1,50,000 மற்றும் பொறுப்புகள் ₹ 80,000. மூலதனமாக்க முறையில் நற்பெயரின் மதிப்பு :",
            [
                ("a", "₹ 1,00,000", "₹ 1,00,000"),
                ("b", "₹ 40,000", "₹ 40,000"),
                ("c", "₹ 30,000", "₹ 30,000"),
                ("d", "₹ 70,000", "₹ 70,000"),
            ],
            "c",
            "Capital Employed = Assets − Liabilities = 1,50,000 − 80,000 = ₹70,000. Goodwill = Total Capitalised Value − Capital Employed = 1,00,000 − 70,000 = ₹30,000.",
            "பயன்படுத்தப்பட்ட முதல் = 1,50,000 − 80,000 = ₹70,000. நற்பெயர் = 1,00,000 − 70,000 = ₹30,000.",
            "Net Assets = 1,50,000 - 80,000 = ₹70,000. Goodwill = 1,00,000 - 70,000 = ₹30,000!",
        ),
        make_mcq(
            17,
            "Receipts and Payments account is a :",
            "பெறுதல்கள் மற்றும் செலுத்தல்கள் கணக்கு ஒரு :",
            [
                ("a", "Personal A/c", "ஆள்சார் கணக்கு"),
                ("b", "Nominal A/c", "பெயரளவு கணக்கு"),
                ("c", "Representative Personal A/c", "பிரதிநிதித்துவ ஆள்சார் கணக்கு"),
                ("d", "Real A/c", "சொத்து கணக்கு"),
            ],
            "d",
            "Receipts and Payments Account is a summary of cash & bank transactions, so it is a Real A/c.",
            "பெறுதல்கள் மற்றும் செலுத்தல்கள் கணக்கு ஒரு சொத்து கணக்கு (Real A/c).",
            "Cash & Bank summary dhaan Receipts & Payments A/c — cash oru asset, so Real A/c!",
        ),
        make_mcq(
            18,
            "When the average profit is ₹ 45,000 and the normal profit is ₹ 35,000 super profit is :",
            "சராசரி இலாபம் ₹ 45,000 மற்றும் சாதாரண இலாபம் ₹ 35,000 ஆக இருக்கும் போது உயர் இலாபம் :",
            [
                ("a", "₹ 10,000", "₹ 10,000"),
                ("b", "₹ 25,000", "₹ 25,000"),
                ("c", "₹ 15,000", "₹ 15,000"),
                ("d", "₹ 5,000", "₹ 5,000"),
            ],
            "a",
            "Super Profit = Average Profit − Normal Profit = ₹45,000 − ₹35,000 = ₹10,000.",
            "உயர் இலாபம் = சராசரி இலாபம் − சாதாரண இலாபம் = ₹45,000 − ₹35,000 = ₹10,000.",
            "Super Profit = Average Profit (45,000) - Normal Profit (35,000) = ₹10,000!",
        ),
        make_mcq(
            19,
            "A partner retires from the partnership firm on 30th June. He is liable for all the acts of the firm up to the :",
            "கூட்டாளி ஒருவர் ஜூன் 30 அன்று கூட்டாண்மை நிறுவனத்திலிருந்து விலகுகிறார். அவர் கூட்டாண்மை நிறுவனத்தின் அனைத்து செயல்களுக்கும் பொறுப்பாவது :",
            [
                ("a", "Date of his retirement", "கூட்டாளி விலகும் நாள் வரைக்கும்"),
                ("b", "End of the current accounting period", "நடப்பு கணக்காண்டின் இறுதி வரைக்கும்"),
                ("c", "Date of his final settlement", "கூட்டாளியின் கணக்கைத் தீர்வு செய்யும் வரைக்கும்"),
                ("d", "End of the previous accounting period", "முந்தைய கணக்காண்டின் இறுதி வரைக்கும்"),
            ],
            "a",
            "A retiring partner is liable for acts of the firm up to the date of his retirement (after giving public notice).",
            "விலகும் கூட்டாளி அவர் விலகும் நாள் வரைக்கும் நிறுவனத்தின் செயல்களுக்குப் பொறுப்பாவார்.",
            "Partner retire aagura date varaikkum dhaan avaru firm acts-ku responsible!",
        ),
        make_mcq(
            20,
            "What is the amount of Capital of the Proprietor, if his Assets are ₹ 90,000 and Liabilities are ₹ 26,000 ?",
            "உரிமையாளரின் சொத்துகள் ₹ 90,000 மற்றும் பொறுப்புகள் ₹ 26,000 எனில் அவருடைய முதல்தொகை :",
            [
                ("a", "₹ 21,000", "₹ 21,000"),
                ("b", "₹ 85,000", "₹ 85,000"),
                ("c", "₹ 64,000", "₹ 64,000"),
                ("d", "₹ 1,06,000", "₹ 1,06,000"),
            ],
            "c",
            "Capital = Assets − Liabilities = ₹90,000 − ₹26,000 = ₹64,000.",
            "முதல் = சொத்துகள் − பொறுப்புகள் = ₹90,000 − ₹26,000 = ₹64,000.",
            "Capital = Assets (90,000) - Liabilities (26,000) = ₹64,000!",
        ),
    ]


def build_march_2026_problems() -> list[dict]:
    factors = [1.0, 1.2, 0.8, 1.5, 1.1]
    problems = []

    # Q22 (2m): Subscription income (2018)
    q22_sets = []
    for idx, f in enumerate(factors, start=1):
        rec = 45000 if idx == 1 else scale_val(45000, f)
        o_open, o_close = (3000, 5000) if idx == 1 else (scale_val(3000, f), scale_val(5000, f))
        a_open, a_close = (4000, 7000) if idx == 1 else (scale_val(4000, f), scale_val(7000, f))
        sub1 = rec + a_open + o_close
        sub2 = o_open + a_close
        ans = sub1 - sub2
        q22_sets.append({
            "set_number": idx,
            "prompt_en": f"Compute income from subscription for the year 2018 from the following particulars relating to a club. Subscription received during 2018: ₹{fmt_inr(rec)}.",
            "prompt_ta": f"ஒரு மன்றத்திற்குரிய பின்வரும் விவரங்களிலிருந்து 2018-ஆம் ஆண்டின் சந்தா மூலம் பெறும் வருவாயைக் கணக்கிடவும். 2018-இல் சந்தா பெற்றது: ₹{fmt_inr(rec)}.",
            "given_data": {
                "tables": [{
                    "title_en": "Subscription Details", "title_ta": "சந்தா விவரங்கள்",
                    "headers_en": ["Particulars", "1.1.2018 (₹)", "31.12.2018 (₹)"],
                    "headers_ta": ["விவரம்", "1.1.2018 (₹)", "31.12.2018 (₹)"],
                    "rows": [
                        {"en": ["Outstanding subscription", fmt_inr(o_open), fmt_inr(o_close)], "ta": ["சந்தா பெற வேண்டியது", fmt_inr(o_open), fmt_inr(o_close)]},
                        {"en": ["Subscription received in advance", fmt_inr(a_open), fmt_inr(a_close)], "ta": ["முன்கூட்டிப் பெற்ற சந்தா", fmt_inr(a_open), fmt_inr(a_close)]},
                    ],
                }],
                "notes_en": [f"Subscription received during 2018: ₹{fmt_inr(rec)}"],
                "notes_ta": [f"2018-இல் பெற்ற சந்தா: ₹{fmt_inr(rec)}"],
            },
            "answer_tables": [{
                "id": "sub_income",
                "title_en": "Income from Subscription for 2018",
                "title_ta": "2018-ஆம் ஆண்டிற்குரிய சந்தா வருமானம்",
                "columns": [
                    {"key": "p", "label_en": "Particulars", "label_ta": "விவரம்", "type": "label"},
                    {"key": "a", "label_en": "Amount (₹)", "label_ta": "தொகை (₹)", "type": "amount"},
                ],
                "rows": [
                    [text_cell("Subscription received during 2018", "2018-இல் பெற்ற சந்தா"), input_cell("rec", rec)],
                    [text_cell("Add: Received in advance in 2017 (1.1.2018)", "கூட்டுக: 2017-இல் முன்கூட்டிப் பெற்றது"), input_cell("a_open", a_open)],
                    [text_cell("Add: Outstanding for 2018 (31.12.2018)", "கூட்டுக: 2018-இல் பெற வேண்டியது"), input_cell("o_close", o_close)],
                    [text_cell("Subtotal", "கூட்டுத்தொகை"), input_cell("sub1", sub1)],
                    [text_cell("Less: Outstanding for 2017 (1.1.2018)", "கழிக்க: 2017-இல் பெற வேண்டியது"), input_cell("o_open", o_open)],
                    [text_cell("Less: Received in advance for 2019 (31.12.2018)", "கழிக்க: 2019-க்கு முன்கூட்டிப் பெற்றது"), input_cell("a_close", a_close)],
                    [text_cell("Income from subscription for 2018", "2018-ஆம் ஆண்டு சந்தா வருமானம்"), input_cell("ans", ans)],
                ],
            }],
            "explanation_en": f"Start with Subscription received (₹{fmt_inr(rec)}) + Opening Advance (₹{fmt_inr(a_open)}) + Closing Outstanding (₹{fmt_inr(o_close)}) − Opening Outstanding (₹{fmt_inr(o_open)}) − Closing Advance (₹{fmt_inr(a_close)}) = ₹{fmt_inr(ans)}.",
            "explanation_ta": f"பெற்ற சந்தா (₹{fmt_inr(rec)}) + தொடக்க முன்கூட்டிப் பெற்றது (₹{fmt_inr(a_open)}) + இறுதி பெற வேண்டியது (₹{fmt_inr(o_close)}) − தொடக்க பெற வேண்டியது (₹{fmt_inr(o_open)}) − இறுதி முன்கூட்டிப் பெற்றது (₹{fmt_inr(a_close)}) = ₹{fmt_inr(ans)}.",
            "explanation_tanglish": f"2018-ku sondhamana subscription mattum edukanum: Received ₹{fmt_inr(rec)} + Opening Advance ₹{fmt_inr(a_open)} + Closing Outstanding ₹{fmt_inr(o_close)} − Opening Outstanding ₹{fmt_inr(o_open)} − Closing Advance ₹{fmt_inr(a_close)} = ₹{fmt_inr(ans)}!",
        })
    problems.append({
        "question_number": 22,
        "template_type": "subscription_income",
        "title_en": "Q22. Income from Subscription (2 Marks)",
        "title_ta": "வினா 22. சந்தா வருமானம் (2 மதிப்பெண்)",
        "sets": q22_sets,
    })

    # Q26 (2m): Reserve fund transfer on A's retirement (5:3:2)
    q26_sets = []
    for idx, f in enumerate(factors, start=1):
        res = 100000 if idx == 1 else scale_val(100000, f)
        a_sh = int(res * 5 // 10)
        b_sh = int(res * 3 // 10)
        c_sh = res - a_sh - b_sh
        q26_sets.append({
            "set_number": idx,
            "prompt_en": f"A, B and C are partners sharing profits and losses in the ratio of 5:3:2. On 31.3.2019, A retired. Books showed a reserve fund of ₹{fmt_inr(res)}. Pass journal entry to transfer the reserve fund.",
            "prompt_ta": f"A, B மற்றும் C 5:3:2 என்ற விகிதத்தில் இலாப நட்டம் பகிர்ந்தனர். 31.3.2019 அன்று A விலகினார். காப்பு நிதி ₹{fmt_inr(res)} மாற்ற குறிப்பேட்டுப் பதிவு தருக.",
            "given_data": {"tables": [], "notes_en": [f"Ratio = 5 : 3 : 2", f"Reserve Fund = ₹{fmt_inr(res)}"], "notes_ta": [f"விகிதம் = 5 : 3 : 2", f"காப்பு நிதி = ₹{fmt_inr(res)}"]},
            "answer_tables": [{
                "id": "journal",
                "title_en": "Journal Entry", "title_ta": "குறிப்பேட்டுப் பதிவு",
                "columns": [
                    {"key": "p", "label_en": "Particulars", "label_ta": "விவரம்", "type": "label"},
                    {"key": "dr", "label_en": "Debit (₹)", "label_ta": "பற்று (₹)", "type": "amount"},
                    {"key": "cr", "label_en": "Credit (₹)", "label_ta": "வரவு (₹)", "type": "amount"},
                ],
                "rows": [
                    [text_cell("Reserve Fund A/c Dr.", "காப்பு நிதி க/கு ப"), input_cell("dr_res", res), empty_cell()],
                    [text_cell("To A's Capital A/c (5/10)", "A முதல் க/கு (5/10)"), empty_cell(), input_cell("cr_a", a_sh)],
                    [text_cell("To B's Capital A/c (3/10)", "B முதல் க/கு (3/10)"), empty_cell(), input_cell("cr_b", b_sh)],
                    [text_cell("To C's Capital A/c (2/10)", "C முதல் க/கு (2/10)"), empty_cell(), input_cell("cr_c", c_sh)],
                ],
            }],
            "explanation_en": f"Distribute ₹{fmt_inr(res)} in 5:3:2 → A = ₹{fmt_inr(a_sh)}, B = ₹{fmt_inr(b_sh)}, C = ₹{fmt_inr(c_sh)}.",
            "explanation_ta": f"₹{fmt_inr(res)}-ஐ 5:3:2 விகிதத்தில் பிரித்தால்: A = ₹{fmt_inr(a_sh)}, B = ₹{fmt_inr(b_sh)}, C = ₹{fmt_inr(c_sh)}.",
            "explanation_tanglish": f"Reserve Fund ₹{fmt_inr(res)}-a 5:3:2 ratio-la piricha: A = ₹{fmt_inr(a_sh)}, B = ₹{fmt_inr(b_sh)}, C = ₹{fmt_inr(c_sh)}!",
        })
    problems.append({
        "question_number": 26,
        "template_type": "journal_reserve",
        "title_en": "Q26. Transfer of Reserve Fund (2 Marks)",
        "title_ta": "வினா 26. காப்பு நிதி மாற்றம் (2 மதிப்பெண்)",
        "sets": q26_sets,
    })

    # Q28 (2m): Comparative Income Statement of Arul Ltd.
    q28_sets = []
    for idx, f in enumerate(factors, start=1):
        rev1, rev2 = (50000, 60000) if idx == 1 else (scale_val(50000, f), scale_val(60000, f))
        oth1, oth2 = (10000, 30000) if idx == 1 else (scale_val(10000, f), scale_val(30000, f))
        exp1, exp2 = (40000, 50000) if idx == 1 else (scale_val(40000, f), scale_val(50000, f))
        tot1, tot2 = rev1 + oth1, rev2 + oth2
        p1, p2 = tot1 - exp1, tot2 - exp2
        d_rev, d_oth, d_tot, d_exp, d_p = rev2 - rev1, oth2 - oth1, tot2 - tot1, exp2 - exp1, p2 - p1
        pct_rev = round(d_rev * 100 / rev1)
        pct_oth = round(d_oth * 100 / oth1)
        pct_tot = round(d_tot * 100 / tot1)
        pct_exp = round(d_exp * 100 / exp1)
        pct_p = round(d_p * 100 / p1)
        q28_sets.append({
            "set_number": idx,
            "prompt_en": "From the following particulars, prepare comparative income statement of Arul Ltd.",
            "prompt_ta": "அருள் நிறுமத்தின் பின்வரும் தகவல்களிலிருந்து ஒப்பீட்டு வருமான அறிக்கையைத் தயாரிக்கவும்.",
            "given_data": {
                "tables": [{
                    "title_en": "Particulars", "title_ta": "விவரம்",
                    "headers_en": ["Particulars", "2015-16 (₹)", "2016-17 (₹)"],
                    "headers_ta": ["விவரம்", "2015-16 (₹)", "2016-17 (₹)"],
                    "rows": [
                        {"en": ["Revenue from operations", fmt_inr(rev1), fmt_inr(rev2)], "ta": ["விற்பனை மூலம் பெற்ற வருவாய்", fmt_inr(rev1), fmt_inr(rev2)]},
                        {"en": ["Other income", fmt_inr(oth1), fmt_inr(oth2)], "ta": ["இதர வருமானம்", fmt_inr(oth1), fmt_inr(oth2)]},
                        {"en": ["Expenses", fmt_inr(exp1), fmt_inr(exp2)], "ta": ["செலவுகள்", fmt_inr(exp1), fmt_inr(exp2)]},
                    ],
                }],
                "notes_en": [], "notes_ta": [],
            },
            "answer_tables": [{
                "id": "comp_inc",
                "title_en": "Comparative Income Statement of Arul Ltd.",
                "title_ta": "அருள் நிறுமத்தின் ஒப்பீட்டு வருமான அறிக்கை",
                "columns": [
                    {"key": "p", "label_en": "Particulars", "label_ta": "விவரம்", "type": "label"},
                    {"key": "abs", "label_en": "Absolute Change (₹)", "label_ta": "தொகையின் கூடுதல் (₹)", "type": "amount"},
                    {"key": "pct", "label_en": "% Change", "label_ta": "சதவீத மாற்றம் (%)", "type": "amount"},
                ],
                "rows": [
                    [text_cell("Revenue from operations", "விற்பனை வருவாய்"), input_cell("d_rev", d_rev), input_cell("pct_rev", pct_rev)],
                    [text_cell("Add: Other income", "கூட்டுக: இதர வருமானம்"), input_cell("d_oth", d_oth), input_cell("pct_oth", pct_oth)],
                    [text_cell("Total Revenue", "மொத்த வருமானம்"), input_cell("d_tot", d_tot), input_cell("pct_tot", pct_tot)],
                    [text_cell("Less: Expenses", "கழிக்க: செலவுகள்"), input_cell("d_exp", d_exp), input_cell("pct_exp", pct_exp)],
                    [text_cell("Profit before tax", "வரிக்கு முன்னர் உள்ள இலாபம்"), input_cell("d_p", d_p), input_cell("pct_p", pct_p)],
                ],
            }],
            "explanation_en": f"Absolute Change = Year 2 − Year 1. Percentage = (Absolute Change / Year 1) × 100. Profit rose by ₹{fmt_inr(d_p)} (+{pct_p}%).",
            "explanation_ta": f"தொகை மாற்றம் = ஆண்டு 2 − ஆண்டு 1. சதவீதம் = (மாற்றம் / ஆண்டு 1) × 100. இலாப மாற்றம் = ₹{fmt_inr(d_p)} (+{pct_p}%).",
            "explanation_tanglish": f"Change = 2016-17 minus 2015-16. % = (Change / 2015-16) × 100. Profit ₹{fmt_inr(p1)}-la irundhu ₹{fmt_inr(p2)} aachuna +{pct_p}%!",
        })
    problems.append({
        "question_number": 28,
        "template_type": "comparative_income",
        "title_en": "Q28. Comparative Income Statement (2 Marks)",
        "title_ta": "வினா 28. ஒப்பீட்டு வருமான அறிக்கை (2 மதிப்பெண்)",
        "sets": q28_sets,
    })

    # Q31 (3m): Thomas Statement of Affairs (same as Ch1 Q6!)
    q31_sets = []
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
            "soa", "Statement of Affairs of Thomas as on 31.03.2019", "தாமஸ் 2019, மார்ச் 31 நிலையறிக்கை",
            [("Sundry creditors", "பற்பல கடனீந்தோர்", cred), ("Bills payable", "செலுத்தற்குரிய மாற்றுச்சீட்டு", bp)],
            [("Furniture", "அறைகலன்", furn), ("Land and building", "நிலம் மற்றும் கட்டடம்", lb), ("Sundry debtors", "பற்பல கடனாளிகள்", debt), ("Cash in hand", "கைரொக்கம்", cash), ("Bills receivable", "பெறுதற்குரிய மாற்றுச்சீட்டு", br), ("Stock", "சரக்கிருப்பு", stock)],
            "soa_cap", cap,
        )
        q31_sets.append({
            "set_number": idx,
            "prompt_en": "Prepare a Statement of Affairs of Thomas as on 31st March 2019 and calculate capital.",
            "prompt_ta": "2019, மார்ச் 31 அன்று தாமஸ் என்பவரின் நிலையறிக்கை தயாரித்து முதல் கண்டறியவும்.",
            "given_data": {
                "tables": [{
                    "title_en": "Balances", "title_ta": "இருப்புகள்",
                    "headers_en": ["Particulars", "Amount (₹)"], "headers_ta": ["விவரம்", "தொகை (₹)"],
                    "rows": [
                        {"en": ["Sundry creditors", fmt_inr(cred)], "ta": ["பற்பல கடனீந்தோர்", fmt_inr(cred)]},
                        {"en": ["Furniture", fmt_inr(furn)], "ta": ["அறைகலன்", fmt_inr(furn)]},
                        {"en": ["Land and building", fmt_inr(lb)], "ta": ["நிலம் & கட்டடம்", fmt_inr(lb)]},
                        {"en": ["Sundry debtors", fmt_inr(debt)], "ta": ["பற்பல கடனாளிகள்", fmt_inr(debt)]},
                        {"en": ["Bills payable", fmt_inr(bp)], "ta": ["செ.மா.சீட்டு", fmt_inr(bp)]},
                        {"en": ["Cash in hand", fmt_inr(cash)], "ta": ["கைரொக்கம்", fmt_inr(cash)]},
                        {"en": ["Bills receivable", fmt_inr(br)], "ta": ["பெ.மா.சீட்டு", fmt_inr(br)]},
                        {"en": ["Stock", fmt_inr(stock)], "ta": ["சரக்கிருப்பு", fmt_inr(stock)]},
                    ],
                }],
                "notes_en": [], "notes_ta": [],
            },
            "answer_tables": [soa],
            "explanation_en": f"Total Assets = ₹{fmt_inr(tot_a)}; Liabilities = ₹{fmt_inr(cred + bp)}; Capital = ₹{fmt_inr(cap)}.",
            "explanation_ta": f"சொத்துகள் = ₹{fmt_inr(tot_a)}; பொறுப்புகள் = ₹{fmt_inr(cred + bp)}; முதல் = ₹{fmt_inr(cap)}.",
            "explanation_tanglish": f"Assets total ₹{fmt_inr(tot_a)} la irundhu Liabilities ₹{fmt_inr(cred + bp)} minus panna Capital = ₹{fmt_inr(cap)}!",
        })
    problems.append({
        "question_number": 31,
        "template_type": "statement_of_affairs",
        "title_en": "Q31. Statement of Affairs (3 Marks)",
        "title_ta": "வினா 31. நிலையறிக்கை (3 மதிப்பெண்)",
        "sets": q31_sets,
    })

    # Q32 (3m): Club Subscription in Final Accounts (200 members × 400 = 80,000)
    q32_sets = []
    for idx, f in enumerate(factors, start=1):
        members = 200 if idx == 1 else int(round(200 * f))
        fee = 400
        total_due = members * fee
        rec_1718 = 50000 if idx == 1 else scale_val(50000, f)
        os_1718 = total_due - rec_1718
        rec_1617 = 10000 if idx == 1 else scale_val(10000, f)
        rec_1819 = 5000 if idx == 1 else scale_val(5000, f)
        os_1617 = 2000 if idx == 1 else scale_val(2000, f)
        tot_os = os_1617 + os_1718
        q32_sets.append({
            "set_number": idx,
            "prompt_en": f"How will subscriptions appear in the Final Accounts of a Club for the year ending 31st March 2018? There are {members} members each paying ₹{fee} p.a. Subscription still outstanding for 2016-17 is ₹{fmt_inr(os_1617)}.",
            "prompt_ta": f"2018 மார்ச் 31-ஆம் நாளோடு முடிவடையும் ஆண்டின் இறுதிக் கணக்குகளில் சந்தா எவ்வாறு தோன்றும்? {members} உறுப்பினர்கள் தலா ₹{fee} செலுத்துகின்றனர். 2016-17-இல் இன்னும் பெற வேண்டிய சந்தா ₹{fmt_inr(os_1617)}.",
            "given_data": {
                "tables": [{
                    "title_en": "Receipts (Subscription)", "title_ta": "பெறுதல்கள் (சந்தா)",
                    "headers_en": ["Year", "Amount (₹)"], "headers_ta": ["ஆண்டு", "தொகை (₹)"],
                    "rows": [
                        {"en": ["2016-2017", fmt_inr(rec_1617)], "ta": ["2016-2017", fmt_inr(rec_1617)]},
                        {"en": ["2017-2018", fmt_inr(rec_1718)], "ta": ["2017-2018", fmt_inr(rec_1718)]},
                        {"en": ["2018-2019", fmt_inr(rec_1819)], "ta": ["2018-2019", fmt_inr(rec_1819)]},
                    ],
                }],
                "notes_en": [f"{members} members × ₹{fee} = ₹{fmt_inr(total_due)}", f"2016-17 still outstanding: ₹{fmt_inr(os_1617)}"],
                "notes_ta": [f"{members} உறுப்பினர்கள் × ₹{fee} = ₹{fmt_inr(total_due)}", f"2016-17 இன்னும் பெற வேண்டியது: ₹{fmt_inr(os_1617)}"],
            },
            "answer_tables": [
                {
                    "id": "ie",
                    "title_en": "Income & Expenditure A/c (Income side)",
                    "title_ta": "வருவாய் மற்றும் செலவினக் கணக்கு (வருமானம்)",
                    "columns": [
                        {"key": "p", "label_en": "Income", "label_ta": "வருமானம்", "type": "label"},
                        {"key": "a", "label_en": "Amount (₹)", "label_ta": "தொகை (₹)", "type": "amount"},
                    ],
                    "rows": [
                        [text_cell("Subscription received (2017-18)", "சந்தா பெற்றது (2017-18)"), input_cell("rec_1718", rec_1718)],
                        [text_cell("Add: Outstanding (2017-18)", "கூட்டுக: பெற வேண்டியது (2017-18)"), input_cell("os_1718", os_1718)],
                        [text_cell("Total Subscription Income", "மொத்த சந்தா வருமானம்"), input_cell("tot_inc", total_due)],
                    ],
                },
                {
                    "id": "bs",
                    "title_en": "Balance Sheet as on 31.03.2018",
                    "title_ta": "இருப்பு நிலைக் குறிப்பு (31.03.2018)",
                    "columns": [
                        {"key": "l", "label_en": "Liabilities", "label_ta": "பொறுப்புகள்", "type": "label"},
                        {"key": "la", "label_en": "Amount (₹)", "label_ta": "தொகை (₹)", "type": "amount"},
                        {"key": "a", "label_en": "Assets", "label_ta": "சொத்துகள்", "type": "label"},
                        {"key": "aa", "label_en": "Amount (₹)", "label_ta": "தொகை (₹)", "type": "amount"},
                    ],
                    "rows": [
                        [text_cell("Subscription received in advance (2018-19)", "முன்கூட்டிப் பெற்ற சந்தா (2018-19)"), input_cell("adv_1819", rec_1819), text_cell("Outstanding (2016-17)", "பெற வேண்டிய சந்தா (2016-17)"), input_cell("os_1617", os_1617)],
                        [empty_cell(), empty_cell(), text_cell("Outstanding (2017-18)", "பெற வேண்டிய சந்தா (2017-18)"), input_cell("os_1718_bs", os_1718)],
                        [empty_cell(), empty_cell(), text_cell("Total Outstanding", "மொத்த பெற வேண்டியது"), input_cell("tot_os", tot_os)],
                    ],
                },
            ],
            "explanation_en": f"Total due for 2017-18 = {members} × ₹{fee} = ₹{fmt_inr(total_due)}. Received = ₹{fmt_inr(rec_1718)}, so Outstanding for 2017-18 = ₹{fmt_inr(os_1718)}. Advance (2018-19) ₹{fmt_inr(rec_1819)} goes to Liabilities.",
            "explanation_ta": f"2017-18 மொத்த சந்தா = ₹{fmt_inr(total_due)}. பெற்றது ₹{fmt_inr(rec_1718)}, எனவே பெற வேண்டியது ₹{fmt_inr(os_1718)}.",
            "explanation_tanglish": f"Total income = {members} × {fee} = ₹{fmt_inr(total_due)}. Adhula ₹{fmt_inr(rec_1718)} vandhuruchu, balance ₹{fmt_inr(os_1718)} Outstanding-a Assets-la podunga!",
        })
    problems.append({
        "question_number": 32,
        "template_type": "club_subscription",
        "title_en": "Q32. Club Subscription in Final Accounts (3 Marks)",
        "title_ta": "வினா 32. மன்ற சந்தா இறுதிக் கணக்கு (3 மதிப்பெண்)",
        "sets": q32_sets,
    })

    # Q33 (3m): Interest on Drawings (Sumathi)
    q33_sets = []
    for idx, f in enumerate(factors, start=1):
        pm = 5000 if idx == 1 else scale_val(5000, f)
        tot_d = pm * 12
        beg = int(round(tot_d * 0.04 * 6.5 / 12))
        mid = int(round(tot_d * 0.04 * 6 / 12))
        q33_sets.append({
            "set_number": idx,
            "prompt_en": f"Sumathi withdraws ₹{fmt_inr(pm)} p.m. regularly. Interest on Drawings is charged @ 4% p.a. Calculate interest if she draws (i) at the beginning of every month, (ii) in the middle of every month.",
            "prompt_ta": f"சுமதி ஒவ்வொரு மாதமும் ₹{fmt_inr(pm)} எடுத்துக் கொள்கிறார். வட்டி ஆண்டுக்கு 4%. (i) மாதத் தொடக்கத்தில், (ii) மாத இடையில் எடுத்தால் வட்டி காண்க.",
            "given_data": {"tables": [], "notes_en": [f"Monthly drawings = ₹{fmt_inr(pm)}", "Rate = 4% p.a."], "notes_ta": [f"மாத எடுப்பு = ₹{fmt_inr(pm)}", "வட்டி வீதம் = 4%"]},
            "answer_tables": [{
                "id": "int_drawings",
                "title_en": "Interest on Drawings", "title_ta": "எடுப்புகள் மீது வட்டி",
                "columns": [
                    {"key": "p", "label_en": "Particulars", "label_ta": "விவரம்", "type": "label"},
                    {"key": "a", "label_en": "Amount (₹)", "label_ta": "தொகை (₹)", "type": "amount"},
                ],
                "rows": [
                    [text_cell("Total Drawings (× 12 months)", "மொத்த எடுப்புத் தொகை (× 12)"), input_cell("tot_d", tot_d)],
                    [text_cell("(i) Beginning of every month (6.5 / 12)", "(i) மாதத் தொடக்கத்தில் (6.5 / 12)"), input_cell("beg", beg)],
                    [text_cell("(ii) Middle of every month (6 / 12)", "(ii) மாத இடையில் (6 / 12)"), input_cell("mid", mid)],
                ],
            }],
            "explanation_en": f"Total Drawings = ₹{fmt_inr(pm)} × 12 = ₹{fmt_inr(tot_d)}. (i) ₹{fmt_inr(tot_d)} × 4% × 6.5/12 = ₹{fmt_inr(beg)}. (ii) ₹{fmt_inr(tot_d)} × 4% × 6/12 = ₹{fmt_inr(mid)}.",
            "explanation_ta": f"மொத்த எடுப்பு = ₹{fmt_inr(tot_d)}. (i) 6.5/12 = ₹{fmt_inr(beg)}. (ii) 6/12 = ₹{fmt_inr(mid)}.",
            "explanation_tanglish": f"Total = {fmt_inr(pm)} × 12 = ₹{fmt_inr(tot_d)}. Beginning-na 6.5/12 (₹{fmt_inr(beg)}), Middle-na 6/12 (₹{fmt_inr(mid)})!",
        })
    problems.append({
        "question_number": 33,
        "template_type": "interest_drawings",
        "title_en": "Q33. Interest on Drawings (3 Marks)",
        "title_ta": "வினா 33. எடுப்புகள் மீது வட்டி (3 மதிப்பெண்)",
        "sets": q33_sets,
    })

    # Q34 (3m): Goodwill under Annuity Method
    q34_sets = []
    for idx, f in enumerate(factors, start=1):
        avg_p = 24000 if idx == 1 else scale_val(24000, f)
        norm_p = 14000 if idx == 1 else scale_val(14000, f)
        sp = avg_p - norm_p
        gw = int(round(sp * 3.352))
        q34_sets.append({
            "set_number": idx,
            "prompt_en": f"Calculate the value of Goodwill under Annuity method: Average profit ₹{fmt_inr(avg_p)}, Normal profit ₹{fmt_inr(norm_p)}, Normal rate 15%, Years 5. Present value of ₹1 for 5 years at 15% = ₹3.352.",
            "prompt_ta": f"ஆண்டுத்தொகை முறையில் நற்பெயர் காண்க: சராசரி இலாபம் ₹{fmt_inr(avg_p)}, சாதாரண இலாபம் ₹{fmt_inr(norm_p)}, தற்போதைய ஆண்டுத்தொகை மதிப்பு ₹3.352.",
            "given_data": {"tables": [], "notes_en": [f"Average profit = ₹{fmt_inr(avg_p)}", f"Normal profit = ₹{fmt_inr(norm_p)}", "Annuity factor = 3.352"], "notes_ta": [f"சராசரி இலாபம் = ₹{fmt_inr(avg_p)}", f"சாதாரண இலாபம் = ₹{fmt_inr(norm_p)}", "ஆண்டுத்தொகை மதிப்பு = 3.352"]},
            "answer_tables": [{
                "id": "goodwill",
                "title_en": "Valuation of Goodwill (Annuity Method)", "title_ta": "நற்பெயர் மதிப்பீடு",
                "columns": [
                    {"key": "p", "label_en": "Particulars", "label_ta": "விவரம்", "type": "label"},
                    {"key": "a", "label_en": "Amount (₹)", "label_ta": "தொகை (₹)", "type": "amount"},
                ],
                "rows": [
                    [text_cell("Super Profit (Average − Normal)", "உயர் இலாபம் (சராசரி − சாதாரண)"), input_cell("sp", sp)],
                    [text_cell("Goodwill (Super Profit × 3.352)", "நற்பெயர் (உயர் இலாபம் × 3.352)"), input_cell("gw", gw)],
                ],
            }],
            "explanation_en": f"Super Profit = ₹{fmt_inr(avg_p)} − ₹{fmt_inr(norm_p)} = ₹{fmt_inr(sp)}. Goodwill = ₹{fmt_inr(sp)} × 3.352 = ₹{fmt_inr(gw)}.",
            "explanation_ta": f"உயர் இலாபம் = ₹{fmt_inr(sp)}. நற்பெயர் = ₹{fmt_inr(sp)} × 3.352 = ₹{fmt_inr(gw)}.",
            "explanation_tanglish": f"Super Profit = {fmt_inr(avg_p)} - {fmt_inr(norm_p)} = ₹{fmt_inr(sp)}. Adha 3.352-oda multiply panna Goodwill = ₹{fmt_inr(gw)}!",
        })
    problems.append({
        "question_number": 34,
        "template_type": "goodwill_annuity",
        "title_en": "Q34. Goodwill under Annuity Method (3 Marks)",
        "title_ta": "வினா 34. ஆண்டுத்தொகை நற்பெயர் (3 மதிப்பெண்)",
        "sets": q34_sets,
    })

    # Q36 (3m): Kavin's Retirement Journal Entries
    q36_sets = []
    for idx, f in enumerate(factors, start=1):
        due = 150000 if idx == 1 else scale_val(150000, f)
        paid = 100000 if idx == 1 else scale_val(100000, f)
        bal = due - paid
        q36_sets.append({
            "set_number": idx,
            "prompt_en": f"Kavin retires on 31st Dec 2018 with a capital credit balance of ₹{fmt_inr(due)}. Pass journal entries if (i) paid immediately by cheque, (ii) not paid immediately, (iii) ₹{fmt_inr(paid)} paid by cheque and balance in future.",
            "prompt_ta": f"கவின் 2018 டிசம்பர் 31 அன்று விலகும்போது முதல் க/கு ₹{fmt_inr(due)} வரவிருப்பு காட்டியது. (i) உடனே காசோலை, (ii) செலுத்தப்படவில்லை, (iii) ₹{fmt_inr(paid)} காசோலை மற்றும் மீதி கடன் எனில் குறிப்பேட்டுப் பதிவு தருக.",
            "given_data": {"tables": [], "notes_en": [f"Kavin's Capital due = ₹{fmt_inr(due)}", f"Part cheque in (iii) = ₹{fmt_inr(paid)}"], "notes_ta": [f"கவின் முதல் = ₹{fmt_inr(due)}", f"(iii)-இல் காசோலை = ₹{fmt_inr(paid)}"]},
            "answer_tables": [{
                "id": "journal_kavin",
                "title_en": "Journal Entries", "title_ta": "குறிப்பேட்டுப் பதிவுகள்",
                "columns": [
                    {"key": "p", "label_en": "Particulars", "label_ta": "விவரம்", "type": "label"},
                    {"key": "dr", "label_en": "Debit (₹)", "label_ta": "பற்று (₹)", "type": "amount"},
                    {"key": "cr", "label_en": "Credit (₹)", "label_ta": "வரவு (₹)", "type": "amount"},
                ],
                "rows": [
                    [text_cell("(i) Kavin's Capital A/c Dr.", "(i) கவின் முதல் க/கு ப"), input_cell("j1_dr", due), empty_cell()],
                    [text_cell("    To Bank A/c", "    வங்கி க/கு"), empty_cell(), input_cell("j1_cr", due)],
                    [text_cell("(ii) Kavin's Capital A/c Dr.", "(ii) கவின் முதல் க/கு ப"), input_cell("j2_dr", due), empty_cell()],
                    [text_cell("    To Kavin's Loan A/c", "    கவின் கடன் க/கு"), empty_cell(), input_cell("j2_cr", due)],
                    [text_cell("(iii) Kavin's Capital A/c Dr.", "(iii) கவின் முதல் க/கு ப"), input_cell("j3_dr", due), empty_cell()],
                    [text_cell("    To Bank A/c", "    வங்கி க/கு"), empty_cell(), input_cell("j3_cr1", paid)],
                    [text_cell("    To Kavin's Loan A/c", "    கவின் கடன் க/கு"), empty_cell(), input_cell("j3_cr2", bal)],
                ],
            }],
            "explanation_en": f"(i) Full ₹{fmt_inr(due)} to Bank A/c. (ii) Full ₹{fmt_inr(due)} to Kavin's Loan A/c. (iii) ₹{fmt_inr(paid)} to Bank A/c and ₹{fmt_inr(bal)} to Kavin's Loan A/c.",
            "explanation_ta": f"(i) முழுதும் வங்கி க/கு ₹{fmt_inr(due)}. (ii) கவின் கடன் க/கு ₹{fmt_inr(due)}. (iii) வங்கி ₹{fmt_inr(paid)} & கடன் ₹{fmt_inr(bal)}.",
            "explanation_tanglish": f"(i) Full cheque na Bank A/c ₹{fmt_inr(due)}. (ii) Later na Loan A/c ₹{fmt_inr(due)}. (iii) Part cheque ₹{fmt_inr(paid)} Bank-kum balance ₹{fmt_inr(bal)} Loan-kum pogum!",
        })
    problems.append({
        "question_number": 36,
        "template_type": "journal_retirement",
        "title_en": "Q36. Retirement Settlement Journal Entries (3 Marks)",
        "title_ta": "வினா 36. கூட்டாளி விலகல் குறிப்பேடு (3 மதிப்பெண்)",
        "sets": q36_sets,
    })

    # Q39 (3m): Capital Gearing Ratio
    q39_sets = []
    for idx, f in enumerate(factors, start=1):
        eq = 400000 if idx == 1 else scale_val(400000, f)
        pref = 100000 if idx == 1 else scale_val(100000, f)
        gr = 250000 if idx == 1 else scale_val(250000, f)
        surp = 150000 if idx == 1 else scale_val(150000, f)
        deb = 300000 if idx == 1 else scale_val(300000, f)
        fixed_funds = pref + deb
        eq_funds = eq + gr + surp
        q39_sets.append({
            "set_number": idx,
            "prompt_en": "From the following Balance Sheet extract as on 31.03.2018, calculate Capital Gearing Ratio.",
            "prompt_ta": "பின்வரும் இருப்புநிலைக் குறிப்பிலிருந்து முதல் உந்துதிறன் விகிதத்தைக் கணக்கிடவும்.",
            "given_data": {
                "tables": [{
                    "title_en": "Equity & Liabilities", "title_ta": "பங்கு மூலதனம் மற்றும் பொறுப்புகள்",
                    "headers_en": ["Particulars", "Amount (₹)"], "headers_ta": ["விவரம்", "தொகை (₹)"],
                    "rows": [
                        {"en": ["Equity share capital", fmt_inr(eq)], "ta": ["நேர்மைப்பங்கு முதல்", fmt_inr(eq)]},
                        {"en": ["5% Preference share capital", fmt_inr(pref)], "ta": ["5% முன்னுரிமைப்பங்கு முதல்", fmt_inr(pref)]},
                        {"en": ["General Reserve", fmt_inr(gr)], "ta": ["பொதுக்காப்பு", fmt_inr(gr)]},
                        {"en": ["Surplus", fmt_inr(surp)], "ta": ["மிகுதி", fmt_inr(surp)]},
                        {"en": ["6% Debentures", fmt_inr(deb)], "ta": ["6% கடனீட்டுப் பத்திரங்கள்", fmt_inr(deb)]},
                    ],
                }],
                "notes_en": [], "notes_ta": [],
            },
            "answer_tables": [{
                "id": "gearing",
                "title_en": "Capital Gearing Ratio", "title_ta": "முதல் உந்துதிறன் விகிதம்",
                "columns": [
                    {"key": "p", "label_en": "Particulars", "label_ta": "விவரம்", "type": "label"},
                    {"key": "a", "label_en": "Amount (₹)", "label_ta": "தொகை (₹)", "type": "amount"},
                ],
                "rows": [
                    [text_cell("Funds bearing fixed interest/dividend (Pref + Deb)", "நிலையான வட்டி/பங்காதாயம் ஈட்டுகின்ற நிதிகள்"), input_cell("fixed", fixed_funds)],
                    [text_cell("Equity Shareholders' Funds (Equity + Reserves + Surplus)", "நேர்மை பங்குதாரர் நிதி"), input_cell("eq_funds", eq_funds)],
                ],
            }],
            "explanation_en": f"Fixed-return funds = ₹{fmt_inr(pref)} + ₹{fmt_inr(deb)} = ₹{fmt_inr(fixed_funds)}. Equity funds = ₹{fmt_inr(eq)} + ₹{fmt_inr(gr)} + ₹{fmt_inr(surp)} = ₹{fmt_inr(eq_funds)}. Ratio = {fixed_funds / eq_funds:.2f} : 1 (0.5 : 1).",
            "explanation_ta": f"நிலையான வட்டி/பங்காதாய நிதி = ₹{fmt_inr(fixed_funds)}. நேர்மைப் பங்குதாரர் நிதி = ₹{fmt_inr(eq_funds)}. விகிதம் = 0.5 : 1.",
            "explanation_tanglish": f"Pref + Debentures = ₹{fmt_inr(fixed_funds)}. Equity + Reserve + Surplus = ₹{fmt_inr(eq_funds)}. Divide panna 0.5 : 1 varum!",
        })
    problems.append({
        "question_number": 39,
        "template_type": "capital_gearing",
        "title_en": "Q39. Capital Gearing Ratio (3 Marks)",
        "title_ta": "வினா 39. முதல் உந்துதிறன் விகிதம் (3 மதிப்பெண்)",
        "sets": q39_sets,
    })

    # Q41(a) (5m): Ambiga (same numbers as Anand Q9!)
    q41_sets = []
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
        t1 = build_soa_table("open_soa", "Opening Statement of Affairs (31.03.2017)", "தொடக்க நிலையறிக்கை (31.03.2017)", [("Sundry creditors", "பற்பல கடனீந்தோர்", cr1)], [("Cash at bank", "வங்கி ரொக்கம்", b_dr), ("Cash in hand", "கைரொக்கம்", c1), ("Stock", "சரக்கிருப்பு", s1), ("Debtors", "கடனாளிகள்", d1), ("Plant & machinery", "பொறி & இயந்திரம்", pm1), ("Land & buildings", "நிலம் & கட்டடங்கள்", lb1)], "open_cap", oc)
        t2 = build_soa_table("close_soa", "Closing Statement of Affairs (31.03.2018)", "இறுதி நிலையறிக்கை (31.03.2018)", [("Bank overdraft", "வங்கி மேல்வரைப்பற்று", b_od), ("Sundry creditors", "பற்பல கடனீந்தோர்", cr2)], [("Cash in hand", "கைரொக்கம்", c2), ("Stock", "சரக்கிருப்பு", s2), ("Debtors (net after 5% RDD)", "கடனாளிகள் (5% ஒதுக்கு நீக்கி)", net_d2), ("Plant & machinery (net after 10% dep)", "பொறி & இயந்திரம் (10% தேய்மானம் நீக்கி)", net_pm2), ("Land & buildings", "நிலம் & கட்டடங்கள்", lb2)], "close_cap", cc)
        t3 = make_pl_table("pl", "Statement of Profit or Loss (31.03.2018)", "இலாப நட்ட அறிக்கை (31.03.2018)", cc, dr, ac, oc)
        q41_sets.append({
            "set_number": idx,
            "prompt_en": "Ambiga does not keep her books under double entry system. Find the Profit or Loss made by her for the year ending 31st March 2018.",
            "prompt_ta": "அம்பிகா தன் கணக்கேடுகளை இரட்டைப்பதிவு முறையில் பராமரிக்கவில்லை. 2018 மார்ச் 31 ஆம் ஆண்டின் இலாபம் அல்லது நட்டம் கண்டறியவும்.",
            "given_data": {
                "tables": [{
                    "title_en": "Balances", "title_ta": "இருப்புகள்",
                    "headers_en": ["Particulars", "31.3.2017 (₹)", "31.3.2018 (₹)"],
                    "headers_ta": ["விவரம்", "31.3.2017 (₹)", "31.3.2018 (₹)"],
                    "rows": [
                        {"en": ["Cash at bank", f"{fmt_inr(b_dr)} (Dr)", f"{fmt_inr(b_od)} (Cr)"], "ta": ["வங்கி ரொக்கம்", f"{fmt_inr(b_dr)} (ப)", f"{fmt_inr(b_od)} (வ)"]},
                        {"en": ["Cash in hand", fmt_inr(c1), fmt_inr(c2)], "ta": ["கைரொக்கம்", fmt_inr(c1), fmt_inr(c2)]},
                        {"en": ["Stock", fmt_inr(s1), fmt_inr(s2)], "ta": ["சரக்கிருப்பு", fmt_inr(s1), fmt_inr(s2)]},
                        {"en": ["Sundry Debtors", fmt_inr(d1), fmt_inr(d2)], "ta": ["பற்பல கடனாளிகள்", fmt_inr(d1), fmt_inr(d2)]},
                        {"en": ["Plant & Machinery", fmt_inr(pm1), fmt_inr(pm2)], "ta": ["பொறி & இயந்திரம்", fmt_inr(pm1), fmt_inr(pm2)]},
                        {"en": ["Land & Buildings", fmt_inr(lb1), fmt_inr(lb2)], "ta": ["நிலம் & கட்டடங்கள்", fmt_inr(lb1), fmt_inr(lb2)]},
                        {"en": ["Sundry Creditors", fmt_inr(cr1), fmt_inr(cr2)], "ta": ["பற்பல கடனீந்தோர்", fmt_inr(cr1), fmt_inr(cr2)]},
                    ],
                }],
                "notes_en": [f"Drawings: ₹{fmt_inr(dr)}, Additional capital: ₹{fmt_inr(ac)}", "5% provision on debtors, 10% depreciation on Plant & Machinery."],
                "notes_ta": [f"எடுப்புகள்: ₹{fmt_inr(dr)}, கூடுதல் முதல்: ₹{fmt_inr(ac)}", "கடனாளிகள் மீது 5% ஒதுக்கு, பொறி & இயந்திரம் மீது 10% தேய்மானம்."],
            },
            "answer_tables": [t1, t2, t3],
            "explanation_en": f"Opening Capital = ₹{fmt_inr(oc)}. Closing Capital = ₹{fmt_inr(cc)}. Profit = ₹{fmt_inr(pl)}.",
            "explanation_ta": f"தொடக்க முதல் = ₹{fmt_inr(oc)}. இறுதி முதல் = ₹{fmt_inr(cc)}. இலாபம் = ₹{fmt_inr(pl)}.",
            "explanation_tanglish": f"Opening Cap = ₹{fmt_inr(oc)}, Closing Cap = ₹{fmt_inr(cc)}, Profit = ₹{fmt_inr(pl)}!",
        })
    problems.append({
        "question_number": 41,
        "template_type": "two_soa_and_pl_adj",
        "title_en": "Q41(a). Ambiga — Statement of Affairs & P&L (5 Marks)",
        "title_ta": "வினா 41(அ). அம்பிகா — நிலையறிக்கை & இலாப நட்டம் (5 மதிப்பெண்)",
        "sets": q41_sets,
    })

    # Q46(b) (5m): Sujatha Ltd. Gross Profit Ratio & Net Profit Ratio (and Q47(a) Total Sales)
    q46_sets = []
    for idx, f in enumerate(factors, start=1):
        rev = 500000 if idx == 1 else scale_val(500000, f)
        oth = 40000 if idx == 1 else scale_val(40000, f)
        pur = 180000 if idx == 1 else scale_val(180000, f)
        chg = 20000 if idx == 1 else scale_val(20000, f)
        emp = 30000 if idx == 1 else scale_val(30000, f)
        oexp = 110000 if idx == 1 else scale_val(110000, f)
        tax = 50000 if idx == 1 else scale_val(50000, f)
        tot_rev = rev + oth
        tot_exp = pur + chg + emp + oexp + tax
        np = tot_rev - tot_exp
        gp = rev - (pur + chg)
        gp_pct = round(gp * 100 / rev)
        np_pct = round(np * 100 / rev)
        q46_sets.append({
            "set_number": idx,
            "prompt_en": "From the following Statement of Profit and Loss of Sujatha Ltd., calculate (i) Gross profit ratio and (ii) Net profit ratio.",
            "prompt_ta": "சுஜாதா நிறுமத்தின் பின்வரும் இலாப நட்ட அறிக்கையிலிருந்து (i) மொத்த இலாப விகிதம் மற்றும் (ii) நிகர இலாப விகிதம் கணக்கிடவும்.",
            "given_data": {
                "tables": [{
                    "title_en": "Statement of Profit and Loss", "title_ta": "இலாப நட்ட அறிக்கை",
                    "headers_en": ["Particulars", "Amount (₹)"], "headers_ta": ["விவரம்", "தொகை (₹)"],
                    "rows": [
                        {"en": ["Revenue from operations", fmt_inr(rev)], "ta": ["விற்பனை மூலம் பெற்ற வருவாய்", fmt_inr(rev)]},
                        {"en": ["Other income (Income from investment)", fmt_inr(oth)], "ta": ["இதர வருமானம்", fmt_inr(oth)]},
                        {"en": ["Purchase of stock in trade", fmt_inr(pur)], "ta": ["கொள்முதல் செய்த சரக்குகள்", fmt_inr(pur)]},
                        {"en": ["Changes in inventories", fmt_inr(chg)], "ta": ["சரக்கிருப்பு மாற்றம்", fmt_inr(chg)]},
                        {"en": ["Employee benefits expense", fmt_inr(emp)], "ta": ["பணியாளர் நலன்கள் செலவு", fmt_inr(emp)]},
                        {"en": ["Other expenses", fmt_inr(oexp)], "ta": ["இதர செலவுகள்", fmt_inr(oexp)]},
                        {"en": ["Provision for tax", fmt_inr(tax)], "ta": ["வரி ஒதுக்கு", fmt_inr(tax)]},
                        {"en": ["Profit for the year", fmt_inr(np)], "ta": ["அவ்வாண்டிற்கான இலாபம்", fmt_inr(np)]},
                    ],
                }],
                "notes_en": [], "notes_ta": [],
            },
            "answer_tables": [{
                "id": "ratios",
                "title_en": "Profitability Ratios", "title_ta": "இலாபத்தன்மை விகிதங்கள்",
                "columns": [
                    {"key": "p", "label_en": "Particulars", "label_ta": "விவரம்", "type": "label"},
                    {"key": "a", "label_en": "Value (₹ or %)", "label_ta": "மதிப்பு (₹ அல்லது %)", "type": "amount"},
                ],
                "rows": [
                    [text_cell("Gross Profit (Revenue − Cost of goods sold)", "மொத்த இலாபம்"), input_cell("gp", gp)],
                    [text_cell("(i) Gross Profit Ratio (%)", "(i) மொத்த இலாப விகிதம் (%)"), input_cell("gp_pct", gp_pct)],
                    [text_cell("(ii) Net Profit Ratio (%)", "(ii) நிகர இலாப விகிதம் (%)"), input_cell("np_pct", np_pct)],
                ],
            }],
            "explanation_en": f"Gross Profit = ₹{fmt_inr(rev)} − (₹{fmt_inr(pur)} + ₹{fmt_inr(chg)}) = ₹{fmt_inr(gp)}. GP Ratio = ({fmt_inr(gp)} / {fmt_inr(rev)}) × 100 = {gp_pct}%. NP Ratio = ({fmt_inr(np)} / {fmt_inr(rev)}) × 100 = {np_pct}%.",
            "explanation_ta": f"மொத்த இலாபம் = ₹{fmt_inr(gp)}. மொத்த இலாப விகிதம் = {gp_pct}%. நிகர இலாப விகிதம் = {np_pct}%.",
            "explanation_tanglish": f"GP = {fmt_inr(rev)} - ({fmt_inr(pur)} + {fmt_inr(chg)}) = ₹{fmt_inr(gp)}. GP Ratio = {gp_pct}%, NP Ratio = {np_pct}%!",
        })
    problems.append({
        "question_number": 46,
        "template_type": "profitability_ratios",
        "title_en": "Q46(b). Gross Profit & Net Profit Ratios (5 Marks)",
        "title_ta": "வினா 46(ஆ). மொத்த & நிகர இலாப விகிதம் (5 மதிப்பெண்)",
        "sets": q46_sets,
    })

    # Q47(a) (5m): Total Sales via B/R + Debtors
    q47_sets = []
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
        br_tbl = build_ledger_table("br", "Bills Receivable Account", "பெறுதற்குரிய மாற்றுச்சீட்டுக் கணக்கு", [("br_open", "To Balance b/d", "இருப்பு கீ/கொ", obr), ("br_rec", "To Debtors A/c", "கடனாளிகள் க/கு", br_rec)], [("br_cash", "By Cash A/c", "ரொக்க க/கு", cash_br), ("br_dish", "By Debtors A/c (Dishonoured)", "கடனாளிகள் க/கு (மறுக்கப்பட்டது)", dish), ("br_close", "By Balance c/d", "இருப்பு கீ/இ", cbr)], tot_br)
        d_tbl = build_ledger_table("debtors", "Total Debtors Account", "மொத்த கடனாளிகள் கணக்கு", [("d_open", "To Balance b/d", "இருப்பு கீ/கொ", od), ("d_dish", "To B/R A/c (Dishonoured)", "பெ.மா.சீட்டு க/கு (மறுக்கப்பட்டது)", dish), ("d_csales", "To Sales A/c (Credit)", "விற்பனை க/கு (கடன்)", csales)], [("d_cash", "By Cash A/c", "ரொக்க க/கு", cash_d), ("d_bad", "By Bad debts", "வாராக்கடன்", bad), ("d_ret", "By Returns inward", "உள் திருப்பம்", ret), ("d_br", "By B/R A/c", "பெ.மா.சீட்டு க/கு", br_rec), ("d_close", "By Balance c/d", "இருப்பு கீ/இ", cd)], tot_d)
        s_tbl = {
            "id": "total_sales", "title_en": "Total Sales", "title_ta": "மொத்த விற்பனை",
            "columns": [{"key": "p", "label_en": "Particulars", "label_ta": "விவரம்", "type": "label"}, {"key": "a", "label_en": "Amount (₹)", "label_ta": "தொகை (₹)", "type": "amount"}],
            "rows": [
                [text_cell("Cash sales", "ரொக்க விற்பனை"), input_cell("cash_sales", cash_sales)],
                [text_cell("Add: Credit sales", "கூட்டுக: கடன் விற்பனை"), input_cell("credit_sales", csales)],
                [text_cell("Total sales", "மொத்த விற்பனை"), input_cell("total_sales", tsales)],
            ],
        }
        q47_sets.append({
            "set_number": idx,
            "prompt_en": "From the following particulars, calculate Total Sales.",
            "prompt_ta": "பின்வரும் விவரங்களிலிருந்து மொத்த விற்பனையைக் கணக்கிடவும்.",
            "given_data": {
                "tables": [{
                    "title_en": "Particulars", "title_ta": "விவரம்",
                    "headers_en": ["Particulars", "Amount (₹)"], "headers_ta": ["விவரம்", "தொகை (₹)"],
                    "rows": [
                        {"en": ["Debtors on 01.04.2018", fmt_inr(od)], "ta": ["தொடக்க கடனாளிகள்", fmt_inr(od)]},
                        {"en": ["Bills Receivable on 01.04.2018", fmt_inr(obr)], "ta": ["தொடக்க பெ.மா.சீட்டு", fmt_inr(obr)]},
                        {"en": ["Cash received from Debtors", fmt_inr(cash_d)], "ta": ["கடனாளிகளிடமிருந்து ரொக்கம்", fmt_inr(cash_d)]},
                        {"en": ["Cash received for B/R", fmt_inr(cash_br)], "ta": ["பெ.மா.சீட்டு ரொக்கம்", fmt_inr(cash_br)]},
                        {"en": ["Bad debts", fmt_inr(bad)], "ta": ["வாராக்கடன்", fmt_inr(bad)]},
                        {"en": ["B/R dishonoured", fmt_inr(dish)], "ta": ["பெ.மா.சீட்டு மறுக்கப்பட்டது", fmt_inr(dish)]},
                        {"en": ["Returns inward", fmt_inr(ret)], "ta": ["உள் திருப்பம்", fmt_inr(ret)]},
                        {"en": ["B/R on 31.03.2019", fmt_inr(cbr)], "ta": ["இறுதி பெ.மா.சீட்டு", fmt_inr(cbr)]},
                        {"en": ["Sundry debtors on 31.03.2019", fmt_inr(cd)], "ta": ["இறுதி கடனாளிகள்", fmt_inr(cd)]},
                        {"en": ["Cash sales", fmt_inr(cash_sales)], "ta": ["ரொக்க விற்பனை", fmt_inr(cash_sales)]},
                    ],
                }],
                "notes_en": [], "notes_ta": [],
            },
            "answer_tables": [br_tbl, d_tbl, s_tbl],
            "explanation_en": f"B/R received = ₹{fmt_inr(br_rec)}. Credit Sales = ₹{fmt_inr(csales)}. Total Sales = ₹{fmt_inr(cash_sales)} + ₹{fmt_inr(csales)} = ₹{fmt_inr(tsales)}.",
            "explanation_ta": f"பெற்ற சீட்டு = ₹{fmt_inr(br_rec)}. கடன் விற்பனை = ₹{fmt_inr(csales)}. மொத்த விற்பனை = ₹{fmt_inr(tsales)}.",
            "explanation_tanglish": f"B/R A/c-la ₹{fmt_inr(br_rec)}, Debtors A/c-la Credit Sales = ₹{fmt_inr(csales)}, Total Sales = ₹{fmt_inr(tsales)}!",
        })
    problems.append({
        "question_number": 47,
        "template_type": "br_and_debtors",
        "title_en": "Q47(a). Total Sales (5 Marks)",
        "title_ta": "வினா 47(அ). மொத்த விற்பனை (5 மதிப்பெண்)",
        "sets": q47_sets,
    })

    return problems


def seed_march_2026():
    conn = get_connection()
    questions = build_march_2026_mcqs() + build_march_2026_problems()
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
                        2026,
                        "Public Exam: March 2026",
                        "பொதுத்தேர்வு: மார்ச் 2026",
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

        print(f"Seeded March 2026 Public Exam with {len(questions)} questions.")
    finally:
        conn.close()


if __name__ == "__main__":
    seed_march_2026()
