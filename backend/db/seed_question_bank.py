import json
import sys
from pathlib import Path
from dotenv import load_dotenv

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

load_dotenv(BACKEND_DIR / ".env")

from db.connection import get_connection
from db.seed_march_2026 import build_march_2026_mcqs, build_march_2026_problems

QP_FILES = {
    2022: "12th-Accountancy-EM-Question-Paper-Original-for-Public-Exam-2022-English-Medium-PDF-Download.pdf",
    2023: "12th-Accountancy-Public-Exam-March-2023-Original-Question-Paper-PDF-Download.pdf",
    2024: "12th-Accountancy-Public-Exam-March-2024-Original-Question-Paper-PDF-Download.pdf",
    2025: "12th-Accountancy-Public-Exam-March-2025-Qriginal-Question-Paper-PDF-Download.pdf",
    2026: "12th Accountancy - Public Exam March 2026 - Original Question Paper - PDF Download.pdf",
}

AK_FILES = {
    2022: "12th-Accountancy-TM-Official-Answer-Keys-for-Public-Exam-May-2022-PDF-Download.pdf",
    2023: "12th-Accountancy-TM-Official-Answer-Key-to-Public-Exam-2023-Tamil-Medium-PDF-Download.pdf",
    2024: "12th-Accountancy-Public-Exam-March-2024-Official-Answer-Key-Tamil-Medium-PDF-Download.pdf",
    2025: "12th-Accountancy-TM-Answer-Key-to-Public-Exam-March-2025-Tamil-Medium-PDF-Download.pdf",
    2026: "12th Accountancy TM - Public Exam March 2026 - Official Answer Keys - Tamil Medium - PDF Download.pdf",
}

SESSIONS = {
    2022: "May 2022",
    2023: "March 2023",
    2024: "March 2024",
    2025: "March 2025",
    2026: "March 2026",
}


def mcq_row(
    year: int,
    qnum: int,
    chapter: str,
    q_en: str,
    q_ta: str,
    opts: list[tuple[str, str, str]],
    correct: str,
    exp_en: str,
    exp_ta: str,
    exp_tanglish: str,
    qp_page: int,
    repeat_group: str | None = None,
) -> dict:
    return {
        "exam_year": year,
        "exam_session": SESSIONS[year],
        "question_number": qnum,
        "sub_part": "",
        "marks": 1,
        "question_type": "mcq",
        "chapter_name": chapter,
        "question_en": q_en,
        "question_ta": q_ta,
        "options": [{"key": k, "en": en, "ta": ta} for k, en, ta in opts],
        "correct_option": correct,
        "answer_en": exp_en,
        "answer_ta": exp_ta,
        "answer_tanglish": exp_tanglish,
        "answer_tables": [],
        "source_qp_file": QP_FILES[year],
        "source_qp_page": qp_page,
        "source_ak_file": AK_FILES[year],
        "source_ak_page": 1,
        "repeat_group": repeat_group,
    }


def text_row(
    year: int,
    qnum: int,
    sub_part: str,
    marks: int,
    chapter: str,
    q_en: str,
    q_ta: str,
    ans_en: str,
    ans_ta: str = "",
    ans_tanglish: str = "",
    tables: list | None = None,
    qp_page: int | None = None,
    ak_page: int | None = None,
    repeat_group: str | None = None,
) -> dict:
    return {
        "exam_year": year,
        "exam_session": SESSIONS[year],
        "question_number": qnum,
        "sub_part": sub_part,
        "marks": marks,
        "question_type": "short_answer" if marks in (2, 3) else "long_answer",
        "chapter_name": chapter,
        "question_en": q_en,
        "question_ta": q_ta,
        "options": None,
        "correct_option": None,
        "answer_en": ans_en,
        "answer_ta": ans_ta,
        "answer_tanglish": ans_tanglish,
        "answer_tables": tables or [],
        "source_qp_file": QP_FILES[year],
        "source_qp_page": qp_page,
        "source_ak_file": AK_FILES[year],
        "source_ak_page": ak_page,
        "repeat_group": repeat_group,
    }


