import { useEffect, useState } from 'react'
import AccountancyTable from './components/AccountancyTable'
import CalculatorDrawer from './components/CalculatorDrawer'
import SolutionPanel from './components/SolutionPanel'
import { APP_TEXT, getHintText, getTanglishPrompt } from './utils/i18n'

const API_BASE = (import.meta.env.VITE_API_URL || 'https://12-accountancy-sps9.vercel.app').replace(/\/+$/, '')
const STORAGE_KEY = 'acc12_progress_v1'
const WELCOME_KEY = 'acc12_welcome_dismissed'

function loadProgress() {
  try {
    return JSON.parse(localStorage.getItem(STORAGE_KEY) || '{}')
  } catch {
    return {}
  }
}

function App() {
  const [lang, setLang] = useState('en')
  const [questions, setQuestions] = useState([])
  const [selectedQId, setSelectedQId] = useState(null)
  const [setNumber, setSetNumber] = useState(1)
  const [questionSet, setQuestionSet] = useState(null)
  const [answers, setAnswers] = useState({})
  const [checkResult, setCheckResult] = useState(null)
  const [solution, setSolution] = useState(null)
  const [showSolution, setShowSolution] = useState(false)
  const [showHint, setShowHint] = useState(false)
  const [expLang, setExpLang] = useState('tanglish')
  const [loading, setLoading] = useState(false)
  const [checking, setChecking] = useState(false)
  const [error, setError] = useState(null)
  const [progress, setProgress] = useState(loadProgress)
  const [streak, setStreak] = useState(0)
  const [sidebarOpen, setSidebarOpen] = useState(true)
  const [filter, setFilter] = useState('all')
  const [calcOpen, setCalcOpen] = useState(false)
  const [showWelcome, setShowWelcome] = useState(() => localStorage.getItem(WELCOME_KEY) !== '1')

  const t = APP_TEXT

  useEffect(() => {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(progress))
  }, [progress])

  const handleLangChange = (nextLang) => {
    setLang(nextLang)
    if (nextLang === 'ta') setExpLang('ta')
    else if (nextLang === 'tanglish') setExpLang('tanglish')
    else setExpLang('en')
  }

  useEffect(() => {
    let active = true
    fetch(`${API_BASE}/api/chapters/1/questions`)
      .then((res) => {
        if (!res.ok) throw new Error(`HTTP ${res.status}`)
        return res.json()
      })
      .then((data) => {
        if (!active) return
        setQuestions(data)
        if (data.length > 0) {
          setSelectedQId(data[0].id)
        }
      })
      .catch((err) => {
        if (active) setError(`Failed to load questions: ${err.message}`)
      })
    return () => {
      active = false
    }
  }, [])

  useEffect(() => {
    if (!selectedQId) return
    let active = true
    setLoading(true)
    setError(null)
    setAnswers({})
    setCheckResult(null)
    setSolution(null)
    setShowSolution(false)
    setShowHint(false)

    fetch(`${API_BASE}/api/questions/${selectedQId}/sets/${setNumber}`)
      .then((res) => {
        if (!res.ok) throw new Error(`HTTP ${res.status}`)
        return res.json()
      })
      .then((data) => {
        if (active) setQuestionSet(data)
      })
      .catch((err) => {
        if (active) setError(`Failed to load set: ${err.message}`)
      })
      .finally(() => {
        if (active) setLoading(false)
      })

    return () => {
      active = false
    }
  }, [selectedQId, setNumber])

  const selectQuestion = (qid) => {
    const saved = progress[qid]
    setSelectedQId(qid)
    setSetNumber(saved?.currentSet || 1)
  }

  const handleInputChange = (cellId, value) => {
    setAnswers((prev) => ({ ...prev, [cellId]: value }))
  }

  const handleEnterNext = (currentInput) => {
    const allInputs = Array.from(document.querySelectorAll('input[data-answer-input="true"]'))
    const idx = allInputs.indexOf(currentInput)
    if (idx >= 0 && idx + 1 < allInputs.length) {
      allInputs[idx + 1].focus()
      allInputs[idx + 1].select()
    }
  }

  const handleCheck = async () => {
    if (!selectedQId) return
    setChecking(true)
    setError(null)
    try {
      const res = await fetch(`${API_BASE}/api/questions/${selectedQId}/sets/${setNumber}/check`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ answers }),
      })
      if (!res.ok) throw new Error(`HTTP ${res.status}`)
      const data = await res.json()
      setCheckResult(data)
      if (data.all_correct) {
        setStreak((s) => s + 1)
        setProgress((prev) => ({
          ...prev,
          [selectedQId]: { ...(prev[selectedQId] || {}), solved: true, currentSet: setNumber },
        }))
      } else {
        setStreak(0)
      }
    } catch (err) {
      setError(`Check failed: ${err.message}`)
    } finally {
      setChecking(false)
    }
  }

  const handleToggleSolution = async () => {
    if (showSolution) {
      setShowSolution(false)
      return
    }
    if (!solution && selectedQId) {
      try {
        const res = await fetch(`${API_BASE}/api/questions/${selectedQId}/sets/${setNumber}/solution`)
        if (!res.ok) throw new Error(`HTTP ${res.status}`)
        const data = await res.json()
        setSolution(data)
      } catch (err) {
        setError(`Failed to load solution: ${err.message}`)
        return
      }
    }
    setShowSolution(true)
  }

  const goToSet = (nextSet) => {
    setSetNumber(nextSet)
    if (selectedQId) {
      setProgress((prev) => ({
        ...prev,
        [selectedQId]: { ...(prev[selectedQId] || {}), currentSet: nextSet },
      }))
    }
  }

  const dismissWelcome = () => {
    setShowWelcome(false)
    localStorage.setItem(WELCOME_KEY, '1')
  }

  const solvedCount = questions.filter((q) => progress[q.id]?.solved).length
  const filteredQuestions = questions.filter((q) => {
    const isSolved = Boolean(progress[q.id]?.solved)
    if (filter === 'solved') return isSolved
    if (filter === 'unsolved') return !isSolved
    return true
  })

  const currentIdx = questions.findIndex((q) => q.id === selectedQId)
  const prevQuestion = currentIdx > 0 ? questions[currentIdx - 1] : null
  const nextQuestion = currentIdx >= 0 && currentIdx + 1 < questions.length ? questions[currentIdx + 1] : null

  return (
    <div className="flex min-h-screen flex-col bg-slate-50 text-slate-900">
      <header className="sticky top-0 z-30 flex flex-wrap items-center justify-between gap-3 border-b border-slate-200 bg-white/95 px-4 py-3 backdrop-blur-sm sm:px-6">
        <div className="flex items-center gap-3">
          <button
            type="button"
            onClick={() => setSidebarOpen((v) => !v)}
            className="rounded-lg border border-slate-300 bg-white px-2.5 py-1.5 text-xs font-semibold text-slate-700 hover:bg-slate-100 cursor-pointer"
          >
            {sidebarOpen ? `✕ ${t.focusMode}` : `☰ ${t.showSidebar}`}
          </button>
          <div>
            <h1 className="text-base font-bold text-slate-900 sm:text-lg">{t.appTitle}</h1>
            <p className="text-xs text-slate-500">{t.chapterSub}</p>
          </div>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          {streak > 0 && (
            <span className="rounded-full border border-amber-200 bg-amber-50 px-3 py-1 text-xs font-bold text-amber-700">
              🔥 {t.streak}: {streak}
            </span>
          )}

          <span className="rounded-full border border-blue-200 bg-blue-50 px-3 py-1 text-xs font-semibold text-blue-700">
            ⭐ {t.solved}: {solvedCount} / {questions.length || 20}
          </span>

          <button
            type="button"
            onClick={() => setCalcOpen((v) => !v)}
            className={`rounded-lg border px-3 py-1.5 text-xs font-semibold transition cursor-pointer ${
              calcOpen
                ? 'border-slate-900 bg-slate-900 text-white'
                : 'border-slate-300 bg-white text-slate-700 hover:bg-slate-100'
            }`}
          >
            🧮 {t.calc}
          </button>

          <div className="inline-flex overflow-hidden rounded-lg border border-slate-300 bg-slate-100 p-0.5">
            {[
              { id: 'en', label: 'English' },
              { id: 'ta', label: 'தமிழ்' },
              { id: 'tanglish', label: 'Tanglish' },
            ].map((mode) => (
              <button
                key={mode.id}
                type="button"
                onClick={() => handleLangChange(mode.id)}
                className={`rounded-md px-3 py-1 text-xs font-semibold transition cursor-pointer ${
                  lang === mode.id ? 'bg-blue-600 text-white' : 'text-slate-600 hover:text-slate-900'
                }`}
              >
                {mode.label}
              </button>
            ))}
          </div>
        </div>
      </header>

      <div className="flex flex-1 flex-col lg:flex-row">
        {sidebarOpen && (
          <aside className="w-full shrink-0 border-b border-slate-200 bg-white p-3 lg:sticky lg:top-[65px] lg:h-[calc(100vh-65px)] lg:w-76 lg:overflow-y-auto lg:border-b-0 lg:border-r">
            <div className="mb-2 flex items-center justify-between px-1">
              <span className="text-xs font-bold uppercase tracking-wider text-slate-500">
                {t.questionsHeader}
              </span>
              <span className="text-xs text-slate-400">{filteredQuestions.length}</span>
            </div>

            <div className="mb-3 grid grid-cols-3 gap-1 rounded-lg bg-slate-100 p-1">
              {[
                { id: 'all', label: t.filterAll },
                { id: 'unsolved', label: t.filterUnsolved },
                { id: 'solved', label: t.filterSolved },
              ].map((tab) => (
                <button
                  key={tab.id}
                  type="button"
                  onClick={() => setFilter(tab.id)}
                  className={`rounded-md py-1 text-xs font-semibold transition cursor-pointer ${
                    filter === tab.id ? 'bg-white text-slate-900 shadow-xs' : 'text-slate-600'
                  }`}
                >
                  {tab.label}
                </button>
              ))}
            </div>

            <div className="flex flex-col gap-1 max-h-56 overflow-y-auto lg:max-h-none">
              {filteredQuestions.map((q) => {
                const isSolved = progress[q.id]?.solved
                const qSet = progress[q.id]?.currentSet || 1
                const isActive = q.id === selectedQId
                return (
                  <button
                    key={q.id}
                    type="button"
                    onClick={() => selectQuestion(q.id)}
                    className={`flex w-full items-center justify-between gap-2 rounded-lg border px-2.5 py-2 text-left text-xs transition cursor-pointer ${
                      isActive
                        ? 'border-blue-300 bg-blue-50 font-semibold text-blue-900'
                        : 'border-transparent text-slate-700 hover:bg-slate-100'
                    }`}
                  >
                    <span className="line-clamp-2">{lang === 'ta' ? q.title_ta : q.title_en}</span>
                    <span
                      className={`shrink-0 rounded-full px-2 py-0.5 text-[11px] font-bold ${
                        isSolved ? 'bg-emerald-100 text-emerald-700' : 'bg-slate-200 text-slate-600'
                      }`}
                    >
                      {isSolved ? '✓' : `S${qSet}`}
                    </span>
                  </button>
                )
              })}
            </div>
          </aside>
        )}

        <main className="mx-auto w-full max-w-5xl flex-1 space-y-5 p-4 sm:p-6">
          {showWelcome && (
            <div className="rounded-2xl border border-indigo-200 bg-indigo-50/80 p-4 text-sm text-indigo-950">
              <div className="flex items-start justify-between gap-3">
                <div>
                  <div className="font-bold mb-1">👋 {t.welcomeTitle}</div>
                  <ul className="space-y-0.5 text-xs sm:text-sm text-indigo-900">
                    {t.welcomeSteps.map((step, i) => (
                      <li key={i}>{step}</li>
                    ))}
                  </ul>
                </div>
                <button
                  type="button"
                  onClick={dismissWelcome}
                  className="shrink-0 rounded-lg bg-indigo-600 px-3 py-1.5 text-xs font-semibold text-white hover:bg-indigo-700 cursor-pointer"
                >
                  {t.gotIt}
                </button>
              </div>
            </div>
          )}

          {error && (
            <div className="rounded-xl border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-800">
              {error}
            </div>
          )}

          {loading && (
            <div className="rounded-2xl border border-slate-200 bg-white p-8 text-center text-sm text-slate-500">
              {t.loading}
            </div>
          )}

          {!loading && questionSet && (
            <>
              <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-xs">
                <div className="mb-3 flex flex-wrap items-center justify-between gap-3">
                  <h2 className="text-lg font-bold text-slate-900">
                    {lang === 'ta' ? questionSet.title_ta : questionSet.title_en}
                  </h2>
                  <div className="flex flex-wrap gap-1.5">
                    {[1, 2, 3, 4, 5].map((n) => (
                      <button
                        key={n}
                        type="button"
                        onClick={() => goToSet(n)}
                        className={`rounded-lg border px-2.5 py-1 text-xs font-semibold transition cursor-pointer ${
                          setNumber === n
                            ? 'border-slate-900 bg-slate-900 text-white'
                            : 'border-slate-300 bg-white text-slate-600 hover:bg-slate-100'
                        }`}
                      >
                        {t.setLabel} {n}
                      </button>
                    ))}
                  </div>
                </div>

                <p className="mb-4 text-sm leading-relaxed text-slate-700">
                  {lang === 'ta'
                    ? questionSet.prompt_ta
                    : lang === 'tanglish'
                      ? getTanglishPrompt(questionSet.question_number, questionSet.prompt_en)
                      : questionSet.prompt_en}
                </p>

                <div className="mb-2 text-xs font-bold uppercase tracking-wider text-slate-500">
                  {t.givenData}
                </div>

                <div className="space-y-4">
                  {questionSet.given_data?.tables?.map((tbl, idx) => (
                    <div key={idx} className="overflow-x-auto rounded-xl border border-slate-300">
                      <table className="w-full border-collapse text-sm">
                        <thead>
                          <tr className="bg-slate-100 text-slate-800 border-b border-slate-300">
                            {(lang === 'ta' ? tbl.headers_ta : tbl.headers_en).map((h, i) => (
                              <th
                                key={i}
                                className={`px-3 py-2 font-bold border-r border-slate-200 last:border-r-0 ${
                                  i > 0 ? 'text-right w-36' : 'text-left'
                                }`}
                              >
                                {h}
                              </th>
                            ))}
                          </tr>
                        </thead>
                        <tbody>
                          {tbl.rows.map((r, rIdx) => {
                            const cells = lang === 'ta' ? r.ta : r.en
                            return (
                              <tr key={rIdx} className="border-b border-slate-200 last:border-b-0">
                                {cells.map((c, cIdx) => (
                                  <td
                                    key={cIdx}
                                    className={`px-3 py-2 border-r border-slate-200 last:border-r-0 ${
                                      cIdx > 0 ? 'text-right font-mono text-slate-900' : 'text-slate-700'
                                    }`}
                                  >
                                    {c}
                                  </td>
                                ))}
                              </tr>
                            )
                          })}
                        </tbody>
                      </table>
                    </div>
                  ))}
                </div>

                {(lang === 'ta' ? questionSet.given_data?.notes_ta : questionSet.given_data?.notes_en)?.length > 0 && (
                  <ul className="mt-3 list-disc space-y-1 pl-5 text-sm text-slate-700">
                    {(lang === 'ta' ? questionSet.given_data.notes_ta : questionSet.given_data.notes_en).map(
                      (note, idx) => (
                        <li key={idx}>{note}</li>
                      )
                    )}
                  </ul>
                )}
              </section>

              <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-xs">
                <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
                  <span className="text-xs font-bold uppercase tracking-wider text-slate-500">
                    {t.answerSheet}
                  </span>
                  <button
                    type="button"
                    onClick={() => setShowHint((v) => !v)}
                    className="rounded-lg border border-amber-300 bg-amber-50 px-3 py-1 text-xs font-semibold text-amber-800 hover:bg-amber-100 cursor-pointer"
                  >
                    💡 {showHint ? t.hideHint : t.needHint}
                  </button>
                </div>

                {showHint && (
                  <div className="mb-4 rounded-xl border border-amber-200 bg-amber-50/70 px-4 py-3 text-sm text-amber-950">
                    {getHintText(questionSet.question_number, lang)}
                  </div>
                )}

                {questionSet.answer_tables.map((tbl) => (
                  <AccountancyTable
                    key={tbl.id}
                    table={tbl}
                    lang={lang}
                    answers={answers}
                    checkResult={checkResult}
                    onInputChange={handleInputChange}
                    onEnterNext={handleEnterNext}
                  />
                ))}

                <div className="mt-5 flex flex-wrap items-center gap-2.5">
                  <button
                    type="button"
                    onClick={handleCheck}
                    disabled={checking}
                    className="rounded-xl bg-blue-600 px-6 py-3 text-sm font-bold text-white shadow-xs transition hover:bg-blue-700 disabled:opacity-60 cursor-pointer"
                  >
                    ✓ {checking ? t.checking : t.checkAnswer}
                  </button>
                  <button
                    type="button"
                    onClick={handleToggleSolution}
                    className="rounded-xl border border-slate-300 bg-white px-5 py-3 text-sm font-semibold text-slate-800 transition hover:bg-slate-100 cursor-pointer"
                  >
                    📖 {showSolution ? t.hideSolution : t.showSolution}
                  </button>
                  <button
                    type="button"
                    onClick={() => {
                      setAnswers({})
                      setCheckResult(null)
                    }}
                    className="rounded-xl border border-slate-300 bg-white px-4 py-3 text-sm font-semibold text-slate-600 transition hover:bg-slate-100 cursor-pointer"
                  >
                    {t.clear}
                  </button>
                </div>

                {checkResult && (
                  <div
                    className={`mt-4 flex flex-wrap items-center justify-between gap-3 rounded-xl border px-4 py-3 text-sm ${
                      checkResult.all_correct
                        ? 'border-emerald-300 bg-emerald-50 text-emerald-900'
                        : 'border-rose-300 bg-rose-50 text-rose-900'
                    }`}
                  >
                    <span className="font-semibold">
                      {checkResult.all_correct
                        ? t.allCorrectMsg
                        : checkResult.next_set
                          ? t.mistakeMsg(checkResult.correct_count, checkResult.total_count)
                          : t.lastSetMistakeMsg(checkResult.correct_count, checkResult.total_count)}
                    </span>

                    {!checkResult.all_correct && checkResult.next_set && (
                      <button
                        type="button"
                        onClick={() => goToSet(checkResult.next_set)}
                        className="rounded-lg bg-amber-600 px-4 py-2 text-xs font-bold text-white shadow-xs transition hover:bg-amber-700 cursor-pointer"
                      >
                        {t.tryNextSet(checkResult.next_set)}
                      </button>
                    )}
                    {!checkResult.all_correct && checkResult.is_last_set && (
                      <button
                        type="button"
                        onClick={() => goToSet(1)}
                        className="rounded-lg border border-slate-300 bg-white px-4 py-2 text-xs font-bold text-slate-800 hover:bg-slate-100 cursor-pointer"
                      >
                        {t.restartSet1}
                      </button>
                    )}
                  </div>
                )}
              </section>

              {showSolution && (
                <SolutionPanel
                  solution={solution}
                  lang={lang}
                  expLang={expLang}
                  setExpLang={setExpLang}
                  answers={answers}
                  checkResult={checkResult}
                />
              )}

              <div className="flex items-center justify-between pt-2">
                <button
                  type="button"
                  disabled={!prevQuestion}
                  onClick={() => prevQuestion && selectQuestion(prevQuestion.id)}
                  className="rounded-xl border border-slate-300 bg-white px-4 py-2.5 text-sm font-semibold text-slate-700 hover:bg-slate-100 disabled:opacity-40 cursor-pointer disabled:cursor-not-allowed"
                >
                  {t.prevQ}
                </button>
                <button
                  type="button"
                  disabled={!nextQuestion}
                  onClick={() => nextQuestion && selectQuestion(nextQuestion.id)}
                  className="rounded-xl border border-slate-300 bg-white px-4 py-2.5 text-sm font-semibold text-slate-700 hover:bg-slate-100 disabled:opacity-40 cursor-pointer disabled:cursor-not-allowed"
                >
                  {t.nextQ}
                </button>
              </div>
            </>
          )}
        </main>
      </div>

      <CalculatorDrawer open={calcOpen} onClose={() => setCalcOpen(false)} lang={lang} />
    </div>
  )
}

export default App
