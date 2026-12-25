import { useEffect, useState } from 'react'
import AccountancyTable from './components/AccountancyTable'
import LoginScreen from './components/LoginScreen'
import SolutionPanel from './components/SolutionPanel'
import { supabase } from './lib/supabase'
import { APP_TEXT, getHintText, getTanglishPrompt } from './utils/i18n'

const API_BASE = (import.meta.env.VITE_API_URL || 'https://12-accountancy-sps9.vercel.app').replace(/\/+$/, '')
const STORAGE_KEY = 'acc12_progress_v1'

function loadProgress() {
  try {
    return JSON.parse(localStorage.getItem(STORAGE_KEY) || '{}')
  } catch {
    return {}
  }
}

function App() {
  const [session, setSession] = useState(null)
  const [authLoading, setAuthLoading] = useState(Boolean(supabase))
  const [lang, setLang] = useState('en')
  const [chapters, setChapters] = useState([])
  const [selectedChapter, setSelectedChapter] = useState(1)
  const [section, setSection] = useState('all')
  const [questions, setQuestions] = useState([])
  const [selectedQId, setSelectedQId] = useState(null)
  const [setNumber, setSetNumber] = useState(1)
  const [questionSet, setQuestionSet] = useState(null)
  const [answers, setAnswers] = useState({})
  const [checkResult, setCheckResult] = useState(null)
  const [solution, setSolution] = useState(null)
  const [showSolution, setShowSolution] = useState(false)
  const [showHint, setShowHint] = useState(false)
  const [expLang, setExpLang] = useState('en')
  const [loading, setLoading] = useState(false)
  const [checking, setChecking] = useState(false)
  const [error, setError] = useState(null)
  const [progress, setProgress] = useState(loadProgress)

  const t = APP_TEXT

  useEffect(() => {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(progress))
  }, [progress])

  useEffect(() => {
    if (!supabase) {
      setAuthLoading(false)
      return
    }
    supabase.auth.getSession().then(({ data }) => {
      setSession(data.session ?? null)
      setAuthLoading(false)
    })
    const { data: listener } = supabase.auth.onAuthStateChange((_event, nextSession) => {
      setSession(nextSession ?? null)
      setAuthLoading(false)
    })
    return () => {
      listener.subscription.unsubscribe()
    }
  }, [])

  useEffect(() => {
    if (!session?.access_token) return
    fetch(`${API_BASE}/api/progress`, {
      headers: { Authorization: `Bearer ${session.access_token}` },
    })
      .then((res) => (res.ok ? res.json() : null))
      .then((cloud) => {
        if (cloud && typeof cloud === 'object') {
          setProgress((prev) => ({ ...prev, ...cloud }))
        }
      })
      .catch(() => {})
  }, [session?.access_token])

  const syncProgressToCloud = (questionId, solved, nextSet) => {
    if (!session?.access_token) return
    fetch(`${API_BASE}/api/progress`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        Authorization: `Bearer ${session.access_token}`,
      },
      body: JSON.stringify({
        question_id: questionId,
        solved: Boolean(solved),
        current_set: nextSet,
      }),
    }).catch(() => {})
  }

  const handleLangChange = (nextLang) => {
    setLang(nextLang)
    setExpLang(nextLang)
  }

  useEffect(() => {
    let active = true
    fetch(`${API_BASE}/api/chapters`)
      .then((res) => {
        if (!res.ok) throw new Error(`HTTP ${res.status}`)
        return res.json()
      })
      .then((data) => {
        if (!active) return
        setChapters(data)
        if (data.length > 0) {
          setSelectedChapter(data[0].number)
        }
      })
      .catch((err) => {
        if (active) setError(`Failed to load chapters: ${err.message}`)
      })
    return () => {
      active = false
    }
  }, [])

  useEffect(() => {
    if (!selectedChapter) return
    let active = true
    setSection('all')
    setQuestions([])
    setSelectedQId(null)
    setQuestionSet(null)
    fetch(`${API_BASE}/api/chapters/${selectedChapter}/questions`)
      .then((res) => {
        if (!res.ok) throw new Error(`HTTP ${res.status}`)
        return res.json()
      })
      .then((data) => {
        if (!active) return
        setQuestions(data)
        if (data.length > 0) {
          const firstId = data[0].id
          setSelectedQId(firstId)
          setSetNumber(progress[firstId]?.currentSet || 1)
        }
      })
      .catch((err) => {
        if (active) setError(`Failed to load questions: ${err.message}`)
      })
    return () => {
      active = false
    }
  }, [selectedChapter])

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
    setCheckResult((prev) => {
      if (!prev || prev.results?.[cellId] === undefined) return prev
      const nextResults = { ...prev.results }
      delete nextResults[cellId]
      return { ...prev, results: nextResults }
    })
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
        setProgress((prev) => ({
          ...prev,
          [selectedQId]: { ...(prev[selectedQId] || {}), solved: true, currentSet: setNumber },
        }))
        syncProgressToCloud(selectedQId, true, setNumber)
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
      const wasSolved = Boolean(progress[selectedQId]?.solved)
      setProgress((prev) => ({
        ...prev,
        [selectedQId]: { ...(prev[selectedQId] || {}), currentSet: nextSet },
      }))
      syncProgressToCloud(selectedQId, wasSolved, nextSet)
    }
  }

  const isExamPaper = selectedChapter >= 2000
  const matchesSection = (q, sec) => {
    if (sec === 'all') return true
    if (isExamPaper) {
      if (sec === 'mcq') return q.question_number <= 20
      if (sec === '2m') return q.question_number >= 21 && q.question_number <= 30
      if (sec === '3m') return q.question_number >= 31 && q.question_number <= 40
      if (sec === '5m') return q.question_number >= 41
    } else {
      if (sec === '2m') return q.question_number <= 5
      if (sec === '3m') return q.question_number >= 6 && q.question_number <= 15
      if (sec === '5m') return q.question_number >= 16
    }
    return true
  }

  const visibleQuestions = questions.filter((q) => matchesSection(q, section))
  const sectionPills = isExamPaper
    ? [
        { id: 'all', label: `All (${questions.length})` },
        { id: 'mcq', label: `1 Mark MCQs (${questions.filter((q) => matchesSection(q, 'mcq')).length})` },
        { id: '2m', label: `2 Marks (${questions.filter((q) => matchesSection(q, '2m')).length})` },
        { id: '3m', label: `3 Marks (${questions.filter((q) => matchesSection(q, '3m')).length})` },
        { id: '5m', label: `5 Marks (${questions.filter((q) => matchesSection(q, '5m')).length})` },
      ]
    : [
        { id: 'all', label: `All (${questions.length})` },
        { id: '2m', label: `2 Marks (${questions.filter((q) => matchesSection(q, '2m')).length})` },
        { id: '3m', label: `3 Marks (${questions.filter((q) => matchesSection(q, '3m')).length})` },
        { id: '5m', label: `5 Marks (${questions.filter((q) => matchesSection(q, '5m')).length})` },
      ]

  const handleSectionChange = (nextSec) => {
    setSection(nextSec)
    const filtered = questions.filter((q) => matchesSection(q, nextSec))
    if (filtered.length > 0 && !filtered.some((q) => q.id === selectedQId)) {
      selectQuestion(filtered[0].id)
    }
  }

  const solvedCount = questions.filter((q) => progress[q.id]?.solved).length
  const currentIdx = visibleQuestions.findIndex((q) => q.id === selectedQId)
  const prevQuestion = currentIdx > 0 ? visibleQuestions[currentIdx - 1] : null
  const nextQuestion =
    currentIdx >= 0 && currentIdx + 1 < visibleQuestions.length ? visibleQuestions[currentIdx + 1] : null
  const currentChapter = chapters.find((c) => c.number === selectedChapter)
  const isMcq = questionSet?.template_type === 'mcq'
  const totalSets = questionSet?.total_sets || 5

  if (authLoading) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-slate-50 text-sm text-slate-500">
        Loading...
      </div>
    )
  }

  if (!session) {
    return <LoginScreen />
  }

  const userName = session.user?.user_metadata?.full_name || session.user?.email || 'Student'
  const avatarUrl = session.user?.user_metadata?.avatar_url

  return (
    <div className="min-h-screen bg-slate-50 text-slate-900">
      <header className="sticky top-0 z-20 border-b border-slate-200 bg-white/95 backdrop-blur-sm">
        <div className="mx-auto flex max-w-4xl flex-wrap items-center justify-between gap-3 px-4 py-3.5">
          <div>
            <h1 className="text-lg font-bold text-slate-900">{t.appTitle}</h1>
            <p className="text-xs text-slate-500">
              {currentChapter
                ? lang === 'ta'
                  ? currentChapter.title_ta
                  : currentChapter.title_en
                : t.chapterSub}
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-2.5">
            <span className="rounded-full border border-blue-200 bg-blue-50 px-3 py-1 text-xs font-semibold text-blue-700">
              {t.solved}: {solvedCount} / {questions.length || 0}
            </span>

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

            <div className="flex items-center gap-2 border-l border-slate-200 pl-2.5">
              {avatarUrl && (
                <img
                  src={avatarUrl}
                  alt={userName}
                  className="h-7 w-7 rounded-full border border-slate-300"
                />
              )}
              <button
                type="button"
                onClick={() => supabase?.auth.signOut()}
                className="rounded-lg border border-slate-300 bg-white px-2.5 py-1 text-xs font-semibold text-slate-700 hover:bg-slate-100 cursor-pointer"
              >
                Sign out
              </button>
            </div>
          </div>
        </div>
      </header>

      <main className="mx-auto max-w-4xl space-y-5 px-4 py-6">
        <div className="space-y-2.5 rounded-2xl border border-slate-200 bg-white p-3 shadow-xs">
          <div className="flex flex-wrap gap-1.5">
            {sectionPills.map((pill) => (
              <button
                key={pill.id}
                type="button"
                onClick={() => handleSectionChange(pill.id)}
                className={`rounded-lg border px-3 py-1.5 text-xs font-semibold transition cursor-pointer ${
                  section === pill.id
                    ? 'border-slate-900 bg-slate-900 text-white'
                    : 'border-slate-200 bg-slate-50 text-slate-700 hover:bg-slate-100'
                }`}
              >
                {pill.label}
              </button>
            ))}
          </div>

          <div className="flex flex-wrap items-center gap-2.5">
            {chapters.length > 1 && (
              <select
                aria-label="Select Topic or Exam Paper"
                value={selectedChapter}
                onChange={(e) => setSelectedChapter(Number(e.target.value))}
                className="rounded-xl border border-slate-300 bg-blue-50/70 px-3 py-2 text-sm font-bold text-blue-900 focus:border-blue-600 focus:outline-none"
              >
                {chapters.map((ch) => (
                  <option key={ch.id} value={ch.number}>
                    {lang === 'ta' ? ch.title_ta : ch.title_en}
                  </option>
                ))}
              </select>
            )}

            <select
              aria-label="Select Question"
              value={selectedQId || ''}
              onChange={(e) => selectQuestion(Number(e.target.value))}
              className="min-w-0 flex-1 rounded-xl border border-slate-300 bg-slate-50 px-3 py-2 text-sm font-semibold text-slate-900 focus:border-blue-600 focus:outline-none"
            >
              {visibleQuestions.map((q) => {
                const isSolved = progress[q.id]?.solved
                const label = lang === 'ta' ? q.title_ta : q.title_en
                return (
                  <option key={q.id} value={q.id}>
                    {isSolved ? `✓ ${label}` : label}
                  </option>
                )
              })}
            </select>

            <div className="flex items-center gap-2">
              <button
                type="button"
                disabled={!prevQuestion}
                onClick={() => prevQuestion && selectQuestion(prevQuestion.id)}
                className="rounded-xl border border-slate-300 bg-white px-3.5 py-2 text-sm font-semibold text-slate-700 hover:bg-slate-100 disabled:opacity-40 cursor-pointer disabled:cursor-not-allowed"
              >
                {t.prevQ}
              </button>
              <button
                type="button"
                disabled={!nextQuestion}
                onClick={() => nextQuestion && selectQuestion(nextQuestion.id)}
                className="rounded-xl border border-slate-300 bg-white px-3.5 py-2 text-sm font-semibold text-slate-700 hover:bg-slate-100 disabled:opacity-40 cursor-pointer disabled:cursor-not-allowed"
              >
                {t.nextQ}
              </button>
            </div>
          </div>
        </div>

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
            <section className="rounded-2xl border border-slate-200 bg-white p-5 sm:p-6 shadow-xs">
              <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
                <h2 className="text-lg font-bold text-slate-900">
                  {lang === 'ta' ? questionSet.title_ta : questionSet.title_en}
                </h2>
                {totalSets > 1 && (
                  <span className="rounded-full bg-slate-900 px-3 py-1 text-xs font-bold text-white">
                    {t.setLabel} {setNumber} of {totalSets}
                  </span>
                )}
              </div>

              <p className="mb-4 text-base leading-relaxed text-slate-700">
                {lang === 'ta'
                  ? questionSet.prompt_ta
                  : lang === 'tanglish' && selectedChapter === 1
                    ? getTanglishPrompt(questionSet.question_number, questionSet.prompt_en)
                    : questionSet.prompt_en}
              </p>

              {questionSet.given_data?.tables?.length > 0 && (
                <>
                  <div className="mb-2 text-xs font-bold uppercase tracking-wider text-slate-500">
                    {t.givenData}
                  </div>
                  <div className="space-y-4">
                    {questionSet.given_data.tables.map((tbl, idx) => (
                      <div key={idx} className="overflow-x-auto rounded-xl border border-slate-300">
                        <table className="w-full border-collapse text-sm">
                          <thead>
                            <tr className="bg-slate-100 text-slate-800 border-b border-slate-300">
                              {(lang === 'ta' ? tbl.headers_ta : tbl.headers_en).map((h, i) => (
                                <th
                                  key={i}
                                  className={`px-3.5 py-2.5 font-bold border-r border-slate-200 last:border-r-0 ${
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
                                      className={`px-3.5 py-2.5 border-r border-slate-200 last:border-r-0 ${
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
                </>
              )}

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

            <section className="rounded-2xl border border-slate-200 bg-white p-5 sm:p-6 shadow-xs">
              {isMcq ? (
                <div className="space-y-2.5">
                  <div className="mb-2 text-xs font-bold uppercase tracking-wider text-slate-500">
                    Choose the correct option
                  </div>
                  {questionSet.given_data?.mcq?.options?.map((opt) => {
                    const selected = answers.mcq === opt.key
                    const mcqStatus = checkResult?.results?.mcq
                    let cardCls = 'border-slate-300 bg-white hover:bg-slate-50 text-slate-800'
                    if (selected && mcqStatus === true) {
                      cardCls = 'border-emerald-500 bg-emerald-50 text-emerald-900 font-semibold'
                    } else if (selected && mcqStatus === false) {
                      cardCls = 'border-rose-500 bg-rose-50 text-rose-900 font-semibold'
                    } else if (selected) {
                      cardCls = 'border-blue-600 bg-blue-50 text-blue-900 font-semibold'
                    }

                    return (
                      <button
                        key={opt.key}
                        type="button"
                        onClick={() => handleInputChange('mcq', opt.key)}
                        className={`flex w-full items-center gap-3 rounded-xl border px-4 py-3 text-left text-sm transition cursor-pointer ${cardCls}`}
                      >
                        <span className="flex h-7 w-7 shrink-0 items-center justify-center rounded-full border border-current text-xs font-bold uppercase">
                          {opt.key}
                        </span>
                        <span>{lang === 'ta' ? opt.ta : opt.en}</span>
                      </button>
                    )
                  })}
                </div>
              ) : (
                <>
                  <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
                    <span className="text-xs font-bold uppercase tracking-wider text-slate-500">
                      {t.answerSheet}
                    </span>
                    {selectedChapter === 1 && (
                      <button
                        type="button"
                        onClick={() => setShowHint((v) => !v)}
                        className="rounded-lg border border-amber-300 bg-amber-50 px-3 py-1 text-xs font-semibold text-amber-800 hover:bg-amber-100 cursor-pointer"
                      >
                        💡 {showHint ? t.hideHint : t.needHint}
                      </button>
                    )}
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
                </>
              )}

              <div className="mt-5 flex flex-wrap items-center gap-3">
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
                        : isMcq
                          ? 'Incorrect option. Check Show Solution below to see why!'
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
                  {!checkResult.all_correct && !isMcq && checkResult.is_last_set && (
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
          </>
        )}
      </main>
    </div>
  )
}

export default App