def get_2022_mcqs() -> list[dict]:
    return [
        mcq_row(2022, 1, "Partnership Fundamentals", "When a partner withdraws regularly a fixed sum of money at the end of every month, period for which interest is to be calculated on the drawings on an average is", "ஒரு கூட்டாளி ஒவ்வொரு மாத இறுதியிலும் ஒரு குறிப்பிட்ட தொகையை வழக்கமாக எடுத்துக்கொள்ளும் போது அந்த எடுப்புகள் மீது கணக்கிடப்படும் வட்டிக்குரிய மாதங்கள் சராசரியாக :", [("a", "12 months", "12 மாதங்கள்"), ("b", "5.5 months", "5.5 மாதங்கள்"), ("c", "6.5 months", "6.5 மாதங்கள்"), ("d", "6 months", "6 மாதங்கள்")], "b", "At the end of every month, average period = 5.5 months.", "ஒவ்வொரு மாத இறுதியிலும் எடுத்தால் சராசரி காலம் = 5.5 மாதங்கள்.", "Month end-la edutha average period 5.5 months!", 2),
        mcq_row(2022, 2, "Financial Statement Analysis", "The mathematical expression that provides a measure of the relationship between two figures is called ______.", "ஒரு இனம் மற்றொரு இனத்தோடு பெற்றிருக்கும் தொடர்பினை கணிதவியல் முறையில் கூறுவது ______.", [("a", "Model", "மாதிரி"), ("b", "Conclusion", "முடிவு"), ("c", "Decision", "தீர்மானம்"), ("d", "Ratio", "விகிதம்")], "d", "Ratio measures the mathematical relationship between two figures.", "இரு எண்களின் கணிதத் தொடர்பு விகிதம் எனப்படும்.", "Two figures-oda mathematical relationship dhaan Ratio!", 2, "ratio_definition"),
        mcq_row(2022, 3, "Not-for-Profit Organisation", "Income and Expenditure Account is prepared to find out :", "வருவாய் மற்றும் செலவினக் கணக்கு தயாரிக்கப்படுவதன் மூலம் கண்டறியப்படுவது :", [("a", "surplus or deficit", "உபரி அல்லது பற்றாக்குறை"), ("b", "profit or loss", "இலாபம் அல்லது நட்டம்"), ("c", "financial position", "நிதி நிலை"), ("d", "cash and bank balance", "ரொக்கம் மற்றும் வங்கி இருப்பு")], "a", "Income & Expenditure A/c finds out Surplus or Deficit of a Not-for-Profit organisation.", "வருவாய் மற்றும் செலவினக் கணக்கு உபரி அல்லது பற்றாக்குறையைக் கண்டறியத் தயாரிக்கப்படுகிறது.", "NPO-la profit/loss illa, Surplus or Deficit dhaan!", 2, "ie_surplus_deficit"),
        mcq_row(2022, 4, "Admission of a Partner", "Which of the following statements is not true in relation to admission of a partner ?", "கூட்டாளி சேர்ப்பு தொடர்பாக பின்வரும் கூற்றுகளில் எது உண்மையானதல்ல ?", [("a", "The firm is reconstituted under a new agreement", "கூட்டாண்மை நிறுவனமானது புதிய ஒப்பந்தத்தின் கீழ் மறு கட்டமைக்கப்படும்."), ("b", "Generally mutual rights of the partners change", "பொதுவாக கூட்டாளிகளின் பரஸ்பர உரிமைகள் மாறும்."), ("c", "The existing agreement does not come to an end", "ஏற்கனவே உள்ள ஒப்பந்தமானது முடிவுக்கு கொண்டு வரப்படாது."), ("d", "The profits and losses of the previous years are distributed to the old partners", "முந்தைய ஆண்டுகளின் இலாபம் மற்றும் நட்டங்கள் பழைய கூட்டாளிகளுக்கு பகிர்ந்தளிக்கப்பட வேண்டும்.")], "c", "On admission, the existing agreement comes to an end and a new agreement is formed.", "கூட்டாளி சேர்ப்பின் போது பழைய ஒப்பந்தம் முடிவுக்கு வரும்.", "New partner vandha pazhaya agreement end aagum — so (c) false statement!", 2),
        mcq_row(2022, 5, "Computerised Accounting", "Accounting report prepared according to the requirements of the user is ______.", "பயனரின் தேவைக்கேற்ப தயாரிக்கப்படும் கணக்கியல் அறிக்கையானது ______.", [("a", "Trial balance", "இருப்பாய்வு"), ("b", "Routine accounting report", "வழக்கமான கணக்கியல் அறிக்கை"), ("c", "Balance sheet", "இருப்பு நிலைக்குறிப்பு"), ("d", "Special purpose report", "குறிப்பிட்ட நோக்க அறிக்கை")], "d", "Reports tailored to specific user needs are Special purpose reports.", "பயனரின் தேவைக்கேற்ப தயாரிக்கப்படுவது குறிப்பிட்ட நோக்க அறிக்கை.", "User requirement-ku etha maari podradhu Special purpose report.", 2),
        mcq_row(2022, 6, "Company Accounts", "Which of the following statement is false ?", "பின்வரும் வாக்கியங்களில் எது தவறானது ?", [("a", "Reserve capital can be called at the time of winding up.", "காப்பு முதல் நிறுமத்தை கலைக்கும் போது செலுத்துமாறு அழைப்பு விடுக்கப்படுகிறது."), ("b", "Issued capital can never be more than the authorised capital.", "வெளியிடப்பட்ட பங்குமுதல் அங்கீகரிக்கப்பட்ட பங்குமுதலை விட ஒருபோதும் அதிகமாக இருக்கக்கூடாது."), ("c", "Paid up capital is part of called up capital.", "செலுத்தப்பட்ட பங்குமுதல், அழைக்கப்பட்ட பங்கு முதலின் ஒரு பகுதி ஆகும்."), ("d", "In case of under subscription, issued capital will be less than the subscribed capital.", "பங்குகள் குறை ஒப்பமாக இருக்கும் நிலையில் வெளியிடப்பட்ட பங்கு முதல் ஒப்பிய பங்குமுதலை விட குறைவாக இருக்கும்.")], "d", "In under subscription, subscribed capital is less than issued capital (not the reverse).", "குறை ஒப்பத்தில் ஒப்பிய முதல் வெளியிடப்பட்ட முதலை விட குறைவாக இருக்கும்.", "Under subscription-la subscribed capital dhaan issued capital-a vida kammiya irukkum.", 3),
        mcq_row(2022, 7, "Company Accounts", "That part of share capital which can be called up only on the winding up of a company is called :", "நிறுமக் கலைப்பின் போது மட்டுமே அழைக்கப்படக்கூடிய பங்கு முதலின் ஒரு பகுதி ______ என அழைக்கப்படும்.", [("a", "Capital reserve", "முதலினக் காப்பு"), ("b", "Authorised capital", "அங்கீகரிக்கப்பட்ட முதல்"), ("c", "Reserve capital", "காப்பு முதல்"), ("d", "Called up capital", "அழைக்கப்பட்ட முதல்")], "c", "Reserve capital can only be called up at the time of winding up.", "நிறுமக் கலைப்பின் போது மட்டுமே அழைக்கப்படுவது காப்பு முதல்.", "Winding up appo mattum call panradhu Reserve Capital!", 3, "reserve_capital"),
        mcq_row(2022, 8, "Incomplete Records", "Statement of affairs is a :", "நிலை அறிக்கை ஒரு :", [("a", "summary of cash transactions", "ரொக்க நடவடிக்கைகளின் தொகுப்பு"), ("b", "statement of income and expenditure", "வருமானம் மற்றும் செலவுகள் அறிக்கை"), ("c", "summary of credit transactions", "கடன் நடவடிக்கைகளின் தொகுப்பு"), ("d", "statement of assets and liabilities", "சொத்துகள் மற்றும் பொறுப்புகள் அறிக்கை")], "d", "Statement of Affairs lists Assets and Liabilities to find Capital.", "நிலை அறிக்கை என்பது சொத்துகள் மற்றும் பொறுப்புகளின் அறிக்கையாகும்.", "Statement of Affairs na Assets & Liabilities list panni Capital kandupidikkira statement.", 3),
        mcq_row(2022, 9, "Not-for-Profit Organisation", "Donation received for a specific purpose is ______.", "ஒரு குறிப்பிட்ட நோக்கத்திற்காக பெற்ற நன்கொடை :", [("a", "Revenue expenditure", "வருவாயின செலவு"), ("b", "Revenue receipt", "வருவாயின வரவு"), ("c", "Capital expenditure", "முதலினச் செலவு"), ("d", "Capital receipt", "முதலின வரவு")], "d", "Specific donation is a Capital Receipt (shown on Liabilities side).", "குறிப்பிட்ட நோக்க நன்கொடை ஒரு முதலின வரவு.", "Specific purpose-ku vaangura donation Capital Receipt!", 3),
        mcq_row(2022, 10, "Partnership Fundamentals", "In the absence of a partnership deed, profits of the firm will be shared by the partners in :", "கூட்டாண்மை ஒப்பாவணம் இல்லாத நிலையில் நிறுவனத்தின் இலாபம் கூட்டாளிகளிடையே பகிர்ந்தளிக்கப்படுவது :", [("a", "Equal ratio", "சமமான விகிதத்தில்"), ("b", "Capital ratio", "முதல் விகிதத்தில்"), ("c", "Both (a) and (b)", "(அ) மற்றும் (ஆ)"), ("d", "None of these", "மேற்கூறிய எதுவுமில்லை")], "a", "Without a partnership deed, profits & losses are shared equally.", "ஒப்பாவணம் இல்லாதபோது இலாபம் சமமாகப் பகிரப்படும்.", "Partnership deed illana profit Equal ratio-la pirikkalam!", 4),
        mcq_row(2022, 11, "Incomplete Records", "The excess of assets over liabilities is ______.", "பொறுப்புகளைக் காட்டிலும் மிகுதியாக உள்ள சொத்துகள் ______.", [("a", "capital", "முதல்"), ("b", "loss", "நட்டம்"), ("c", "profit", "இலாபம்"), ("d", "cash", "ரொக்கம்")], "a", "Capital = Assets − Liabilities.", "முதல் = சொத்துகள் − பொறுப்புகள்.", "Assets minus Liabilities = Capital!", 4, "excess_assets_liabilities"),
        mcq_row(2022, 12, "Goodwill", "The following are the profits of a firm in the last five years: 2014: ₹4,000; 2015: ₹3,000; 2016: ₹5,000; 2017: ₹4,500 and 2018: ₹3,500. The average profits of five years is ______.", "ஒரு நிறுவனத்தின் கடந்த ஐந்து ஆண்டுகளின் இலாபம்: 2014: ₹4,000; 2015: ₹3,000; 2016: ₹5,000; 2017: ₹4,500; 2018: ₹3,500. 5 ஆண்டுகளின் சராசரி இலாபம்:", [("a", "₹ 6,000", "₹ 6,000"), ("b", "₹ 12,000", "₹ 12,000"), ("c", "₹ 4,000", "₹ 4,000"), ("d", "₹ 5,000", "₹ 5,000")], "c", "Total = 4,000 + 3,000 + 5,000 + 4,500 + 3,500 = ₹20,000. Average = 20,000 / 5 = ₹4,000.", "மொத்தம் = ₹20,000. சராசரி = 20,000 / 5 = ₹4,000.", "Ella 5 years add panna ₹20,000. Divide by 5 = ₹4,000!", 4),
        mcq_row(2022, 13, "Company Accounts", "The amount received over and above the par value is credited to ______.", "முகமதிப்பை விட அதிகமாக பெற்ற தொகை வரவு வைக்கப்படும் கணக்கு ______.", [("a", "Share capital account", "பங்கு முதல் கணக்கு"), ("b", "Securities premium account", "பத்திர முனைமக் கணக்கு"), ("c", "Forfeited shares account", "பங்கு ஒறுப்பிழப்புக் கணக்கு"), ("d", "Calls in advance account", "அழைப்பு முன்பணக் கணக்கு")], "b", "Excess over par value is credited to Securities Premium Account.", "முகமதிப்பை விட அதிகம் பெற்றது பத்திர முனைமக் கணக்கில் வரவு வைக்கப்படும்.", "Face value-a vida extra vaangura amount Securities Premium A/c-la credit aagum!", 4, "securities_premium"),
        mcq_row(2022, 14, "Financial Statement Analysis", "The financial statements do not exhibit :", "நிதி நிலை அறிக்கைகள் வெளிக்காட்டாதது :", [("a", "Short-term data", "குறுகிய கால தகவல்கள்"), ("b", "Non-monetary data", "பணம் சாரா தகவல்கள்"), ("c", "Long-term data", "நீண்ட கால தகவல்கள்"), ("d", "Past data", "கடந்த கால தகவல்கள்")], "b", "Financial statements record only monetary transactions, not non-monetary data.", "நிதிநிலை அறிக்கைகள் பணம் சாரா தகவல்களை வெளிக்காட்டாது.", "Money-la measure panna mudiyadha non-monetary data financial statements-la varaadhu!", 4),
        mcq_row(2022, 15, "Computerised Accounting", "In which voucher type credit purchase of furniture is recorded in Tally ?", "அறைகலன் கடனுக்கு வாங்கியது Tally-ல் எந்த வகை சான்றாவணத்தில் பதியப்படும் ?", [("a", "Purchase voucher", "கொள்முதல் சான்றாவணம்"), ("b", "Receipt voucher", "பெறுதல்கள் சான்றாவணம்"), ("c", "Payment voucher", "செலுத்தல்கள் சான்றாவணம்"), ("d", "Journal voucher", "குறிப்பேடு சான்றாவணம்")], "d", "Credit purchase of fixed assets (furniture) is recorded in Journal Voucher (F7).", "நிலைச் சொத்து கடன் கொள்முதல் குறிப்பேடு சான்றாவணத்தில் பதியப்படும்.", "Goods illama asset (furniture) credit-la vaanguna Journal Voucher!", 5),
        mcq_row(2022, 16, "Goodwill", "Which of the following is true ?", "கீழ்வருவனவற்றில் எது சரியானது ?", [("a", "Super profit = Average profit − Normal profit", "உயர் இலாபம் = சராசரி இலாபம் − சாதாரண இலாபம்"), ("b", "Super profit = Total profit / number of years", "உயர் இலாபம் = மொத்த இலாபம் / ஆண்டுகளின் எண்ணிக்கை"), ("c", "Super profit = Average profit × years of purchase", "உயர் இலாபம் = சராசரி இலாபம் × கொள்முதல் ஆண்டுகள்"), ("d", "Super profit = Weighted profit / number of years", "உயர் இலாபம் = கூட்டு இலாபம் / ஆண்டுகளின் எண்ணிக்கை")], "a", "Super Profit = Average Profit − Normal Profit.", "உயர் இலாபம் = சராசரி இலாபம் − சாதாரண இலாபம்.", "Super Profit = Average Profit minus Normal Profit!", 5),
        mcq_row(2022, 17, "Ratio Analysis", "Current assets excluding inventory and prepaid expenses is called :", "சரக்கிருப்பு மற்றும் முன்கூட்டிச் செலுத்திய செலவுகள் நீங்கலாக உள்ள நடப்புச் சொத்துகள் :", [("a", "Funds", "நிதி"), ("b", "Reserves", "காப்புகள்"), ("c", "Quick assets", "விரைவு சொத்துகள்"), ("d", "Tangible assets", "புலனாகும் சொத்து")], "c", "Quick Assets = Current Assets − (Inventory + Prepaid Expenses).", "விரைவு சொத்துகள் = நடப்புச் சொத்துகள் − (சரக்கிருப்பு + முன்கூட்டிச் செலவு).", "Current Assets-la Stock & Prepaid minus panna Quick Assets!", 5),
        mcq_row(2022, 18, "Admission & Retirement", "Revaluation Account is a ______.", "மறுமதிப்பீட்டு கணக்கு ஒரு ______.", [("a", "Personal Account", "ஆள்சார் கணக்கு"), ("b", "Real Account", "சொத்து கணக்கு"), ("c", "Impersonal Account", "ஆள்சாரா கணக்கு"), ("d", "Nominal Account", "பெயரளவு கணக்கு")], "d", "Revaluation Account records gains and losses, so it is a Nominal Account.", "மறுமதிப்பீட்டுக் கணக்கு ஒரு பெயரளவு கணக்கு.", "Profit & loss kaatura account ellam Nominal Account!", 5, "revaluation_nominal"),
        mcq_row(2022, 19, "Financial Statement Analysis", "Which of the following statements is not true ?", "பின்வரும் வாக்கியங்களில் எது சரியானதல்ல ?", [("a", "Trend analysis refers to the study of movement of figures for one year.", "போக்குப் பகுப்பாய்வு என்பது ஓராண்டில் தொகைகளில் ஏற்படும் மாற்றங்களை ஆய்வு செய்தலைக் குறிப்பதாகும்."), ("b", "Notes and schedules also form a part of financial statements.", "குறிப்புகள் மற்றும் பட்டியல்கள் நிதிநிலை அறிக்கைகளின் பகுதி ஆகின்றன."), ("c", "The common-size statements show the relationship of various items with some common base.", "பொது அளவு அறிக்கை சில பொது அடிப்படைகளைக் கொண்டு தொடர்பினைக் காட்டுவதாகும்."), ("d", "The tools of financial statement analysis include common-size statement.", "நிதி நிலை அறிக்கை பகுப்பாய்வின் கருவிகளில் பொது அளவு அறிக்கை உள்ளடங்கும்.")], "a", "Trend analysis studies movement of figures over several years (not just one year).", "போக்குப் பகுப்பாய்வு பல ஆண்டுகளின் மாற்றங்களை ஆய்வு செய்கிறது.", "Trend analysis multiple years-a study pannum, one year illa!", 6),
        mcq_row(2022, 20, "Admission & Retirement", "On revaluation, the increase in liabilities leads to :", "மறுமதிப்பீட்டின் போது பொறுப்புகளின் அதிகரிப்பு தருவது :", [("a", "Loss", "நட்டம்"), ("b", "Profit", "இலாபம்"), ("c", "Gain", "ஆதாயம்"), ("d", "None of these", "மேற்கண்ட எதுவுமில்லை")], "a", "Increase in liabilities is an unfavourable change, resulting in Loss.", "பொறுப்புகள் அதிகரித்தால் நட்டம் ஏற்படும்.", "Liabilities (kadan) increase aana adhu Loss!", 6),
    ]


