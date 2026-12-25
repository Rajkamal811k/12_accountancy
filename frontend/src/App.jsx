import { useEffect, useState } from 'react'
import './App.css'

const API_BASE = (import.meta.env.VITE_API_URL || 'https://12-accountancy-sps9.vercel.app').replace(/\/+$/, '')
const STORAGE_KEY = 'acc12_progress_v1'

const UI_TEXT = {
  en: {
    appTitle: '12th Accountancy Practice',
    chapterSub: 'Chapter 1: Accounts from Incomplete Records',
    questionsHeader: 'Chapter 1 Questions',
    solved: 'Solved',
    setLabel: 'Set',
    givenData: 'Given Information',
    answerSheet: 'Answer Sheet (Type amounts only)',
    checkAnswer: 'Check Answer',
    checking: 'Checking...',
    showSolution: 'Show Solution',
    hideSolution: 'Hide Solution',
    clear: 'Clear',
    tryNextSet: (n) => `Try Similar Question (Set ${n})`,
    restartSet1: 'Restart from Set 1',
    allCorrectMsg: 'All answers are correct! Well done.',
    mistakeMsg: (ok, tot) => `You got ${ok} of ${tot} correct. Review the highlighted cells or try a similar question with different numbers.`,
    lastSetMistakeMsg: (ok, tot) => `You got ${ok} of ${tot} correct on Set 5. Check the worked solution below or restart from Set 1.`,
    solutionTitle: 'Worked Solution & Explanation',
    loading: 'Loading...',
  },
  ta: {
    appTitle: '12-ஆம் வகுப்பு கணக்குப்பதிவியல் பயிற்சி',
    chapterSub: 'அலகு 1: முழுமை பெறா பதிவேடுகளிலிருந்து கணக்குகள்',
    questionsHeader: 'அலகு 1 வினாக்கள்',
    solved: 'முடிந்தது',
    setLabel: 'தொகுப்பு',
    givenData: 'கொடுக்கப்பட்ட விவரங்கள்',
    answerSheet: 'விடைத்தாள் (தொகை மட்டும் தட்டச்சு செய்யவும்)',
    checkAnswer: 'விடையைச் சரிபார்',
    checking: 'சரிபார்க்கிறது...',
    showSolution: 'தீர்வு காட்டு',
    hideSolution: 'தீர்வு மறை',
    clear: 'அழி',
    tryNextSet: (n) => `இதே போன்ற புதிய வினா (தொகுப்பு ${n})`,
    restartSet1: 'தொகுப்பு 1-லிருந்து தொடங்கு',
    allCorrectMsg: 'அனைத்து விடைகளும் சரி! வாழ்த்துகள்.',
    mistakeMsg: (ok, tot) => `${tot}-இல் ${ok} விடைகள் சரி. சிவப்பு நிறக் கட்டங்களைச் சரிபார்க்கவும் அல்லது புதிய எண்களுடன் மீண்டும் முயற்சிக்கவும்.`,
    lastSetMistakeMsg: (ok, tot) => `தொகுப்பு 5-இல் ${tot}-இல் ${ok} சரி. கீழே உள்ள தீர்வைப் பார்க்கவும் அல்லது தொகுப்பு 1-லிருந்து தொடங்கவும்.`,
    solutionTitle: 'தீர்வு மற்றும் விளக்கம்',
    loading: 'ஏற்றுகிறது...',
  },
}

