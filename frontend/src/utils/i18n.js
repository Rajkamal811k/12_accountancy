export const UI_TEXT = {
  en: {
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
      `Nice try! You got ${ok} of ${tot} right. Check the red boxes or practice Set ${ok < tot ? 'next' : ''} with new numbers.`,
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
  },
  ta: {
    appTitle: '12-ஆம் வகுப்பு கணக்குப்பதிவியல்',
    chapterSub: 'அலகு 1: முழுமை பெறா பதிவேடுகளிலிருந்து கணக்குகள்',
    questionsHeader: 'வினாக்கள்',
    solved: 'முடிந்தது',
    streak: 'தொடர்ச்சி',
    setLabel: 'தொகுப்பு',
    givenData: 'கொடுக்கப்பட்ட விவரங்கள்',
    answerSheet: 'விடைத்தாள் (தொகை மட்டும் · Enter அழுத்தி அடுத்த கட்டம் செல்லவும்)',
    checkAnswer: 'விடையைச் சரிபார்',
    checking: 'சரிபார்க்கிறது...',
    needHint: 'குறிப்பு வேண்டுமா?',
    hideHint: 'குறிப்பை மறை',
    showSolution: 'தீர்வு காட்டு',
    hideSolution: 'தீர்வு மறை',
    clear: 'அழி',
    tryNextSet: (n) => `இதே போன்ற புதிய வினா (தொகுப்பு ${n})`,
    restartSet1: 'தொகுப்பு 1-லிருந்து தொடங்கு',
    allCorrectMsg: 'சூப்பர்! அனைத்து விடைகளும் சரி! 🌟',
    mistakeMsg: (ok, tot) =>
      `நல்ல முயற்சி! ${tot}-இல் ${ok} சரி. சிவப்பு கட்டங்களைச் சரிபார்க்கவும் அல்லது புதிய எண்களுடன் முயற்சிக்கவும்.`,
    lastSetMistakeMsg: (ok, tot) =>
      `தொகுப்பு 5-இல் ${tot}-இல் ${ok} சரி. கீழே தீர்வைப் பார்க்கவும் அல்லது தொகுப்பு 1-க்குச் செல்லவும்.`,
    loading: 'வினா ஏற்றுகிறது...',
    focusMode: 'முழுத் திரை',
    showSidebar: 'வினாக்கள்',
    calc: 'கணிப்பான்',
    prevQ: '← முந்தைய வினா',
    nextQ: 'அடுத்த வினா →',
    filterAll: 'அனைத்தும்',
    filterUnsolved: 'செய்யாதவை',
    filterSolved: 'முடிந்தவை',
    welcomeTitle: 'பயிற்சி செய்வது எப்படி (3 எளிய படிகள்):',
    welcomeSteps: [
      '1. கொடுக்கப்பட்ட விவரங்களைப் படிக்கவும்.',
      '2. விடைத்தாளில் எண்களை மட்டும் தட்டச்சு செய்யவும் (Enter அழுத்தினால் அடுத்த கட்டம் செல்லும்).',
      '3. "விடையைச் சரிபார்" அழுத்தவும் — தவறு இருந்தால் அடுத்த தொகுப்பில் புதிய எண்களுடன் முயற்சிக்கலாம்!',
    ],
    gotIt: 'புரிந்தது!',
  },
  tanglish: {
    appTitle: '12th Accountancy Practice',
    chapterSub: 'Chapter 1: Incomplete Records (Easy Tanglish Mode)',
    questionsHeader: 'Questions List',
    solved: 'Mudichadhu',
    streak: 'Streak',
    setLabel: 'Set',
    givenData: 'Question-la Kudutha Details',
    answerSheet: 'Answer Sheet (Numbers mattum type pannunga · Enter press panna next box pogum)',
    checkAnswer: 'Answer Check Pannu',
    checking: 'Check aagudhu...',
    needHint: 'Hint Venuma?',
    hideHint: 'Hint Hide Pannu',
    showSolution: 'Solution Kaattu',
    hideSolution: 'Solution Hide Pannu',
    clear: 'Clear Pannu',
    tryNextSet: (n) => `Pudhu Numbers-oda Try Pannu (Set ${n})`,
    restartSet1: 'Set 1-la irundhu Start Pannu',
    allCorrectMsg: 'Semma! Ella answer-um correct! 🌟',
    mistakeMsg: (ok, tot) =>
      `Good try! ${tot}-la ${ok} correct. Red box-a paarunga illana pudhu numbers-oda next Set try pannunga!`,
    lastSetMistakeMsg: (ok, tot) =>
      `Set 5-la ${tot}-la ${ok} correct. Keela Solution paarunga illana Set 1-la irundhu thirumba start pannunga.`,
    loading: 'Question load aagudhu...',
    focusMode: 'Full Screen',
    showSidebar: 'Questions',
    calc: 'Calculator',
    prevQ: '← Previous',
    nextQ: 'Next →',
    filterAll: 'Ellam',
    filterUnsolved: 'Balance',
    filterSolved: 'Mudichadhu',
    welcomeTitle: 'Eppadi use panradhu (3 easy steps):',
    welcomeSteps: [
      '1. Mela irukkara Question details-a nalla padinga.',
      '2. Keela Answer Sheet-la numbers mattum type pannunga (Enter press panna next box pogum).',
      '3. "Answer Check Pannu" click pannunga — thappu aana, pudhu numbers-oda next Set try pannalam!',
    ],
    gotIt: 'Purinjidhu!',
  },
}

