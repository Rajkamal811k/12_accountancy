import { useEffect, useState } from 'react'
import { Bookmark, CheckCircle2, ChevronLeft, ChevronRight, SkipForward, XCircle } from 'lucide-react'

export default function McqPractice({
  apiBase,
  token,
  years,
  lang,
  dark,
  onSummaryRefresh,
}) {
  const [selectedYear, setSelectedYear] = useState('')
  const [questions, setQuestions] = useState([])
  const [idx, setIdx] = useState(0)
  const [selectedOpt, setSelectedOpt] = useState(null)
  const [scoredMap, setScoredMap] = useState({})
  const [loading, setLoading] = useState(true)

  const cardCls = dark ? 'bg-slate-900 border-slate-800 text-slate-100' : 'bg-white border-slate-200 text-slate-900'
  const subCls = dark ? 'text-slate-400' : 'text-slate-500'

  useEffect(() => {
    setLoading(true)
    const params = new URLSearchParams({ marks: '1' })
    if (selectedYear) params.set('year', selectedYear)
    fetch(`${apiBase}/api/qb/questions?${params.toString()}`, {
      headers: token ? { Authorization: `Bearer ${token}` } : {},
    })
      .then((r) => r.json())
      .then((data) => {
        setQuestions(Array.isArray(data) ? data : [])
        setIdx(0)
        setSelectedOpt(null)
      })
      .finally(() => setLoading(false))
  }, [apiBase, selectedYear, token])

  const current = questions[idx]
  const currentResult = current ? scoredMap[current.id] : null

  const correctCount = Object.values(scoredMap).filter((v) => v.isCorrect).length
  const wrongCount = Object.values(scoredMap).filter((v) => !v.isCorrect).length

  const handleSubmit = async () => {
    if (!current || !selectedOpt || currentResult) return
    const isCorrect = selectedOpt === current.correct_option
    setScoredMap((prev) => ({
      ...prev,
      [current.id]: { selected: selectedOpt, isCorrect },
    }))
    if (token) {
      await fetch(`${apiBase}/api/qb/questions/${current.id}/attempt`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({ is_correct: isCorrect, selected_option: selectedOpt }),
      }).catch(() => {})
      onSummaryRefresh?.()
    }
  }

  const toggleBookmark = async () => {
    if (!current || !token) return
    const res = await fetch(`${apiBase}/api/qb/bookmarks/${current.id}`, {
      method: 'POST',
      headers: { Authorization: `Bearer ${token}` },
    })
    if (res.ok) {
      const { bookmarked } = await res.json()
      setQuestions((prev) =>
        prev.map((q) => (q.id === current.id ? { ...q, is_bookmarked: bookmarked } : q))
      )
      onSummaryRefresh?.()
    }
  }

  const goTo = (nextIdx) => {
    if (nextIdx < 0 || nextIdx >= questions.length) return
    setIdx(nextIdx)
    const nextQ = questions[nextIdx]
    setSelectedOpt(scoredMap[nextQ.id]?.selected || null)
  }

  const progressPct = questions.length ? Math.round(((idx + 1) / questions.length) * 100) : 0

  return (
    <div className="space-y-4">
      <div className={`flex flex-wrap items-center justify-between gap-3 rounded-2xl border p-4 ${cardCls}`}>
        <div className="flex flex-wrap items-center gap-3">
          <label className="text-xs font-bold uppercase tracking-wider text-slate-500">
            Select Year:
          </label>
          <select
            value={selectedYear}
            onChange={(e) => setSelectedYear(e.target.value)}
            className={`rounded-xl border px-3 py-1.5 text-sm font-semibold ${
              dark ? 'border-slate-700 bg-slate-800 text-slate-100' : 'border-slate-300 bg-slate-50 text-slate-900'
            }`}
          >
            <option value="">All Years (2022–2026)</option>
            {years.map((y) => (
              <option key={y} value={y}>
                {y} Public Exam
              </option>
            ))}
          </select>
        </div>

        <div className="flex items-center gap-3 text-xs font-bold">
          <span className="inline-flex items-center gap-1 rounded-full bg-emerald-500/10 px-3 py-1 text-emerald-600 dark:text-emerald-400">
            <CheckCircle2 className="h-3.5 w-3.5" /> {correctCount} Correct
          </span>
          <span className="inline-flex items-center gap-1 rounded-full bg-rose-500/10 px-3 py-1 text-rose-600 dark:text-rose-400">
            <XCircle className="h-3.5 w-3.5" /> {wrongCount} Incorrect
          </span>
        </div>
      </div>

      {questions.length > 0 && (
        <div className="h-2 w-full overflow-hidden rounded-full bg-slate-200 dark:bg-slate-800">
          <div
            className="h-full bg-blue-600 transition-all"
            style={{ width: `${progressPct}%` }}
          />
        </div>
      )}

      {loading ? (
        <div className={`rounded-2xl border p-8 text-center text-sm ${cardCls}`}>Loading MCQs...</div>
      ) : !current ? (
        <div className={`rounded-2xl border p-8 text-center text-sm ${cardCls}`}>No MCQs found.</div>
      ) : (
        <div className={`rounded-2xl border p-5 sm:p-6 shadow-xs ${cardCls}`}>
          <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
            <div className="flex flex-wrap items-center gap-2">
              <span className="rounded-lg bg-blue-600 px-2.5 py-1 text-xs font-bold text-white">
                Q{current.question_number} ({idx + 1} / {questions.length})
              </span>
              <span className="rounded-lg bg-slate-500/10 px-2.5 py-1 text-xs font-semibold">
                {current.exam_session}
              </span>
              <span className="rounded-lg bg-indigo-500/10 px-2.5 py-1 text-xs font-semibold text-indigo-600 dark:text-indigo-400">
                {current.chapter_name}
              </span>
              {current.occurrences > 1 && (
                <span className="rounded-lg bg-rose-500/10 px-2.5 py-1 text-xs font-bold text-rose-600 dark:text-rose-400">
                  Often Repeated (×{current.occurrences})
                </span>
              )}
            </div>

            <button
              type="button"
              onClick={toggleBookmark}
              className={`inline-flex items-center gap-1.5 rounded-lg border px-3 py-1.5 text-xs font-semibold cursor-pointer ${
                current.is_bookmarked
                  ? 'border-amber-400 bg-amber-50 text-amber-700 dark:bg-amber-950/50 dark:text-amber-300'
                  : dark
                    ? 'border-slate-700 text-slate-300 hover:bg-slate-800'
                    : 'border-slate-300 text-slate-600 hover:bg-slate-50'
              }`}
            >
              <Bookmark className={`h-3.5 w-3.5 ${current.is_bookmarked ? 'fill-current' : ''}`} />
              {current.is_bookmarked ? 'Bookmarked' : 'Bookmark'}
            </button>
          </div>

          <p className="mb-5 text-base font-medium leading-relaxed">
            {lang === 'ta' && current.question_ta ? current.question_ta : current.question_en}
          </p>

          <div className="space-y-2.5">
            {(current.options || []).map((opt) => {
              const isSelected = selectedOpt === opt.key
              const isRightOpt = current.correct_option === opt.key
              let optCls = dark
                ? 'border-slate-700 bg-slate-800/60 hover:bg-slate-800'
                : 'border-slate-200 bg-slate-50/70 hover:bg-slate-100'

              if (currentResult) {
                if (isRightOpt) {
                  optCls = 'border-emerald-500 bg-emerald-500/15 text-emerald-700 dark:text-emerald-300 font-semibold'
                } else if (isSelected && !isRightOpt) {
                  optCls = 'border-rose-500 bg-rose-500/15 text-rose-700 dark:text-rose-300 font-semibold'
                }
              } else if (isSelected) {
                optCls = 'border-blue-500 bg-blue-500/10 text-blue-700 dark:text-blue-300 font-semibold'
              }

              return (
                <button
                  key={opt.key}
                  type="button"
                  disabled={Boolean(currentResult)}
                  onClick={() => setSelectedOpt(opt.key)}
                  className={`flex w-full items-center gap-3 rounded-xl border px-4 py-3 text-left text-sm transition cursor-pointer disabled:cursor-default ${optCls}`}
                >
                  <span className="flex h-7 w-7 shrink-0 items-center justify-center rounded-full border border-current text-xs font-bold uppercase">
                    {opt.key}
                  </span>
                  <span>{lang === 'ta' && opt.ta ? opt.ta : opt.en}</span>
                </button>
              )
            })}
          </div>

          <div className="mt-5 flex flex-wrap items-center justify-between gap-3">
            <div className="flex flex-wrap items-center gap-2">
              <button
                type="button"
                disabled={!selectedOpt || Boolean(currentResult)}
                onClick={handleSubmit}
                className="rounded-xl bg-blue-600 px-5 py-2.5 text-sm font-bold text-white hover:bg-blue-700 disabled:opacity-40 cursor-pointer disabled:cursor-not-allowed"
              >
                Submit Answer
              </button>
              <button
                type="button"
                disabled={idx + 1 >= questions.length}
                onClick={() => goTo(idx + 1)}
                className={`inline-flex items-center gap-1 rounded-xl border px-4 py-2.5 text-sm font-semibold cursor-pointer disabled:opacity-40 ${
                  dark ? 'border-slate-700 hover:bg-slate-800' : 'border-slate-300 hover:bg-slate-50'
                }`}
              >
                <SkipForward className="h-4 w-4" /> Skip Question
              </button>
            </div>

            <div className="flex items-center gap-2">
              <button
                type="button"
                disabled={idx === 0}
                onClick={() => goTo(idx - 1)}
                className={`inline-flex items-center gap-1 rounded-xl border px-3.5 py-2 text-sm font-semibold cursor-pointer disabled:opacity-40 ${
                  dark ? 'border-slate-700 hover:bg-slate-800' : 'border-slate-300 hover:bg-slate-50'
                }`}
              >
                <ChevronLeft className="h-4 w-4" /> Previous
              </button>
              <button
                type="button"
                disabled={idx + 1 >= questions.length}
                onClick={() => goTo(idx + 1)}
                className={`inline-flex items-center gap-1 rounded-xl border px-3.5 py-2 text-sm font-semibold cursor-pointer disabled:opacity-40 ${
                  dark ? 'border-slate-700 hover:bg-slate-800' : 'border-slate-300 hover:bg-slate-50'
                }`}
              >
                Next <ChevronRight className="h-4 w-4" />
              </button>
            </div>
          </div>

          {currentResult && (
            <div
              className={`mt-5 rounded-xl border p-4 text-sm ${
                currentResult.isCorrect
                  ? 'border-emerald-500/40 bg-emerald-500/10'
                  : 'border-rose-500/40 bg-rose-500/10'
              }`}
            >
              <div className="font-bold">
                {currentResult.isCorrect
                  ? '✓ Correct Answer!'
                  : `✗ Incorrect. Correct Answer: Option (${current.correct_option?.toUpperCase()})`}
              </div>
              <div className={`mt-2 text-sm leading-relaxed ${subCls}`}>
                {lang === 'tanglish' && current.answer_tanglish
                  ? current.answer_tanglish
                  : lang === 'ta' && current.answer_ta
                    ? current.answer_ta
                    : current.answer_en || 'Answer not available'}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  )
}