def get_2023_mcqs() -> list[dict]:
    return [
        mcq_row(2023, 1, "Retirement of a Partner", "A, B, C are partners sharing profits and losses in the ratio of 4 : 2 : 3. 'A' retires. The new profit sharing ratio between B and C will be :", "A, B மற்றும் C என்ற கூட்டாளிகள் 4:2:3 என்ற விகிதத்தில் இலாப நட்டத்தைப் பகிர்ந்து வந்தனர். தற்போது 'A' விலகுகிறார். B மற்றும் C-யின் புதிய இலாபப் பகிர்வு விகிதம் :", [("a", "2 : 3", "2 : 3"), ("b", "4 : 2", "4 : 2"), ("c", "2 : 1", "2 : 1"), ("d", "3 : 2", "3 : 2")], "a", "When A (4) retires, B and C continue in 2 : 3.", "A விலகிய பின் B மற்றும் C-யின் விகிதம் 2 : 3.", "A (4) pona piragu B & C ratio 2 : 3 dhaan!", 2),
        mcq_row(2023, 2, "Partnership Fundamentals", "As per the Indian Partnership Act, 1932, the rate of interest allowed on loans advanced by partners is :", "கூட்டாளிகளிடமிருந்து நிறுவனம் கடன்கள் பெற்றிருந்தால், அக்கடன்களுக்கு இந்திய கூட்டாண்மைச் சட்டம், 1932-ன் படி வழங்கப்படும் வட்டி வீதம் :", [("a", "5% per annum", "ஆண்டுக்கு 5%"), ("b", "8% per annum", "ஆண்டுக்கு 8%"), ("c", "6% per annum", "ஆண்டுக்கு 6%"), ("d", "12% per annum", "ஆண்டுக்கு 12%")], "c", "Sec 13(d) of Indian Partnership Act, 1932 allows 6% p.a. interest on partner's loan.", "இந்திய கூட்டாண்மைச் சட்டம் 1932 படி ஆண்டுக்கு 6% வட்டி.", "Partner's loan-ku 6% p.a. interest dhaan law!", 2, "partner_loan_6pct"),
        mcq_row(2023, 3, "Incomplete Records", "The amount of Capital of the proprietor, if his Assets are ₹5,00,000 and Liabilities are ₹2,00,000 :", "உரிமையாளரின் சொத்துகள் ₹5,00,000 மற்றும் பொறுப்புகள் ₹2,00,000 எனில் அவருடைய முதல்தொகை :", [("a", "₹ 7,00,000", "₹ 7,00,000"), ("b", "₹ 5,00,000", "₹ 5,00,000"), ("c", "₹ 3,00,000", "₹ 3,00,000"), ("d", "₹ 2,00,000", "₹ 2,00,000")], "c", "Capital = ₹5,00,000 − ₹2,00,000 = ₹3,00,000.", "முதல் = ₹5,00,000 − ₹2,00,000 = ₹3,00,000.", "5,00,000 - 2,00,000 = ₹3,00,000!", 2),
        mcq_row(2023, 4, "Financial Statement Analysis", 'The term "fund" refers to :', "நிதி என்னும் சொல் குறிப்பிடுவது :", [("a", "Fixed Assets", "நிலைச் சொத்துகள்"), ("b", "Current Liabilities", "நடப்புப் பொறுப்புகள்"), ("c", "Non-current Assets", "நீண்டகாலச் சொத்துகள்"), ("d", "Working Capital", "நடைமுறை முதல்")], "d", '"Fund" refers to Working Capital.', "நிதி என்பது நடைமுறை முதலைக் குறிக்கும்.", "Fund = Working Capital!", 2, "term_fund"),
        mcq_row(2023, 5, "Goodwill", "Which of the following statement is true ?", "பின்வரும் வாக்கியங்களில் எது சரியானது ?", [("a", "Goodwill is a fictitious asset", "நற்பெயர் ஒரு கற்பனைச் சொத்து"), ("b", "Goodwill is an intangible asset", "நற்பெயர் ஒரு புலனாகாச் சொத்து"), ("c", "Goodwill cannot be acquired", "நற்பெயரினை வாங்க முடியாது"), ("d", "Goodwill is a current asset", "நற்பெயர் ஒரு நடப்புச் சொத்து")], "b", "Goodwill is an intangible fixed asset.", "நற்பெயர் ஒரு புலனாகாச் சொத்து (Intangible asset).", "Goodwill kannuku theriyadha intangible asset!", 3),
        mcq_row(2023, 6, "Financial Statement Analysis", "In a Common-size Balance Sheet, if the percentage of non-current Asset is 85, what would be the percentage of Current Assets ?", "ஒரு பொது அளவு இருப்புநிலைக் குறிப்பில், நீண்டகாலச் சொத்துகளின் சதவீதம் 85 எனில், நடப்புச் சொத்துகளின் சதவீதம் எவ்வளவு ?", [("a", "15", "15"), ("b", "185", "185"), ("c", "100", "100"), ("d", "115", "115")], "a", "Total Assets = 100%. Current Assets = 100% − 85% = 15%.", "மொத்த சொத்துகள் = 100%. நடப்புச் சொத்துகள் = 100 − 85 = 15%.", "100% - 85% = 15%!", 3),
        mcq_row(2023, 7, "Ratio Analysis", "Cost of Revenue from operations ₹3,00,000; Inventory in the beginning ₹60,000; Inventory at the close ₹40,000. Inventory turnover ratio is :", "விற்பனை மூலம் பெற்ற வருவாய்க்கான அடக்க விலை ₹3,00,000; தொடக்க சரக்கிருப்பு ₹60,000; இறுதி சரக்கிருப்பு ₹40,000 எனில் சரக்கிருப்பு சுழற்சி விகிதம் :", [("a", "6 times", "6 மடங்கு"), ("b", "2 times", "2 மடங்கு"), ("c", "8 times", "8 மடங்கு"), ("d", "3 times", "3 மடங்கு")], "a", "Average Inventory = (60,000 + 40,000)/2 = ₹50,000. Ratio = 3,00,000 / 50,000 = 6 times.", "சராசரி சரக்கிருப்பு = ₹50,000. விகிதம் = 3,00,000 / 50,000 = 6 மடங்கு.", "Avg Inventory = 50,000. 3,00,000 / 50,000 = 6 times!", 3),
        mcq_row(2023, 8, "Company Accounts", "After the Forfeited shares are Reissued, the balance in the Forfeited shares account should be transferred to :", "ஒறுப்பிழப்பு செய்த பங்குகளை, மறுவெளியீடு செய்த பிறகு, பங்கு ஒறுப்பிழப்புக் கணக்கின் இருப்பு மாற்றப்படுவது :", [("a", "Securities Premium account", "பத்திர முனைமக் கணக்கிற்கு"), ("b", "General Reserve account", "பொதுக் காப்பு கணக்கிற்கு"), ("c", "Surplus account", "உபரி கணக்கிற்கு"), ("d", "Capital Reserve account", "முதலினக் காப்பு கணக்கிற்கு")], "d", "Profit on reissue of forfeited shares is transferred to Capital Reserve A/c.", "மறுவெளியீட்டிற்குப் பின் உள்ள இருப்பு முதலினக் காப்பு கணக்கிற்கு மாற்றப்படும்.", "Forfeited shares reissue panna piragu balance Capital Reserve A/c-ku pogum!", 4),
        mcq_row(2023, 9, "Computerised Accounting", "Function key F11 is used for :", "F11 சாவியின் பயன்பாடு :", [("a", "Company Configuration", "நிறுவன கட்டமைப்பு"), ("b", "Company Features", "நிறுவனப் பண்புக்கூறுகள்"), ("c", "Statutory and Taxation features", "சட்டம் மற்றும் வரிவிதிப்பு பண்புக்கூறுகள்"), ("d", "Accounting Vouchers", "கணக்கியல் சான்றாவணங்கள்")], "b", "F11 opens Company Features in Tally.", "Tally-ல் F11 நிறுவனப் பண்புக்கூறுகளைத் திறக்கும்.", "F11 = Company Features!", 4, "f11_company_features"),
        mcq_row(2023, 10, "Retirement of a Partner", "On retirement of a partner, General Reserve is transferred to the :", "கூட்டாளி விலகலின்போது பொது காப்பு மாற்றப்படுவது :", [("a", "Capital account of the continuing partners", "தொடரும் கூட்டாளிகளின் முதல் கணக்கிற்கு"), ("b", "Capital account of all the partners", "அனைத்து கூட்டாளிகளின் முதல் கணக்கிற்கு"), ("c", "Memorandum Revaluation account", "நினைவுக் குறிப்பு மறுமதிப்பீட்டு கணக்கிற்கு"), ("d", "Revaluation account", "மறுமதிப்பீட்டுக் கணக்கிற்கு")], "b", "General Reserve is transferred to Capital accounts of all the partners in their old ratio.", "பொதுக்காப்பு அனைத்து கூட்டாளிகளின் முதல் கணக்கிற்கு மாற்றப்படும்.", "General Reserve all partners capital account-ku pogum!", 4, "general_reserve_retirement"),
        mcq_row(2023, 11, "Not-for-Profit Organisation", "There are 300 members in a club each paying ₹100 as annual subscription. Subscription due but not received for the Current Year is ₹200. Subscription received in advance is ₹300. Find out the amount of subscription to be shown in Income & Expenditure account.", "ஒரு மன்றத்தில் உள்ள 300 உறுப்பினர்கள் ஆண்டு சந்தாவாக ₹100 செலுத்துகின்றனர். நடப்பாண்டில் பெறப்படாதது ₹200. முன்கூட்டி பெற்றது ₹300. வருவாய் செலவினக் கணக்கில் காட்டப்பட வேண்டியது:", [("a", "₹ 29,900", "₹ 29,900"), ("b", "₹ 30,000", "₹ 30,000"), ("c", "₹ 30,100", "₹ 30,100"), ("d", "₹ 30,700", "₹ 30,700")], "b", "Total due for the year = 300 × ₹100 = ₹30,000 (outstanding & advance are already adjusted in total due).", "நடப்பாண்டிற்கான மொத்த சந்தா = 300 × ₹100 = ₹30,000.", "300 members × ₹100 = ₹30,000 dhaan annual income!", 5),
        mcq_row(2023, 12, "Ratio Analysis", "Debt Equity ratio is a measure of :", "புற அக பொறுப்புகள் விகிதம் அளவிடுவது :", [("a", "Profitability", "இலாபம் ஈட்டும் திறன்"), ("b", "Short term solvency", "குறுகிய கால கடன் தீர்க்கும் திறன்"), ("c", "Efficiency", "செயல்திறன்"), ("d", "Long term solvency", "நீண்ட கால கடன் தீர்க்கும் திறன்")], "d", "Debt Equity ratio measures long-term solvency.", "புற அக பொறுப்பு விகிதம் நீண்ட கால கடன் தீர்க்கும் திறனை அளவிடும்.", "Debt Equity Ratio = Long term solvency!", 5, "debt_equity_solvency"),
        mcq_row(2023, 13, "Computerised Accounting", "Contra Voucher is used for :", "எதிர்ப்பதிவு சான்றாவணம் எதற்காகப் பயன்படுத்தப்படுகிறது ?", [("a", "Reports", "அறிக்கைகள்"), ("b", "Master entry", "தலைமைப் பதிவு"), ("c", "Credit purchase of assets", "சொத்துகள் கடனுக்கு வாங்கியது"), ("d", "Withdrawal of cash from bank for office use", "அலுவலக பயன்பாட்டிற்காக வங்கியில் இருந்து எடுத்த ரொக்கம்")], "d", "Contra Voucher (F4) records cash-bank transfers such as withdrawing cash from bank for office use.", "அலுவலக பயன்பாட்டிற்கு வங்கியிலிருந்து ரொக்கம் எடுப்பது எதிர்ப்பதிவு சான்றாவணத்தில் பதியப்படும்.", "Bank-la irundhu cash edutha Contra Voucher!", 5, "contra_voucher"),
        mcq_row(2023, 14, "Admission & Retirement", "On Revaluation, the increase in the value of assets leads to :", "மறுமதிப்பீட்டில் சொத்துகளின் மதிப்பு உயர்வது :", [("a", "Loss", "நட்டம்"), ("b", "Expense", "செலவு"), ("c", "Gain", "ஆதாயம்"), ("d", "None of these", "இவற்றுள் எதுவுமில்லை")], "c", "Increase in value of assets is a Gain.", "சொத்துகளின் மதிப்பு உயர்வது ஆதாயம்.", "Asset value increase aana Gain!", 6, "revaluation_asset_gain"),
        mcq_row(2023, 15, "Incomplete Records", "The Excess of Assets over Capital is :", "முதலைக் காட்டிலும் மிகுதியாக உள்ள சொத்துகள் :", [("a", "Liabilities", "பொறுப்புகள்"), ("b", "Loss", "நட்டம்"), ("c", "Profit", "இலாபம்"), ("d", "Cash", "ரொக்கம்")], "a", "Since Assets = Capital + Liabilities, Assets − Capital = Liabilities.", "சொத்துகள் − முதல் = பொறுப்புகள்.", "Assets - Capital = Liabilities!", 6),
        mcq_row(2023, 16, "Not-for-Profit Organisation", "Find the odd one out from the following.", "பின்வருவனவற்றுள் வேறுபட்ட ஒன்றைத் தேர்ந்தெடுக்கவும்.", [("a", "Audit fees", "தணிக்கைக் கட்டணம்"), ("b", "Electricity charges", "மின் கட்டணம்"), ("c", "Life membership fees", "ஆயுள் உறுப்பினர் கட்டணம்"), ("d", "Telephone charges", "தொலைபேசிக் கட்டணம்")], "c", "Life membership fees is a Capital Receipt, whereas the other three are Revenue Expenses.", "ஆயுள் உறுப்பினர் கட்டணம் முதலின வரவு; மற்ற மூன்றும் வருவாயினச் செலவுகள்.", "Life membership fees mattum Capital Receipt, matha ellam regular expenses!", 6),
        mcq_row(2023, 17, "Retirement of a Partner", "If the final amount due to a retiring partner is not paid immediately, it is transferred to :", "விலகும் கூட்டாளிக்குரிய தீர்வுத்தொகை உடனடியாக செலுத்தாதபோது, அது மாற்றப்படும் கணக்கு :", [("a", "Retiring partner's Loan A/c", "விலகும் கூட்டாளியின் கடன் க/கு"), ("b", "Bank A/c", "வங்கி க/கு"), ("c", "Other partners' Capital A/c", "பிற கூட்டாளிகளின் முதல் க/கு"), ("d", "Retiring partner's Capital A/c", "விலகும் கூட்டாளியின் முதல் க/கு")], "a", "Unpaid balance of retiring partner is transferred to Retiring partner's Loan A/c.", "உடனே செலுத்தாத தொகை விலகும் கூட்டாளியின் கடன் கணக்கிற்கு மாற்றப்படும்.", "Udaney pay pannalana Retiring partner's Loan A/c-ku pogum!", 6, "retiring_partner_loan"),
        mcq_row(2023, 18, "Admission of a Partner", "At the time of admission, the goodwill brought by the new partner may be credited to the Capital accounts of :", "கூட்டாளி சேர்ப்பின் போது புதிய கூட்டாளி நற்பெயருக்காகக் கொண்டு வரும் தொகை யாருடைய முதல் கணக்கில் வரவு வைக்கப்பட வேண்டும் ?", [("a", "the new partner", "புதிய கூட்டாளி"), ("b", "all the partners", "அனைத்து கூட்டாளிகள்"), ("c", "the sacrificing partners", "தியாகம் செய்த கூட்டாளிகள்"), ("d", "the old partners", "பழைய கூட்டாளிகள்")], "c", "Goodwill brought by new partner is credited to sacrificing partners in sacrificing ratio.", "தியாகும் செய்த கூட்டாளிகளின் முதல் கணக்கில் வரவு வைக்கப்படும்.", "New partner kondu vara goodwill Sacrificing partners-ku pogum!", 7, "goodwill_sacrificing"),
        mcq_row(2023, 19, "Partnership Fundamentals", "Which of the following is shown in Profit and Loss Appropriation account ?", "பின்வருவனவற்றில் எது இலாப நட்டப் பகிர்வு கணக்கில் காட்டப்படும் ?", [("a", "Partner's salary", "கூட்டாளியின் ஊதியம்"), ("b", "Office expenses", "அலுவலகச் செலவுகள்"), ("c", "Interest on bank loan", "வங்கிக்கடன் மீதான வட்டி"), ("d", "Salary of staff", "பணியாளர் ஊதியம்")], "a", "Partner's salary is shown in P&L Appropriation A/c.", "கூட்டாளியின் ஊதியம் இலாப நட்டப் பகிர்வு கணக்கில் காட்டப்படும்.", "Partner's salary mattum P&L Appropriation A/c!", 7, "pl_appropriation_salary"),
        mcq_row(2023, 20, "Goodwill", "When the average profit is ₹50,000 and the normal profit is ₹40,000, Super Profit is :", "சராசரி இலாபம் ₹50,000 மற்றும் சாதாரண இலாபம் ₹40,000 ஆக இருக்கும்போது, உயர் இலாபம் :", [("a", "₹ 10,000", "₹ 10,000"), ("b", "₹ 25,000", "₹ 25,000"), ("c", "₹ 15,000", "₹ 15,000"), ("d", "₹ 5,000", "₹ 5,000")], "a", "Super Profit = ₹50,000 − ₹40,000 = ₹10,000.", "உயர் இலாபம் = ₹50,000 − ₹40,000 = ₹10,000.", "50,000 - 40,000 = ₹10,000!", 7, "super_profit_calc"),
    ]


