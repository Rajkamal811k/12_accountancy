export const APP_TEXT = {
  appTitle: '12th Accountancy Practice',
  chapterSub: 'Chapter 1: Accounts from Incomplete Records',
  questionsHeader: 'Questions',
  solved: 'Solved',
  streak: 'Streak',
  setLabel: 'Set',
  givenData: 'Given Information',
  answerSheet: 'Answer Sheet (Type amounts only · Press Enter for next cell)',
  checkAnswer: 'Check Answer',
  checking: 'Checking...',
  needHint: 'Need a Hint?',
  hideHint: 'Hide Hint',
  showSolution: 'Show Solution',
  hideSolution: 'Hide Solution',
  clear: 'Clear',
  tryNextSet: (n) => `Try Similar Question (Set ${n})`,
  restartSet1: 'Restart from Set 1',
  allCorrectMsg: 'Awesome! All answers are correct! 🌟',
  mistakeMsg: (ok, tot) =>
    `Nice try! You got ${ok} of ${tot} right. Check the red boxes or try the next Set with new numbers.`,
  lastSetMistakeMsg: (ok, tot) =>
    `You got ${ok} of ${tot} right on Set 5. Open Show Solution below to learn step-by-step, or restart from Set 1.`,
  loading: 'Loading question...',
  focusMode: 'Focus Mode',
  showSidebar: 'Questions',
  calc: 'Calculator',
  prevQ: '← Previous',
  nextQ: 'Next →',
  filterAll: 'All',
  filterUnsolved: 'To Do',
  filterSolved: 'Done',
  welcomeTitle: 'How to practice in 3 easy steps:',
  welcomeSteps: [
    '1. Read the Given Information table.',
    '2. Type only the numbers in the Answer Sheet boxes (press Enter to jump to the next box).',
    '3. Click Check Answer — if you miss anything, try the next Set with new numbers!',
  ],
  gotIt: 'Got it!',
}

export function getTanglishPrompt(questionNumber, fallbackEn) {
  const q = Number(questionNumber) || 1
  const map = {
    1: 'Keela kuduthirukkara details-a vechu, andha year-oda Profit illana Loss enna nu kandupidinga:',
    2: 'Keela irukkara information-la irundhu, andha year-oda Profit or Loss calculate pannunga:',
    3: 'Keela kudutha details-la oru value missing-a irukku (Opening Capital). Adha kandupidinga:',
    4: 'Keela kudutha details-la irundhu, Closing Capital (31st Dec 2018) enna nu kandupidinga:',
    5: 'Keela kudutha details-la Drawings amount missing-a irukku. Adha calculate pannunga:',
    6: 'Thomas-oda 31st March 2019 balances keela irukku. Statement of Affairs pottu avarodaya Capital kandupidinga:',
    7: 'Suba 1st April 2018-la business start pannanga. Keela irukkara closing balances vechu avangaloda Profit or Loss kandupidinga:',
    8: 'Raju proper-a accounts maintain pannala. Opening & Closing details vechu Statement of Profit or Loss prepare pannunga:',
    9: 'Anand double entry system follow pannala. Adjustments-oda 31.03.2019-ku Profit or Loss kandupidinga:',
    10: 'Keela irukkara Debtors details-a vechu, Credit Sales enna nu kandupidinga:',
    11: 'Keela kudutha details-la irundhu, andha year-oda Total Sales (Cash + Credit) calculate pannunga:',
    12: 'Bills Receivable Account prepare panni, debtors kitta irundhu receive panna bills amount kandupidinga:',
    13: 'Keela irukkara B/R & Debtors details vechu, Total Sales enna nu calculate pannunga:',
    14: 'Keela kudutha Creditors details-la irundhu, Credit Purchases enna nu kandupidinga:',
    15: 'Keela irukkara B/P & Creditors details vechu, Total Purchases calculate pannunga:',
    16: 'Total Debtors, Total Creditors, Bills Receivable & Bills Payable — naalu accounts-um prepare pannunga:',
    17: 'Rakesh-oda details vechu 31st March 2019-ku Trading & P&L Account and Balance Sheet prepare pannunga:',
    18: 'Mary-oda Cash Book & balances vechu, 31st March 2019-ku Trading & P&L Account and Balance Sheet prepare pannunga:',
    19: 'Arun single entry-la accounts vechirukkaru. Adjustments-oda Trading & P&L Account and Balance Sheet prepare pannunga:',
    20: 'Selvam-oda details & adjustments vechu, 31st Dec 2018-ku Trading & P&L Account and Balance Sheet prepare pannunga:',
  }
  return map[q] || fallbackEn
}

export function getHintText(questionNumber, contentLang) {
  const q = Number(questionNumber) || 1
  if (q <= 5) {
    return {
      en: 'Formula: Closing Capital + Drawings − Additional Capital − Opening Capital = Profit (or Loss if negative).',
      ta: 'சூத்திரம்: இறுதி முதல் + எடுப்புகள் − கூடுதல் முதல் − தொடக்க முதல் = இலாபம் (அல்லது நட்டம்).',
      tanglish: 'Easy Formula: Closing Capital + Drawings − Additional Capital − Opening Capital = Profit (negative vandha Loss)!',
    }[contentLang]
  }
  if (q <= 9) {
    return {
      en: 'Step 1: Find Capital using Statement of Affairs (Assets − Liabilities = Capital). Step 2: Use Statement of Profit or Loss.',
      ta: 'படி 1: நிலையறிக்கை மூலம் முதல் = சொத்துகள் − பொறுப்புகள். படி 2: இலாப நட்ட அறிக்கை தயாரிக்கவும்.',
      tanglish: 'Step 1: Statement of Affairs-la Assets minus Liabilities = Capital kandupidinga. Step 2: Apram P&L statement podunga!',
    }[contentLang]
  }
  if (q <= 16) {
    return {
      en: 'Ledger Tip: Put Opening & Cash items on their normal side, then find the Balancing Figure (Credit Sales / Credit Purchases / Bills).',
      ta: 'பேரேடு குறிப்பு: தொடக்க இருப்பு மற்றும் ரொக்க விவரங்களை இட்டு, இருப்பு கட்டும் தொகையைக் காணவும்.',
      tanglish: 'Ledger Tip: Opening balance & cash items-a correct side-la podunga. Balance aagadha amount dhaan Credit Sales / Purchases / Bills!',
    }[contentLang]
  }
  return {
    en: 'Final Accounts Order: 1) Opening SOA (if needed) → 2) Debtors/Creditors A/c → 3) Trading & P&L A/c → 4) Balance Sheet.',
    ta: 'வரிசை: 1) தொடக்க நிலையறிக்கை → 2) கடனாளிகள்/கடனீந்தோர் க/கு → 3) வியாபார, இலாப நட்டக் கணக்கு → 4) இருப்பு நிலைக் குறிப்பு.',
    tanglish: 'Order follow pannunga: 1) Opening SOA → 2) Debtors/Creditors A/c → 3) Trading & P&L A/c → 4) Last-la Balance Sheet tally aaganum!',
  }[contentLang]
}