export function getHintText(questionNumber, lang) {
  const q = Number(questionNumber) || 1
  if (q <= 5) {
    return {
      en: 'Formula: Closing Capital + Drawings − Additional Capital − Opening Capital = Profit (or Loss if negative).',
      ta: 'சூத்திரம்: இறுதி முதல் + எடுப்புகள் − கூடுதல் முதல் − தொடக்க முதல் = இலாபம் (அல்லது நட்டம்).',
      tanglish: 'Easy Formula: Closing Capital + Drawings − Additional Capital − Opening Capital = Profit (negative vandha Loss)!',
    }[lang]
  }
  if (q <= 9) {
    return {
      en: 'Step 1: Find Capital using Statement of Affairs (Assets − Liabilities = Capital). Step 2: Use Statement of Profit or Loss.',
      ta: 'படி 1: நிலையறிக்கை மூலம் முதல் = சொத்துகள் − பொறுப்புகள். படி 2: இலாப நட்ட அறிக்கை தயாரிக்கவும்.',
      tanglish: 'Step 1: Statement of Affairs-la Assets minus Liabilities = Capital kandupidinga. Step 2: Apram P&L statement podunga!',
    }[lang]
  }
  if (q <= 16) {
    return {
      en: 'Ledger Tip: Put Opening & Credit items on their normal side, then find the Balancing Figure (Credit Sales / Credit Purchases / Bills).',
      ta: 'பேரேடு குறிப்பு: தொடக்க இருப்பு மற்றும் ரொக்க விவரங்களை இட்டு, இருப்பு கட்டும் தொகையைக் காணவும்.',
      tanglish: 'Ledger Tip: Opening balance & cash items-a correct side-la podunga. Balance aagadha amount dhaan Credit Sales / Purchases / Bills!',
    }[lang]
  }
  return {
    en: 'Final Accounts Order: 1) Opening SOA (if needed) → 2) Debtors/Creditors A/c → 3) Trading & P&L A/c → 4) Balance Sheet.',
    ta: 'வரிசை: 1) தொடக்க நிலையறிக்கை → 2) கடனாளிகள்/கடனீந்தோர் க/கு → 3) வியாபார, இலாப நட்டக் கணக்கு → 4) இருப்பு நிலைக் குறிப்பு.',
    tanglish: 'Order follow pannunga: 1) Opening SOA → 2) Debtors/Creditors A/c → 3) Trading & P&L A/c → 4) Last-la Balance Sheet tally aaganum!',
  }[lang]
}