def get_2024_mcqs() -> list[dict]:
    return [
        mcq_row(2024, 1, "Company Accounts", "The amount received over and above the par value is credited to :", "முகமதிப்பை விட அதிகமாக பெற்ற தொகை வரவு வைக்கப்படும் கணக்கு :", [("a", "Share capital account", "பங்கு முதல் கணக்கு"), ("b", "Securities premium account", "பத்திர முனைமக் கணக்கு"), ("c", "Forfeited shares account", "பங்கு ஒறுப்பிழப்புக் கணக்கு"), ("d", "Calls in advance account", "அழைப்பு முன்பணக் கணக்கு")], "b", "Excess over par value is credited to Securities Premium Account.", "பத்திர முனைமக் கணக்கில் வரவு வைக்கப்படும்.", "Face value-a vida extra vaanguna Securities Premium A/c!", 2, "securities_premium"),
        mcq_row(2024, 2, "Goodwill", "Goodwill which cannot be recorded in the books of accounts :", "கணக்கேடுகளில் பதிவு செய்யப்படாத நற்பெயர் :", [("a", "Self generated goodwill", "தன்னுருவாக்கப்பட்ட நற்பெயர்"), ("b", "Acquired goodwill", "பெறப்பட்ட நற்பெயர்"), ("c", "Purchased goodwill", "வாங்கப்பட்ட நற்பெயர்"), ("d", "None of these", "மேற்கண்ட எதுவுமில்லை")], "a", "As per AS-26, self-generated goodwill is not recorded in books.", "தன்னுருவாக்கப்பட்ட நற்பெயர் கணக்கேடுகளில் பதிவு செய்யப்படாது.", "Self generated goodwill books-la record panna koodaadhu!", 2),
        mcq_row(2024, 3, "Ratio Analysis", "Current liabilities ₹40,000; Current assets ₹1,00,000; Inventory ₹20,000. Quick ratio is :", "நடப்புப் பொறுப்பு ₹40,000; நடப்புச் சொத்து ₹1,00,000; சரக்கிருப்பு ₹20,000 எனில் விரைவு விகிதம் :", [("a", "2 : 1", "2 : 1"), ("b", "1 : 1", "1 : 1"), ("c", "1 : 2", "1 : 2"), ("d", "2.5 : 1", "2.5 : 1")], "a", "Quick Assets = 1,00,000 − 20,000 = ₹80,000. Quick Ratio = 80,000 / 40,000 = 2 : 1.", "விரைவு சொத்து = 80,000. விரைவு விகிதம் = 80,000 / 40,000 = 2 : 1.", "Quick Assets = 1,00,000 - 20,000 = 80,000. 80,000 / 40,000 = 2 : 1!", 2),
        mcq_row(2024, 4, "Admission & Retirement", "Revaluation A/c is a :", "மறுமதிப்பீட்டுக் கணக்கு ஒரு :", [("a", "Personal A/c", "ஆள்சார் க/கு"), ("b", "Real A/c", "சொத்து க/கு"), ("c", "Impersonal A/c", "ஆள்சாரா க/கு"), ("d", "Nominal A/c", "பெயரளவு க/கு")], "d", "Revaluation A/c is a Nominal Account.", "மறுமதிப்பீட்டுக் கணக்கு ஒரு பெயரளவு கணக்கு.", "Revaluation A/c = Nominal A/c!", 2, "revaluation_nominal"),
        mcq_row(2024, 5, "Partnership Fundamentals", "When fixed capital method is adopted by a partnership firm, which of the following items will appear in capital account ?", "நிலைமுதல் முறை பின்பற்றப்படும் போது, பின்வருவனவற்றுள் எது முதல் கணக்கில் காட்டப்படும் ?", [("a", "Interest on drawings", "எடுப்புகள் மீது வட்டி"), ("b", "Additional capital introduced", "கூடுதல் முதல் கொண்டு வந்தது"), ("c", "Share of profit", "இலாபப் பகிர்வு"), ("d", "Interest on capital", "முதல் மீது வட்டி")], "b", "Under fixed capital method, only opening/closing capital and additional capital/permanent withdrawal appear in Capital A/c.", "நிலைமுதல் முறையில் கூடுதல் முதல் கொண்டு வந்தது முதல் கணக்கில் காட்டப்படும்.", "Fixed capital method-la Additional capital mattum Capital A/c-la varum, mathadhu Current A/c!", 2),
        mcq_row(2024, 6, "Admission of a Partner", "James and Kamal are sharing profits and losses in the ratio of 5 : 3. They admit Sunil as a partner giving him 1/5 share of profits. Find out the Sacrificing ratio.", "ஜேம்ஸ் மற்றும் கமல் 5:3 விகிதத்தில் பகிர்கின்றனர். சுனில் 1/5 பங்கிற்கு சேர்க்கப்படுகிறார். தியாக விகிதம் காண்க.", [("a", "5 : 3", "5 : 3"), ("b", "1 : 3", "1 : 3"), ("c", "3 : 5", "3 : 5"), ("d", "3 : 1", "3 : 1")], "a", "When new partner's share is given without sacrifice details, sacrificing ratio equals old ratio = 5 : 3.", "தியாகப் பங்கு கொடுக்கப்படாதபோது பழைய விகிதமே (5:3) தியாக விகிதம்.", "Sacrifice ratio kudukkala na Old ratio (5:3) dhaan Sacrificing ratio!", 3),
        mcq_row(2024, 7, "Goodwill", "Identify the incorrect pair.", "சரியற்ற இணையினை அடையாளம் காணவும்.", [("a", "Goodwill under Annuity method = Average profit × Present value annuity factor", "ஆண்டுத் தொகை முறையில் நற்பெயர் = சராசரி இலாபம் × த.மதிப்பு"), ("b", "Goodwill under Average profit method = Average profit × Number of years of purchase", "சராசரி இலாப முறையில் நற்பெயர் = சராசரி இலாபம் × கொள்முதல் ஆண்டுகள்"), ("c", "Goodwill under weighted average profit method = Weighted average profit × Number of years of purchase", "கூட்டு சராசரி முறையில் நற்பெயர்"), ("d", "Goodwill under Super profit method = Super profit × Number of years of purchase", "உயர் இலாப முறையில் நற்பெயர்")], "a", "Under Annuity method, Goodwill = Super profit × Present value annuity factor (NOT Average profit).", "ஆண்டுத்தொகை முறையில் உயர் இலாபம் × ஆண்டுத்தொகை காரணி (சராசரி இலாபம் அல்ல).", "Annuity method-la Super Profit × Annuity factor varanum, Average profit illa!", 3),
        mcq_row(2024, 8, "Not-for-Profit Organisation", "Choose the incorrect pair.", "பொருந்தாத இணையைத் தேர்ந்தெடுக்கவும்.", [("a", "Sale of old sports materials - Capital receipt", "பழைய விளையாட்டுப் பொருட்கள் விற்றது - முதலின வரவு"), ("b", "General donation - Revenue receipt", "பொது நன்கொடை - வருவாயின வரவு"), ("c", "Subscription for billiards - Revenue receipt", "பில்லியர்ட்ஸ் சந்தா - வருவாயின வரவு"), ("d", "Specific donation - Capital receipt", "குறிப்பிட்ட நன்கொடை - முதலின வரவு")], "a", "Sale of old sports materials is a Revenue receipt (not Capital receipt).", "பழைய விளையாட்டுப் பொருட்கள் விற்றது ஒரு வருவாயின வரவு.", "Old sports materials vithadhu Revenue receipt — Capital receipt illa!", 3),
        mcq_row(2024, 9, "Financial Statement Analysis", "Expenses for a business for the first year were ₹80,000. In the second year, it was increased to ₹88,000. What is the trend percentage in the second year ?", "முதலாம் ஆண்டு செலவு ₹80,000. இரண்டாம் ஆண்டில் ₹88,000 ஆக அதிகரித்தது. இரண்டாம் ஆண்டின் போக்கு விகிதம் என்ன ?", [("a", "90%", "90%"), ("b", "10%", "10%"), ("c", "11%", "11%"), ("d", "110%", "110%")], "d", "Trend % = (88,000 / 80,000) × 100 = 110%.", "போக்கு விகிதம் = (88,000 / 80,000) × 100 = 110%.", "(88,000 / 80,000) × 100 = 110%!", 4),
        mcq_row(2024, 10, "Retirement of a Partner", "A, B and C are partners sharing profits in the ratio of 2 : 2 : 1. On retirement of B, goodwill of the firm was valued as ₹30,000. Find the contribution of A and C to compensate B.", "A, B, C 2:2:1 விகிதத்தில் பகிர்கின்றனர். B விலகலின்போது நற்பெயர் ₹30,000. B-க்கு A மற்றும் C வழங்கும் தொகை :", [("a", "₹10,000 and ₹20,000", "₹10,000 மற்றும் ₹20,000"), ("b", "₹20,000 and ₹10,000", "₹20,000 மற்றும் ₹10,000"), ("c", "₹15,000 and ₹15,000", "₹15,000 மற்றும் ₹15,000"), ("d", "₹8,000 and ₹4,000", "₹8,000 மற்றும் ₹4,000")], "d", "B's share of goodwill = 30,000 × 2/5 = ₹12,000. A and C share it in gaining ratio 2 : 1 → A = ₹8,000, C = ₹4,000.", "B-ன் பங்கு = ₹12,000. A மற்றும் C 2:1 விகிதத்தில் = ₹8,000 மற்றும் ₹4,000.", "B share = 30,000 × 2/5 = ₹12,000. A & C 2:1 ratio-la tharuvanga -> ₹8,000 & ₹4,000!", 4),
        mcq_row(2024, 11, "Incomplete Records", "The amount of capital of the proprietor, if his Assets are ₹85,000 and Liabilities are ₹21,000 :", "சொத்துகள் ₹85,000 மற்றும் பொறுப்புகள் ₹21,000 எனில் முதல் தொகை :", [("a", "₹ 21,000", "₹ 21,000"), ("b", "₹ 85,000", "₹ 85,000"), ("c", "₹ 64,000", "₹ 64,000"), ("d", "₹ 1,06,000", "₹ 1,06,000")], "c", "Capital = ₹85,000 − ₹21,000 = ₹64,000.", "முதல் = ₹85,000 − ₹21,000 = ₹64,000.", "85,000 - 21,000 = ₹64,000!", 4),
        mcq_row(2024, 12, "Retirement of a Partner", "On retirement of a partner from a partnership firm, accumulated profits and losses are distributed to the partners on the basis of :", "கூட்டாளி விலகலின் போது பகிர்ந்து தரா இலாப நட்டங்கள் பகிரப்படுவது :", [("a", "Gaining ratio", "ஆதாய விகிதம்"), ("b", "New profit sharing ratio", "புதிய இலாபப்பகிர்வு விகிதம்"), ("c", "Sacrificing ratio", "தியாக விகிதம்"), ("d", "Old profit sharing ratio", "பழைய இலாபப்பகிர்வு விகிதம்")], "d", "Accumulated profits and losses are distributed in Old profit sharing ratio.", "பழைய இலாபப்பகிர்வு விகிதத்தில் பகிரப்படும்.", "Accumulated profits pazhaya ratio (Old ratio)-la dhaan distribute pannuvanga!", 4),
        mcq_row(2024, 13, "Incomplete Records", "The amount of credit sales can be computed from :", "கடன் விற்பனைத் தொகை கணக்கிட தயாரிக்கப்படுவது :", [("a", "Bills receivable account", "பெறுதற்குரிய மாற்றுச்சீட்டு கணக்கு"), ("b", "Total debtors account", "மொத்தக் கடனாளிகள் கணக்கு"), ("c", "Bills payable account", "செலுத்தற்குரிய மாற்றுச்சீட்டு கணக்கு"), ("d", "Total creditors account", "மொத்தக் கடனீந்தோர் கணக்கு")], "b", "Credit sales is the balancing figure in Total Debtors Account.", "மொத்தக் கடனாளிகள் கணக்கிலிருந்து கடன் விற்பனை காணப்படும்.", "Credit sales = Total Debtors A/c!", 5),
        mcq_row(2024, 14, "Not-for-Profit Organisation", "Income and Expenditure Account is prepared to find out :", "வருவாய் மற்றும் செலவினக் கணக்கு தயாரிக்கப்படுவதன் மூலம் கண்டறியப்படுவது :", [("a", "Surplus or deficit", "உபரி அல்லது பற்றாக்குறை"), ("b", "Profit or loss", "இலாபம் அல்லது நட்டம்"), ("c", "Financial position", "நிதிநிலை"), ("d", "Cash and Bank balance", "ரொக்கம் மற்றும் வங்கி இருப்பு")], "a", "Income and Expenditure Account finds Surplus or deficit.", "உபரி அல்லது பற்றாக்குறை கண்டறியப்படுகிறது.", "Income & Expenditure A/c -> Surplus or Deficit!", 5, "ie_surplus_deficit"),
        mcq_row(2024, 15, "Ratio Analysis", "To test the liquidity of a concern, which of the following ratios are useful ? (i) Quick ratio (ii) Net profit ratio (iii) Debt-equity ratio (iv) Current ratio", "நீர்மைத்தன்மையை சோதிக்க எந்த விகிதங்கள் பயன்படுகிறது ? (i) விரைவு விகிதம் (ii) நிகர இலாப விகிதம் (iii) புற அக பொறுப்புகள் விகிதம் (iv) நடப்பு விகிதம்", [("a", "(ii) and (iii)", "(ii) மற்றும் (iii)"), ("b", "(i) and (ii)", "(i) மற்றும் (ii)"), ("c", "(ii) and (iv)", "(ii) மற்றும் (iv)"), ("d", "(i) and (iv)", "(i) மற்றும் (iv)")], "d", "Current ratio and Quick ratio are Liquidity ratios.", "விரைவு விகிதம் (i) மற்றும் நடப்பு விகிதம் (iv) நீர்மைத்தன்மை விகிதங்கள்.", "Liquidity check panna Quick ratio (i) & Current ratio (iv) use pannuvom!", 5),
        mcq_row(2024, 16, "Not-for-Profit Organisation", "Subscription due but not received for the current year is :", "நடப்பாண்டில் பெறவேண்டிய சந்தா இன்னும் பெறாதது :", [("a", "An Expense", "ஒரு செலவு"), ("b", "An Asset", "ஒரு சொத்து"), ("c", "An item to be ignored", "தவிர்க்கப்பட வேண்டிய ஒன்று"), ("d", "A Liability", "ஒரு பொறுப்பு")], "b", "Outstanding subscription is income receivable, hence An Asset.", "பெற வேண்டிய சந்தா ஒரு சொத்து ஆகும்.", "Varavendiya cash (outstanding income) business-ku Asset!", 5),
        mcq_row(2024, 17, "Financial Statement Analysis", "Which of the following is not a tool of financial statement analysis ?", "பின்வருவனவற்றில் எது நிதிநிலைப் பகுப்பாய்வின் ஒரு கருவி அல்ல ?", [("a", "Comparative statement", "ஒப்பீட்டு அறிக்கை"), ("b", "Trend analysis", "போக்குப் பகுப்பாய்வு"), ("c", "Standard costing", "நிர்ணயிக்கப்பட்ட அடக்கவிலையியல்"), ("d", "Common size statement", "பொது அளவு அறிக்கை")], "c", "Standard costing is a cost accounting technique, not a financial statement analysis tool.", "நிர்ணயிக்கப்பட்ட அடக்கவிலையியல் நிதிநிலைப் பகுப்பாய்வு கருவி அல்ல.", "Standard costing cost accounting tool — financial statement tool illa!", 6),
        mcq_row(2024, 18, "Company Accounts", "That part of share capital which can be called up only on the winding up of a company is called as :", "நிறுமக் கலைப்பின்போது மட்டுமே அழைக்கப்படக்கூடிய பங்கு முதலின் ஒரு பகுதி :", [("a", "Capital Reserve", "முதலினக் காப்பு"), ("b", "Authorised capital", "அங்கீகரிக்கப்பட்ட முதல்"), ("c", "Reserve capital", "காப்பு முதல்"), ("d", "Called up capital", "அழைக்கப்பட்ட முதல்")], "c", "Reserve capital is called up only on winding up.", "காப்பு முதல் கலைப்பின் போது மட்டுமே அழைக்கப்படும்.", "Winding up appo mattum call panradhu Reserve Capital!", 6, "reserve_capital"),
        mcq_row(2024, 19, "Computerised Accounting", "The key used for closing Tally is :", "Tally -ல் இருந்து வெளியேறுவதற்குப் பயன்படுத்தும் சாவி :", [("a", "Ctrl+Z", "Ctrl+Z"), ("b", "Ctrl+P", "Ctrl+P"), ("c", "Ctrl+Q", "Ctrl+Q"), ("d", "Ctrl+X", "Ctrl+X")], "c", "Ctrl+Q quits/closes Tally.", "Ctrl+Q Tally-ல் இருந்து வெளியேற பயன்படுகிறது.", "Quit = Ctrl+Q!", 6),
        mcq_row(2024, 20, "Computerised Accounting", "₹25,000 withdrawn from bank for office use. In which voucher type, this transaction will be recorded ?", "அலுவலக பயன்பாட்டிற்காக ₹25,000 வங்கியிலிருந்து எடுக்கப்பட்டது. எந்த வகை சான்றாவணத்தில் பதியப்படும் ?", [("a", "Payment voucher", "செலுத்தல் சான்றாவணம்"), ("b", "Contra voucher", "எதிர்ப்பதிவு சான்றாவணம்"), ("c", "Sales voucher", "விற்பனை சான்றாவணம்"), ("d", "Receipt voucher", "பெறுதல் சான்றாவணம்")], "b", "Bank-to-cash withdrawal for office use is recorded in Contra Voucher.", "எதிர்ப்பதிவு சான்றாவணத்தில் (Contra voucher) பதியப்படும்.", "Bank-la irundhu office-ku cash edutha Contra voucher!", 6, "contra_voucher"),
    ]