function fmtInr(n) {
  if (n === null || n === undefined) return ''
  const neg = n < 0
  const s = String(Math.abs(n))
  let res = s
  if (s.length > 3) {
    const last3 = s.slice(-3)
    const rest = s.slice(0, -3).replace(/\B(?=(\d{2})+(?!\d))/g, ',')
    res = `${rest},${last3}`
  }
  return neg ? `-${res}` : res
}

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
  const [expLang, setExpLang] = useState('tanglish')
  const [loading, setLoading] = useState(false)
  const [checking, setChecking] = useState(false)
  const [error, setError] = useState(null)
  const [progress, setProgress] = useState(loadProgress)

  const t = UI_TEXT[lang]

  useEffect(() => {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(progress))
  }, [progress])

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

  const solvedCount = questions.filter((q) => progress[q.id]?.solved).length

  return (
    <div className="app-shell">
      <header className="topbar">
        <div className="brand">
          <h1>{t.appTitle}</h1>
          <p>{t.chapterSub}</p>
        </div>
        <div className="topbar-actions">
          <span className="progress-pill">
            {t.solved}: {solvedCount} / {questions.length || 20}
          </span>
          <div className="lang-toggle" role="group" aria-label="Language mode">
            <button
              type="button"
              className={lang === 'en' ? 'active' : ''}
              onClick={() => setLang('en')}
            >
              English
            </button>
            <button
              type="button"
              className={lang === 'ta' ? 'active' : ''}
              onClick={() => setLang('ta')}
            >
              தமிழ்
            </button>
          </div>
        </div>
      </header>

      <div className="layout">
        <aside className="sidebar">
          <div className="sidebar-title">{t.questionsHeader}</div>
          <div className="question-list">
            {questions.map((q) => {
              const isSolved = progress[q.id]?.solved
              const qSet = progress[q.id]?.currentSet || 1
              return (
                <button
                  key={q.id}
                  type="button"
                  className={`q-item ${q.id === selectedQId ? 'active' : ''}`}
                  onClick={() => selectQuestion(q.id)}
                >
                  <span>{lang === 'ta' ? q.title_ta : q.title_en}</span>
                  <span className={`q-badge ${isSolved ? 'solved' : ''}`}>
                    {isSolved ? '✓' : `S${qSet}`}
                  </span>
                </button>
              )
            })}
          </div>
        </aside>

        <main className="workspace">
          {error && (
            <div className="feedback-banner error" style={{ marginBottom: '1rem' }}>
              <span>{error}</span>
            </div>
          )}

          {loading && <div className="card">{t.loading}</div>}

          {!loading && questionSet && (
            <>
              <section className="card">
                <div className="q-header">
                  <h2>{lang === 'ta' ? questionSet.title_ta : questionSet.title_en}</h2>
                  <div className="set-pills">
                    {[1, 2, 3, 4, 5].map((n) => (
                      <button
                        key={n}
                        type="button"
                        className={`set-pill ${setNumber === n ? 'active' : ''}`}
                        onClick={() => goToSet(n)}
                      >
                        {t.setLabel} {n}
                      </button>
                    ))}
                  </div>
                </div>

                <p className="prompt-text">
                  {lang === 'ta' ? questionSet.prompt_ta : questionSet.prompt_en}
                </p>

                <div className="table-caption">{t.givenData}</div>
                {questionSet.given_data?.tables?.map((tbl, idx) => (
                  <div key={idx} className="ledger-table-wrap">
                    <table className="acc-table">
                      <thead>
                        <tr>
                          {(lang === 'ta' ? tbl.headers_ta : tbl.headers_en).map((h, i) => (
                            <th key={i} className={i > 0 ? 'num' : ''}>{h}</th>
                          ))}
                        </tr>
                      </thead>
                      <tbody>
                        {tbl.rows.map((r, rIdx) => {
                          const cells = lang === 'ta' ? r.ta : r.en
                          return (
                            <tr key={rIdx}>
                              {cells.map((c, cIdx) => (
                                <td key={cIdx} className={cIdx > 0 ? 'num' : ''}>{c}</td>
                              ))}
                            </tr>
                          )
                        })}
                      </tbody>
                    </table>
                  </div>
                ))}

                {(lang === 'ta' ? questionSet.given_data?.notes_ta : questionSet.given_data?.notes_en)?.length > 0 && (
                  <ul className="notes-list">
                    {(lang === 'ta' ? questionSet.given_data.notes_ta : questionSet.given_data.notes_en).map((note, idx) => (
                      <li key={idx}>{note}</li>
                    ))}
                  </ul>
                )}
              </section>

              <section className="card">
                <div className="table-caption">{t.answerSheet}</div>
                {questionSet.answer_tables.map((tbl) => (
                  <div key={tbl.id} className="ledger-table-wrap">
                    <div className="table-caption">
                      {lang === 'ta' ? tbl.title_ta : tbl.title_en}
                    </div>
                    <table className="acc-table">
                      <thead>
                        <tr>
                          {tbl.columns.map((col) => (
                            <th key={col.key} className={col.type === 'amount' ? 'num' : ''}>
                              {lang === 'ta' ? col.label_ta : col.label_en}
                            </th>
                          ))}
                        </tr>
                      </thead>
                      <tbody>
                        {tbl.rows.map((row, rIdx) => (
                          <tr key={rIdx}>
                            {row.map((cell, cIdx) => {
                              if (cell.type === 'empty') {
                                return <td key={cIdx} />
                              }
                              if (cell.type === 'text') {
                                return (
                                  <td key={cIdx}>
                                    {lang === 'ta' ? cell.ta : cell.en}
                                  </td>
                                )
                              }
                              const status = checkResult?.results?.[cell.cell_id]
                              const cls =
                                status === true
                                  ? 'cell-input correct'
                                  : status === false
                                    ? 'cell-input wrong'
                                    : 'cell-input'
                              return (
                                <td key={cIdx} className="num">
                                  <input
                                    type="text"
                                    inputMode="numeric"
                                    className={cls}
                                    placeholder="0"
                                    value={answers[cell.cell_id] ?? ''}
                                    onChange={(e) => handleInputChange(cell.cell_id, e.target.value)}
                                  />
                                </td>
                              )
                            })}
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                ))}

                <div className="action-bar">
                  <button
                    type="button"
                    className="btn btn-primary"
                    onClick={handleCheck}
                    disabled={checking}
                  >
                    {checking ? t.checking : t.checkAnswer}
                  </button>
                  <button
                    type="button"
                    className="btn btn-secondary"
                    onClick={handleToggleSolution}
                  >
                    {showSolution ? t.hideSolution : t.showSolution}
                  </button>
                  <button
                    type="button"
                    className="btn btn-secondary"
                    onClick={() => {
                      setAnswers({})
                      setCheckResult(null)
                    }}
                  >
                    {t.clear}
                  </button>
                </div>

                {checkResult && (
                  <div className={`feedback-banner ${checkResult.all_correct ? 'success' : 'error'}`}>
                    <span>
                      {checkResult.all_correct
                        ? t.allCorrectMsg
                        : checkResult.next_set
                          ? t.mistakeMsg(checkResult.correct_count, checkResult.total_count)
                          : t.lastSetMistakeMsg(checkResult.correct_count, checkResult.total_count)}
                    </span>
                    {!checkResult.all_correct && checkResult.next_set && (
                      <button
                        type="button"
                        className="btn btn-warning"
                        onClick={() => goToSet(checkResult.next_set)}
                      >
                        {t.tryNextSet(checkResult.next_set)}
                      </button>
                    )}
                    {!checkResult.all_correct && checkResult.is_last_set && (
                      <button
                        type="button"
                        className="btn btn-secondary"
                        onClick={() => goToSet(1)}
                      >
                        {t.restartSet1}
                      </button>
                    )}
                  </div>
                )}
              </section>

              {showSolution && solution && (
                <section className="card">
                  <div className="table-caption">{t.solutionTitle}</div>

                  {solution.answer_tables.map((tbl) => (
                    <div key={tbl.id} className="ledger-table-wrap">
                      <div className="table-caption">
                        {lang === 'ta' ? tbl.title_ta : tbl.title_en}
                      </div>
                      <table className="acc-table">
                        <thead>
                          <tr>
                            {tbl.columns.map((col) => (
                              <th key={col.key} className={col.type === 'amount' ? 'num' : ''}>
                                {lang === 'ta' ? col.label_ta : col.label_en}
                              </th>
                            ))}
                          </tr>
                        </thead>
                        <tbody>
                          {tbl.rows.map((row, rIdx) => (
                            <tr key={rIdx}>
                              {row.map((cell, cIdx) => {
                                if (cell.type === 'empty') return <td key={cIdx} />
                                if (cell.type === 'text') {
                                  return <td key={cIdx}>{lang === 'ta' ? cell.ta : cell.en}</td>
                                }
                                return (
                                  <td key={cIdx} className="num" style={{ fontWeight: 700, color: '#065f46' }}>
                                    {fmtInr(cell.expected)}
                                  </td>
                                )
                              })}
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                  ))}

                  <div className="exp-tabs">
                    <button
                      type="button"
                      className={expLang === 'tanglish' ? 'active' : ''}
                      onClick={() => setExpLang('tanglish')}
                    >
                      Tanglish
                    </button>
                    <button
                      type="button"
                      className={expLang === 'en' ? 'active' : ''}
                      onClick={() => setExpLang('en')}
                    >
                      English
                    </button>
                    <button
                      type="button"
                      className={expLang === 'ta' ? 'active' : ''}
                      onClick={() => setExpLang('ta')}
                    >
                      தமிழ்
                    </button>
                  </div>

                  <div className="exp-box">
                    {expLang === 'tanglish'
                      ? solution.explanation_tanglish
                      : expLang === 'ta'
                        ? solution.explanation_ta
                        : solution.explanation_en}
                  </div>
                </section>
              )}
            </>
          )}
        </main>
      </div>
    </div>
  )
}

export default App