def get_2025_mcqs() -> list[dict]:
    return [
        mcq_row(2025, 1, "Admission of a Partner", "Select the odd one out.", "பொருந்தாத ஒன்றை தேர்ந்தெடுக்கவும்.", [("a", "Revaluation Profit", "மறுமதிப்பீட்டு இலாபம்"), ("b", "Investment fluctuation fund", "முதலீட்டு மாறுபடும் நிதி"), ("c", "Goodwill brought by new partner", "புதிய கூட்டாளி கொண்டு வந்த நற்பெயர்"), ("d", "Accumulated Loss", "பகிர்ந்தளிக்கப்படாத நட்டம்")], "d", "Accumulated Loss is debited to partners, whereas the other three are credited.", "பகிர்ந்தளிக்கப்படாத நட்டம் பற்று வைக்கப்படும்; மற்ற மூன்றும் வரவு வைக்கப்படும்.", "Accumulated Loss mattum debit (loss), matha moonum credit (gain)!", 2),
        mcq_row(2025, 2, "Partnership Fundamentals", "As per the Indian Partnership Act, 1932, the rate of interest allowed on loans advanced by Partners is :", "கூட்டாளிகளிடமிருந்து நிறுவனம் கடன்கள் பெற்றிருந்தால், இந்திய கூட்டாண்மைச் சட்டம், 1932-ன் படி வழங்கப்படும் வட்டி வீதம் :", [("a", "6% per annum", "ஆண்டுக்கு 6%"), ("b", "12% per annum", "ஆண்டுக்கு 12%"), ("c", "8% per annum", "ஆண்டுக்கு 8%"), ("d", "5% per annum", "ஆண்டுக்கு 5%")], "a", "6% per annum under Sec 13(d).", "ஆண்டுக்கு 6% வட்டி.", "Partner loan interest = 6% p.a.!", 2, "partner_loan_6pct"),
        mcq_row(2025, 3, "Incomplete Records", "Closing balance of debtors ₹20,000, Cash received ₹1,40,000, Credit sales ₹1,20,000. Opening balance of debtors :", "கடனாளிகள் இறுதி இருப்பு ₹20,000, பெற்ற ரொக்கம் ₹1,40,000, கடன் விற்பனை ₹1,20,000. கடனாளிகள் தொடக்க இருப்பு :", [("a", "₹ 20,000", "₹ 20,000"), ("b", "₹ 30,000", "₹ 30,000"), ("c", "₹ 40,000", "₹ 40,000"), ("d", "₹ 1,30,000", "₹ 1,30,000")], "c", "Credit side = 1,40,000 + 20,000 = ₹1,60,000. Opening Debtors = 1,60,000 − 1,20,000 = ₹40,000.", "வரவு மொத்தம் = ₹1,60,000. தொடக்க இருப்பு = 1,60,000 − 1,20,000 = ₹40,000.", "1,40,000 + 20,000 - 1,20,000 = ₹40,000!", 2),
        mcq_row(2025, 4, "Retirement of a Partner", "A, B and C are partners sharing profits in the ratio of 4 : 2 : 3. C retires. The new profit sharing ratio between A and B will be :", "A, B மற்றும் C 4:2:3 என்ற விகிதத்தில் பகிர்கின்றனர். C விலகுகிறார். A மற்றும் B-யின் புதிய இலாபப் பகிர்வு விகிதம் :", [("a", "3 : 4", "3 : 4"), ("b", "2 : 1", "2 : 1"), ("c", "4 : 3", "4 : 3"), ("d", "1 : 2", "1 : 2")], "b", "Remaining ratio between A and B = 4 : 2 = 2 : 1.", "A மற்றும் B விகிதம் = 4 : 2 = 2 : 1.", "C (3) pona piragu A & B = 4 : 2 = 2 : 1!", 2),
        mcq_row(2025, 5, "Financial Statement Analysis", "Revenue from operations ₹4,00,000, Cost of revenue from operations ₹1,50,000, Administration expenses ₹50,000 and Selling expenses ₹8,500. The Net Profit is :", "விற்பனை வருவாய் ₹4,00,000, அடக்கவிலை ₹1,50,000, நிர்வாகச் செலவு ₹50,000, விற்பனைச் செலவு ₹8,500 எனில் நிகர இலாபம் :", [("a", "₹ 1,91,500", "₹ 1,91,500"), ("b", "₹ 4,00,000", "₹ 4,00,000"), ("c", "₹ 2,00,000", "₹ 2,00,000"), ("d", "₹ 1,50,000", "₹ 1,50,000")], "a", "Net Profit = 4,00,000 − (1,50,000 + 50,000 + 8,500) = ₹1,91,500.", "நிகர இலாபம் = 4,00,000 − 2,08,500 = ₹1,91,500.", "4,00,000 - 1,50,000 - 50,000 - 8,500 = ₹1,91,500!", 3),
        mcq_row(2025, 6, "Computerised Accounting", "Contra Voucher is used for :", "எதிர்ப்பதிவு சான்றாவணம் எதற்காகப் பயன்படுத்தப்படுகிறது ?", [("a", "Credit purchase of assets", "சொத்துகள் கடனுக்கு வாங்கியது"), ("b", "Master entry", "தலைமைப் பதிவு"), ("c", "Withdrawal of cash from bank for office use", "அலுவலக பயன்பாட்டிற்காக வங்கியில் இருந்து எடுத்த ரொக்கம்"), ("d", "Reports", "அறிக்கைகள்")], "c", "Contra Voucher is used for withdrawal of cash from bank for office use.", "வங்கியிலிருந்து அலுவலக பயன்பாட்டிற்காக ரொக்கம் எடுத்தல்.", "Bank-la irundhu office-ku cash edutha Contra Voucher!", 3, "contra_voucher"),
        mcq_row(2025, 7, "Company Accounts", "When shares are issued for purchase of assets, the amount should be credited to :", "சொத்துகளை வாங்கி பங்குகள் வெளியிடும் போது, வரவு வைக்கப்படும் கணக்கு :", [("a", "Vendor's A/c", "விற்பனையாளர் க/கு"), ("b", "Sundry Assets A/c", "பற்பல சொத்துகள் க/கு"), ("c", "Share Capital A/c", "பங்கு முதல் க/கு"), ("d", "Bank A/c", "வங்கி க/கு")], "c", "Entry: Vendor's A/c Dr. To Share Capital A/c.", "விற்பனையாளர் க/கு பற்று, பங்கு முதல் க/கு வரவு.", "Shares issue panna Share Capital A/c credit aagum!", 3),
        mcq_row(2025, 8, "Retirement of a Partner", "If the final amount due to a retiring partner is not paid immediately, it is transferred to :", "விலகும் கூட்டாளிக்குரிய தீர்வுத்தொகை உடனடியாக செலுத்தாத போது, அது மாற்றப்படும் கணக்கு :", [("a", "Retiring Partner's Loan A/c", "விலகும் கூட்டாளியின் கடன் க/கு"), ("b", "Bank A/c", "வங்கி க/கு"), ("c", "Other Partner's Capital A/c", "பிற கூட்டாளிகளின் முதல் க/கு"), ("d", "Retiring Partner's Capital A/c", "விலகும் கூட்டாளியின் முதல் க/கு")], "a", "Transferred to Retiring Partner's Loan A/c.", "விலகும் கூட்டாளியின் கடன் கணக்கிற்கு மாற்றப்படும்.", "Udaney pay pannalana Retiring Partner's Loan A/c!", 3, "retiring_partner_loan"),
        mcq_row(2025, 9, "Goodwill", "The average Rate of Return of similar concern is considered as :", "ஒரே வகை நிறுவனங்களின் சராசரி இலாப விகிதமாக கருதப்படுவது :", [("a", "Normal Rate of Return", "சாதாரண இலாப விகிதம்"), ("b", "Expected Rate of Return", "எதிர்நோக்கும் இலாப விகிதம்"), ("c", "Average Profit", "சராசரி இலாபம்"), ("d", "None of these", "இவைகளில் ஏதுமில்லை")], "a", "Average rate of return of similar concerns is Normal Rate of Return.", "சாதாரண இலாப விகிதம் (Normal Rate of Return).", "Similar business-oda average return dhaan Normal Rate of Return!", 4),
        mcq_row(2025, 10, "Computerised Accounting", "Which is not the default group in Tally ?", "Tally-ல் எது முன்கூட்டியே வரையறுக்கப்படாத குழு ?", [("a", "Sales Account", "விற்பனை க/கு"), ("b", "Suspense Account", "அனாமத்து க/கு"), ("c", "Investments Account", "முதலீடுகள் க/கு"), ("d", "Outstanding Expenses Account", "கொடுபட வேண்டிய செலவு க/கு")], "d", "Outstanding Expenses Account is not a predefined primary group in Tally.", "கொடுபட வேண்டிய செலவு க/கு Tally-ல் முன்கூட்டியே உள்ள குழு அல்ல.", "Outstanding Expenses Account default group illa!", 4),
        mcq_row(2025, 11, "Ratio Analysis", "Match List-I with List-II: (1) Current Ratio (2) Net Profit Ratio (3) Debt-Equity Ratio (4) Inventory Turnover Ratio", "பட்டியல்-I மற்றும் II பொருத்துக: (1) நடப்பு விகிதம் (2) நிகர இலாப விகிதம் (3) புற அக பொறுப்புகள் (4) சரக்கிருப்பு சுழற்சி", [("a", "(1)-(iv), (2)-(iii), (3)-(ii), (4)-(i)", "(1)-(iv), (2)-(iii), (3)-(ii), (4)-(i)"), ("b", "(1)-(i), (2)-(iv), (3)-(iii), (4)-(ii)", "(1)-(i), (2)-(iv), (3)-(iii), (4)-(ii)"), ("c", "(1)-(i), (2)-(ii), (3)-(iii), (4)-(iv)", "(1)-(i), (2)-(ii), (3)-(iii), (4)-(iv)"), ("d", "(1)-(iii), (2)-(ii), (3)-(iv), (4)-(i)", "(1)-(iii), (2)-(ii), (3)-(iv), (4)-(i)")], "b", "Current Ratio -> Liquidity (i); Net Profit -> Profitability (iv); Debt-Equity -> Long-term Solvency (iii); Inventory Turnover -> Efficiency (ii).", "நடப்பு -> நீர்மைத்தன்மை, நிகர இலாபம் -> இலாபத்தன்மை, புற அக -> நீண்ட கால திறன், சரக்கிருப்பு -> செயல்திறன்.", "(1)-(i), (2)-(iv), (3)-(iii), (4)-(ii) -> Option (b)!", 4),
        mcq_row(2025, 12, "Company Accounts", "At the time of forfeiture, share capital account is debited with :", "ஒறுப்பிழப்பு செய்யும் போது பங்கு முதல் கணக்கு எதில் பற்று வைக்கப்படுகிறது ?", [("a", "Called up amount", "அழைக்கப்பட்ட தொகை"), ("b", "Face value", "முகமதிப்பு"), ("c", "Paid up amount", "செலுத்தப்பட்ட தொகை"), ("d", "Nominal value", "பெயரளவு மதிப்பு")], "a", "At forfeiture, Share Capital A/c is debited with the Called up amount.", "அழைக்கப்பட்ட தொகையால் பற்று வைக்கப்படும்.", "Forfeiture appo Share Capital A/c Called up amount-la debit aagum!", 5),
        mcq_row(2025, 13, "Partnership Fundamentals", "Choose the incorrect pair: (a) Interest on Capital - Sec 13(c) (b) Remuneration - Sec 13(a) (c) Interest on Drawings - Sec 13(d) (d) Profit Sharing Ratio - Sec 13(b)", "பொருந்தாத ஒன்றை தெரிவு செய்க.", [("a", "Interest on Capital - Sec 13(c)", "முதல் மீது வட்டி - பிரிவு 13(இ)"), ("b", "Remuneration to Partners - Sec 13(a)", "கூட்டாளிகளின் ஊதியம் - பிரிவு 13(அ)"), ("c", "Interest on Drawings - Sec 13(d)", "எடுப்பு மீது வட்டி - பிரிவு 13(ஈ)"), ("d", "Profit Sharing Ratio - Sec 13(b)", "இலாபப் பகிர்வு விகிதம் - பிரிவு 13(ஆ)")], "c", "Sec 13(d) covers Interest on Partner's Loan, not Interest on Drawings.", "பிரிவு 13(ஈ) கடன் மீதான வட்டியைக் குறிக்கும் (எடுப்பு வட்டி அல்ல).", "Sec 13(d) Partner's Loan interest-ku dhaan, Drawings-ku illa!", 5),
        mcq_row(2025, 14, "Not-for-Profit Organisation", "Income and Expenditure account is a :", "வருவாய் மற்றும் செலவினக் கணக்கு ஒரு :", [("a", "Representative Personal A/c", "பிரதிநிதித்துவ ஆள்சார் கணக்கு"), ("b", "Real A/c", "சொத்து கணக்கு"), ("c", "Personal A/c", "ஆள்சார் கணக்கு"), ("d", "Nominal A/c", "பெயரளவுக் கணக்கு")], "d", "Income & Expenditure A/c is a Nominal Account.", "வருவாய் மற்றும் செலவினக் கணக்கு ஒரு பெயரளவுக் கணக்கு.", "Income & Expenditure A/c = Nominal A/c!", 5),
        mcq_row(2025, 15, "Incomplete Records", "The excess of Assets over Liabilities is :", "பொறுப்புகளைக் காட்டிலும் மிகுதியாக உள்ள சொத்துகள் :", [("a", "Loss", "நட்டம்"), ("b", "Cash", "ரொக்கம்"), ("c", "Profit", "இலாபம்"), ("d", "Capital", "முதல்")], "d", "Capital = Assets − Liabilities.", "முதல் = சொத்துகள் − பொறுப்புகள்.", "Assets minus Liabilities = Capital!", 6, "excess_assets_liabilities"),
        mcq_row(2025, 16, "Financial Statement Analysis", "Which one of the following is not a function of Fund Flow analysis ?", "பின்வருவனவற்றில் எது நிதி ஓட்டப் பகுப்பாய்வின் பயன்பாடு அல்ல ?", [("a", "financial planning of a business concern", "நிறுவனத்தின் நிதியியல் திட்டமிடுதல்"), ("b", "liquidity and solvency of a business concern", "நிறுவனத்தின் நீர்மைத் தன்மை மற்றும் கடன் தீர்க்கும் திறன்"), ("c", "preparation of budgets of a business concern", "நிறுவனத்தின் நிதித்திட்ட பட்டியல் தயாரித்தல்"), ("d", "credit worthiness of a business concern", "நிறுவனத்தின் கடன் பெறும் தன்மையை மதிப்பிடுவது")], "c", "Preparation of budgets is not a function of Fund Flow analysis.", "நிதித்திட்ட பட்டியல் தயாரித்தல் நிதி ஓட்டப் பகுப்பாய்வின் பயன்பாடு அல்ல.", "Budget preparation Fund Flow analysis function illa!", 6),
        mcq_row(2025, 17, "Admission of a Partner", "At the time of admission, the Goodwill brought by the new partner may be credited to the Capital accounts of whom ?", "கூட்டாளி சேர்ப்பின் போது புதிய கூட்டாளி நற்பெயருக்காகக் கொண்டு வரும் தொகை யாருடைய முதல் கணக்கில் வரவு வைக்கப்பட வேண்டும் ?", [("a", "The new partner", "புதிய கூட்டாளி"), ("b", "The old partners", "பழைய கூட்டாளிகள்"), ("c", "The Sacrificing partners", "தியாகம் செய்த கூட்டாளிகள்"), ("d", "All the partners", "அனைத்து கூட்டாளிகள்")], "c", "Credited to the Sacrificing partners.", "தியாகம் செய்த கூட்டாளிகளின் முதல் கணக்கில் வரவு வைக்கப்படும்.", "Goodwill Sacrificing partners-ku pogum!", 6, "goodwill_sacrificing"),
        mcq_row(2025, 18, "Not-for-Profit Organisation", "In a club, 200 members pay ₹100 each as annual subscription. Outstanding is ₹500. Subscription in advance is ₹1,000. Subscription to be shown in Income & Expenditure A/c is :", "ஒரு மன்றத்தில் 200 உறுப்பினர்கள் தலா ₹100 சந்தா செலுத்துகின்றனர். பெற வேண்டியது ₹500, முன்கூட்டிப் பெற்றது ₹1,000 எனில் வருவாய் செலவினக் கணக்கில் :", [("a", "₹ 20,000", "₹ 20,000"), ("b", "₹ 20,500", "₹ 20,500"), ("c", "₹ 19,500", "₹ 19,500"), ("d", "₹ 21,000", "₹ 21,000")], "a", "200 × ₹100 = ₹20,000.", "200 × ₹100 = ₹20,000.", "200 × ₹100 = ₹20,000!", 7),
        mcq_row(2025, 19, "Partnership Fundamentals", "Which of the following is shown in Profit and Loss Appropriation account ?", "பின்வருவனவற்றில் எது இலாப நட்டப் பகிர்வு கணக்கில் காட்டப்படும் ?", [("a", "Partner's salary", "கூட்டாளியின் ஊதியம்"), ("b", "Office expenses", "அலுவலகச் செலவுகள்"), ("c", "Interest on bank loan", "வங்கிக்கடன் மீதான வட்டி"), ("d", "Salary of staff", "பணியாளர் ஊதியம்")], "a", "Partner's salary is shown in P&L Appropriation A/c.", "கூட்டாளியின் ஊதியம் இலாப நட்டப் பகிர்வு கணக்கில் காட்டப்படும்.", "Partner's salary P&L Appropriation A/c-la varum!", 7, "pl_appropriation_salary"),
        mcq_row(2025, 20, "Goodwill", "When the average profit is ₹45,000 and normal profit is ₹35,000, Super Profit is :", "சராசரி இலாபம் ₹45,000 மற்றும் சாதாரண இலாபம் ₹35,000 எனில் உயர் இலாபம் :", [("a", "₹ 10,000", "₹ 10,000"), ("b", "₹ 25,000", "₹ 25,000"), ("c", "₹ 15,000", "₹ 15,000"), ("d", "₹ 5,000", "₹ 5,000")], "a", "Super Profit = 45,000 − 35,000 = ₹10,000.", "உயர் இலாபம் = ₹10,000.", "45,000 - 35,000 = ₹10,000!", 7, "super_profit_calc"),
    ]


def get_2025_part2_3_4() -> list[dict]:
    return [
        text_row(2025, 21, "", 2, "Incomplete Records", "From the following details, calculate the missing figure: Capital as on 1st April 2023 ₹40,000; Capital as on 31st March 2024 ₹50,000; Additional Capital introduced ₹7,000; Profit for the year ₹8,000; Drawings during the year = ?", "விடுபட்ட தகவல் காண்க: தொடக்க முதல் ₹40,000, இறுதி முதல் ₹50,000, கூடுதல் முதல் ₹7,000, இலாபம் ₹8,000, எடுப்புகள் = ?", "Drawings = Opening Capital (40,000) + Profit (8,000) + Additional Capital (7,000) − Closing Capital (50,000) = ₹5,000.", "எடுப்புகள் = ₹5,000.", "40,000 + 8,000 + 7,000 - 50,000 = ₹5,000!", None, 8, 2),
        text_row(2025, 22, "", 2, "Partnership Fundamentals", "What is a Partnership Deed ?", "கூட்டாண்மை ஒப்பாவணம் என்றால் என்ன ?", "A partnership deed is a written agreement among partners containing the terms and conditions of the partnership.", "கூட்டாண்மையின் விதிமுறைகளைக் கொண்ட எழுத்துப்பூர்வ ஒப்பந்தம் கூட்டாண்மை ஒப்பாவணம் எனப்படும்.", "Partners ellam sethu ezhudhura written agreement dhaan Partnership Deed.", None, 8, 2),
        text_row(2025, 23, "", 2, "Financial Statement Analysis", "What are Financial Statements ?", "நிதிநிலை அறிக்கைகள் யாவை ?", "Financial statements are the summary statements prepared at the end of the accounting period to show financial performance (Income Statement) and financial position (Balance Sheet).", "கணக்காண்டின் இறுதியில் நிதி செயல்திறன் மற்றும் நிதிநிலையைக் காட்ட தயாரிக்கப்படும் அறிக்கைகள் நிதிநிலை அறிக்கைகள் ஆகும்.", "Year end-la profit/loss & financial position kaatta podura statements dhaan Financial Statements.", None, 8, 2),
        text_row(2025, 24, "", 2, "Ratio Analysis", "Calculate Gross Profit ratio: Revenue from operations ₹2,00,000; Cost of Revenue from operations ₹1,60,000; Purchases ₹1,25,000.", "மொத்த இலாப விகிதம் காண்க: விற்பனை வருவாய் ₹2,00,000; அடக்க விலை ₹1,60,000; கொள்முதல் ₹1,25,000.", "Gross Profit = 2,00,000 − 1,60,000 = ₹40,000. Gross Profit Ratio = (40,000 / 2,00,000) × 100 = 20%.", "மொத்த இலாபம் = ₹40,000. மொத்த இலாப விகிதம் = 20%.", "GP = 2,00,000 - 1,60,000 = 40,000. (40,000 / 2,00,000) × 100 = 20%!", None, 8, 2),
        text_row(2025, 27, "", 2, "Admission of a Partner", "Ananth and Suman are partners sharing profits and losses in the ratio of 3 : 2. They admit Saran for 1/5 share, which he acquires entirely from Ananth. Find out the new Profit Sharing ratio and Sacrificing ratio.", "ஆனந்த் மற்றும் சுமன் 3:2 விகிதத்தில் பகிர்கின்றனர். சரண் 1/5 பங்கிற்கு சேர்க்கப்படுகிறார் (முழுவதும் ஆனந்திடம் இருந்து). புதிய விகிதம் மற்றும் தியாக விகிதம் காண்க.", "Ananth's new share = 3/5 − 1/5 = 2/5. Suman = 2/5. Saran = 1/5. New Ratio = 2 : 2 : 1. Sacrificing Ratio = 1 : 0 (only Ananth sacrifices).", "புதிய விகிதம் = 2 : 2 : 1. தியாக விகிதம் = 1 : 0.", "Ananth = 3/5 - 1/5 = 2/5, Suman = 2/5, Saran = 1/5. New Ratio = 2:2:1!", None, 9, 2),
        text_row(2025, 34, "", 3, "Goodwill", "Calculate the value of Goodwill on the basis of 3 years purchase of average profits of last four years: 2020 Profit ₹5,000; 2021 Profit ₹8,000; 2022 Profit ₹6,000; 2023 Loss ₹3,000.", "கடந்த 4 ஆண்டுகள் சராசரி இலாபத்தில் 3 ஆண்டுகள் கொள்முதல் அடிப்படையில் நற்பெயர் காண்க: 2020 இலாபம் ₹5,000; 2021 ₹8,000; 2022 ₹6,000; 2023 நட்டம் ₹3,000.", "Total Profit = 5,000 + 8,000 + 6,000 − 3,000 = ₹16,000. Average Profit = 16,000 / 4 = ₹4,000. Goodwill = 4,000 × 3 = ₹12,000.", "சராசரி இலாபம் = ₹4,000. நற்பெயர் = 4,000 × 3 = ₹12,000.", "Total = 16,000 / 4 = ₹4,000. Goodwill = 4,000 × 3 = ₹12,000!", None, 11, 3),
        text_row(2025, 39, "", 3, "Ratio Analysis", "Calculate Current Ratio: Current Investments ₹40,000; Inventories ₹2,00,000; Trade Debtors ₹1,20,000; Bills Receivable ₹80,000; Cash ₹10,000; Trade Creditors ₹80,000; Bills Payable ₹50,000; Expenses Payable ₹20,000.", "நடப்பு விகிதம் கணக்கிடுக: குறுகிய கால முதலீடு ₹40,000, சரக்கிருப்பு ₹2,00,000, கடனாளிகள் ₹1,20,000, பெ.மா.சீட்டு ₹80,000, ரொக்கம் ₹10,000, கடனீந்தோர் ₹80,000, செ.மா.சீட்டு ₹50,000, கொடுபட வேண்டிய செலவு ₹20,000.", "Current Assets = 40,000 + 2,00,000 + 1,20,000 + 80,000 + 10,000 = ₹4,50,000. Current Liabilities = 80,000 + 50,000 + 20,000 = ₹1,50,000. Current Ratio = 4,50,000 / 1,50,000 = 3 : 1.", "நடப்புச் சொத்து = ₹4,50,000; நடப்புப் பொறுப்பு = ₹1,50,000. நடப்பு விகிதம் = 3 : 1.", "CA = 4,50,000, CL = 1,50,000. 4,50,000 / 1,50,000 = 3 : 1!", None, 13, 4),
        text_row(2025, 41, "a", 5, "Incomplete Records", "David does not keep proper books of accounts. Opening Capital (1.4.2023) & Closing Capital (31.3.2024) from balances: Cash 43,000 / 29,000; Stock 1,20,000 / 1,30,000; Debtors 84,000 / 1,10,000; Creditors 1,05,000 / 1,02,000; Loan 25,000 / 20,000; Premises 2,50,000 / 2,50,000; Furniture 33,000 / 45,000. Additional capital ₹45,000, Drawings ₹2,500 p.m. Prepare Statement of Profit or Loss.", "டேவிட் முறையான கணக்கேடுகள் பராமரிக்கவில்லை. தொடக்க மற்றும் இறுதி இருப்புகளிலிருந்து இலாப-நட்ட அறிக்கை தயாரிக்கவும்.", "Opening Capital = ₹4,00,000. Closing Capital = ₹4,42,000. Annual Drawings = ₹30,000. Profit = 4,42,000 + 30,000 − 45,000 − 4,00,000 = ₹27,000.", "தொடக்க முதல் = ₹4,00,000. இறுதி முதல் = ₹4,42,000. எடுப்புகள் = ₹30,000. இலாபம் = ₹27,000.", "Opening Cap = 4,00,000, Closing Cap = 4,42,000, Drawings = 30,000. Profit = ₹27,000!", None, 14, 4),
    ]


def convert_2026_items() -> list[dict]:
    repeat_map_2026 = {
        1: "f11_company_features",
        2: "securities_premium",
        4: "revaluation_asset_gain",
        5: "term_fund",
        6: "pl_appropriation_salary",
        8: "general_reserve_retirement",
        11: "ratio_definition",
        13: "debt_equity_solvency",
        18: "super_profit_calc",
        20: "excess_assets_liabilities",
    }
    chapter_map_2026 = {
        1: "Computerised Accounting",
        2: "Company Accounts",
        3: "Incomplete Records",
        4: "Admission & Retirement",
        5: "Financial Statement Analysis",
        6: "Partnership Fundamentals",
        7: "Not-for-Profit Organisation",
        8: "Retirement of a Partner",
        9: "Computerised Accounting",
        10: "Partnership Fundamentals",
        11: "Ratio Analysis",
        12: "Admission of a Partner",
        13: "Ratio Analysis",
        14: "Financial Statement Analysis",
        15: "Company Accounts",
        16: "Goodwill",
        17: "Not-for-Profit Organisation",
        18: "Goodwill",
        19: "Retirement of a Partner",
        20: "Incomplete Records",
    }

    rows = []
    for m in build_march_2026_mcqs():
        s = m["sets"][0]
        qn = m["question_number"]
        rows.append(
            mcq_row(
                2026,
                qn,
                chapter_map_2026.get(qn, "General"),
                s["prompt_en"],
                s["prompt_ta"],
                [(o["key"], o["en"], o["ta"]) for o in s["given_data"]["mcq"]["options"]],
                s["given_data"]["mcq"]["correct_key"],
                s["explanation_en"],
                s["explanation_ta"],
                s["explanation_tanglish"],
                2 + (qn - 1) // 4,
                repeat_map_2026.get(qn),
            )
        )

    prob_chapters = {
        22: "Not-for-Profit Organisation",
        26: "Retirement of a Partner",
        28: "Financial Statement Analysis",
        31: "Incomplete Records",
        32: "Not-for-Profit Organisation",
        33: "Partnership Fundamentals",
        34: "Goodwill",
        36: "Retirement of a Partner",
        39: "Ratio Analysis",
        41: "Incomplete Records",
        46: "Ratio Analysis",
        47: "Incomplete Records",
    }
    for p in build_march_2026_problems():
        s = p["sets"][0]
        qn = p["question_number"]
        marks = 2 if qn <= 30 else 3 if qn <= 40 else 5
        rows.append(
            text_row(
                2026,
                qn,
                "",
                marks,
                prob_chapters.get(qn, "General"),
                s["prompt_en"],
                s["prompt_ta"],
                s["explanation_en"],
                s["explanation_ta"],
                s["explanation_tanglish"],
                s["answer_tables"],
            )
        )
    return rows


def seed_all():
    all_rows = (
        get_2022_mcqs()
        + get_2023_mcqs()
        + get_2024_mcqs()
        + get_2025_mcqs()
        + get_2025_part2_3_4()
        + convert_2026_items()
    )
    conn = get_connection()
    try:
        with conn:
            with conn.cursor() as cur:
                for r in all_rows:
                    cur.execute(
                        """
                        INSERT INTO exam_questions (
                            exam_year, exam_session, question_number, sub_part,
                            marks, question_type, chapter_name,
                            question_en, question_ta, options, correct_option,
                            answer_en, answer_ta, answer_tanglish, answer_tables,
                            source_qp_file, source_qp_page, source_ak_file, source_ak_page,
                            repeat_group
                        )
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s::jsonb, %s, %s, %s, %s, %s::jsonb, %s, %s, %s, %s, %s)
                        ON CONFLICT (exam_year, question_number, sub_part) DO UPDATE
                        SET exam_session = EXCLUDED.exam_session,
                            marks = EXCLUDED.marks,
                            question_type = EXCLUDED.question_type,
                            chapter_name = EXCLUDED.chapter_name,
                            question_en = EXCLUDED.question_en,
                            question_ta = EXCLUDED.question_ta,
                            options = EXCLUDED.options,
                            correct_option = EXCLUDED.correct_option,
                            answer_en = EXCLUDED.answer_en,
                            answer_ta = EXCLUDED.answer_ta,
                            answer_tanglish = EXCLUDED.answer_tanglish,
                            answer_tables = EXCLUDED.answer_tables,
                            source_qp_file = EXCLUDED.source_qp_file,
                            source_qp_page = EXCLUDED.source_qp_page,
                            source_ak_file = EXCLUDED.source_ak_file,
                            source_ak_page = EXCLUDED.source_ak_page,
                            repeat_group = EXCLUDED.repeat_group;
                        """,
                        (
                            r["exam_year"],
                            r["exam_session"],
                            r["question_number"],
                            r["sub_part"],
                            r["marks"],
                            r["question_type"],
                            r["chapter_name"],
                            r["question_en"],
                            r["question_ta"],
                            json.dumps(r["options"], ensure_ascii=False) if r["options"] is not None else None,
                            r["correct_option"],
                            r["answer_en"],
                            r["answer_ta"],
                            r["answer_tanglish"],
                            json.dumps(r["answer_tables"], ensure_ascii=False),
                            r["source_qp_file"],
                            r["source_qp_page"],
                            r["source_ak_file"],
                            r["source_ak_page"],
                            r["repeat_group"],
                        ),
                    )
        print(f"Seeded {len(all_rows)} exam questions across years 2022-2026.")
    finally:
        conn.close()


if __name__ == "__main__":
    seed_all()
