import { useEffect, useState } from 'react'
import { Clock, RotateCcw } from 'lucide-react'

export default function MockTestView({ apiBase, years, lang, dark }) {
  const [year, setYear] = useState('')
  const [marks, setMarks] = useState('1')
  const [count, setCount] = useState('10')
  const [phase, setPhase] = useState('setup') // setup | running | review
  const [questions, setQuestions] = useState([])
  const [idx, setIdx] = useState(0)
  const [selected, setSelected] = useState({})
  const [secondsLeft, setSecondsLeft] = useState(600)

  const cardCls = dark ? 'bg-slate-900 border-slate-800 text-slate-100' : 'bg-white border-slate-200 text-slate-900'
  const inputCls = dark
    ? 'border-slate-700 bg-slate-800 text-slate-100'
    : 'border-slate-300 bg-slate-50 text-slate-900'

  useEffect(() => {
    if (phase !== 'running') return
    if (secondsLeft <= 0) {
      setPhase('review')
      return
    }
    const timer = setInterval(() => setSecondsLeft((s) => s - 1), 1000)
    return () => clearInterval(timer)
  }, [phase, secondsLeft])

  const startTest = async () => {
    const params = new URLSearchParams({ marks, limit: count })
    if (year) params.set('year', year)
    const res = await fetch(`${apiBase}/api/qb/mock-test?${params.toString()}`)
    const data = await res.json()
    setQuestions(Array.isArray(data) ? data : [])
    setSelected({})
    setIdx(0)
    setSecondsLeft(Math.max(1, (Array.isArray(data) ? data.length : 10) * 60))
    setPhase('running')
  }

  const fmtTime = (sec) => {
    const m = Math.floor(sec / 60)
    const s = sec % 60
    return `${String(m).padStart(2, '0')}:${String(s).padStart(2, '0')}`
  }

  if (phase === 'setup') {
    return (
      <div className={`mx-auto max-w-xl rounded-2xl border p-6 shadow-xs ${cardCls}`}>
        <h2 className="text-xl font-bold">Mock Test</h2>
        <p className="mt-1 text-sm text-slate-500">
          Choose your exam year, marks, and number of questions to start a timed practice test.
        </p>

        <div className="mt-5 space-y-4">
          <div>
            <label className="mb-1 block text-xs font-bold uppercase text-slate-500">Select Year</label>
            <select
              value={year}
              onChange={(e) => setYear(e.target.value)}
              className={`w-full rounded-xl border px-3 py-2.5 text-sm font-semibold ${inputCls}`}
            >
              <option value="">All Years (2022–2026)</option>
              {years.map((y) => (
                <option key={y} value={y}>{y} Public Exam</option>
              ))}
            </select>
          </div>

          <div>
            <label className="mb-1 block text-xs font-bold uppercase text-slate-500">Choose Your Marks</label>
            <select
              value={marks}
              onChange={(e) => setMarks(e.target.value)}
              className={`w-full rounded-xl border px-3 py-2.5 text-sm font-semibold ${inputCls}`}
            >
              <option value="1">1 Mark (MCQs)</option>
              <option value="2">2 Marks</option>
              <option value="3">3 Marks</option>
              <option value="5">5 Marks</option>
            </select>
          </div>

          <div>
            <label className="mb-1 block text-xs font-bold uppercase text-slate-500">Number of Questions</label>
            <select
              value={count}
              onChange={(e) => setCount(e.target.value)}
              className={`w-full rounded-xl border px-3 py-2.5 text-sm font-semibold ${inputCls}`}
            >
              <option value="5">5 Questions</option>
              <option value="10">10 Questions</option>
              <option value="15">15 Questions</option>
              <option value="20">20 Questions</option>
            </select>
          </div>

          <button
            type="button"
            onClick={startTest}
            className="w-full rounded-xl bg-blue-600 py-3 text-sm font-bold text-white hover:bg-blue-700 cursor-pointer"
          >
            Start Practice Test
          </button>
        </div>
      </div>
    )
  }

  if (phase === 'review') {
    const mcqQuestions = questions.filter((q) => q.question_type === 'mcq')
    const correct = mcqQuestions.filter((q) => selected[q.id] === q.correct_option).length
    const total = mcqQuestions.length || questions.length
    const pct = total ? Math.round((correct / total) * 100) : 0

    return (
      <div className="space-y-5">
        <div className={`rounded-2xl border p-6 text-center shadow-xs ${cardCls}`}>
          <h2 className="text-2xl font-bold">Test Complete!</h2>
          {mcqQuestions.length > 0 ? (
            <div className="mt-4 flex flex-wrap justify-center gap-4">
              <div className="rounded-xl bg-blue-500/10 px-5 py-3">
                <div className="text-2xl font-bold text-blue-600 dark:text-blue-400">
                  {correct} / {total}
                </div>
                <div className="text-xs font-semibold text-slate-500">Final Score</div>
              </div>
              <div className="rounded-xl bg-indigo-500/10 px-5 py-3">
                <div className="text-2xl font-bold text-indigo-600 dark:text-indigo-400">{pct}%</div>
                <div className="text-xs font-semibold text-slate-500">Percentage</div>
              </div>
              <div className="rounded-xl bg-emerald-500/10 px-5 py-3">
                <div className="text-2xl font-bold text-emerald-600 dark:text-emerald-400">{correct}</div>
                <div className="text-xs font-semibold text-slate-500">Correct</div>
              </div>
              <div className="rounded-xl bg-rose-500/10 px-5 py-3">
                <div className="text-2xl font-bold text-rose-600 dark:text-rose-400">{total - correct}</div>
                <div className="text-xs font-semibold text-slate-500">Incorrect</div>
              </div>
            </div>
          ) : (
            <p className="mt-2 text-sm text-slate-500">Review the official answers below.</p>
          )}

          <button
            type="button"
            onClick={() => setPhase('setup')}
            className="mt-5 inline-flex items-center gap-2 rounded-xl bg-blue-600 px-5 py-2.5 text-sm font-bold text-white hover:bg-blue-700 cursor-pointer"
          >
            <RotateCcw className="h-4 w-4" /> Retry Test
          </button>
        </div>

        <div className="space-y-4">
          {questions.map((q, i) => {
            const userOpt = selected[q.id]
            const isRight = userOpt === q.correct_option
            return (
              <div key={q.id} className={`rounded-2xl border p-5 ${cardCls}`}>
                <div className="mb-2 flex items-center justify-between text-xs font-bold">
                  <span>
                    Q{i + 1} · {q.exam_session}
                  </span>
                  {q.question_type === 'mcq' && (
                    <span className={isRight ? 'text-emerald-600' : 'text-rose-600'}>
                      {isRight
                        ? '✓ Correct'
                        : `✗ Your answer: ${userOpt?.toUpperCase() || 'Skipped'} · Correct: ${q.correct_option?.toUpperCase()}`}
                    </span>
                  )}
                </div>
                <p className="text-sm font-medium">
                  {lang === 'ta' && q.question_ta ? q.question_ta : q.question_en}
                </p>
                <div className="mt-3 rounded-xl bg-slate-500/10 p-3 text-xs leading-relaxed">
                  {lang === 'tanglish' && q.answer_tanglish
                    ? q.answer_tanglish
                    : lang === 'ta' && q.answer_ta
                      ? q.answer_ta
                      : q.answer_en}
                </div>
              </div>
            )
          })}
        </div>
      </div>
    )
  }

  const current = questions[idx]

  return (
    <div className="space-y-4">
      <div className={`flex flex-wrap items-center justify-between gap-3 rounded-2xl border p-4 ${cardCls}`}>
        <div className="flex items-center gap-2 text-sm font-bold text-amber-600 dark:text-amber-400">
          <Clock className="h-4 w-4" /> {fmtTime(secondsLeft)}
        </div>

        <div className="flex flex-wrap gap-1.5">
          {questions.map((q, i) => (
            <button
              key={q.id}
              type="button"
              onClick={() => setIdx(i)}
              className={`h-8 w-8 rounded-lg text-xs font-bold cursor-pointer ${
                i === idx
                  ? 'bg-blue-600 text-white'
                  : selected[q.id]
                    ? 'bg-emerald-500/20 text-emerald-700 dark:text-emerald-300'
                    : dark
                      ? 'bg-slate-800 text-slate-300'
                      : 'bg-slate-100 text-slate-700'
              }`}
            >
              {i + 1}
            </button>
          ))}
        </div>

        <button
          type="button"
          onClick={() => setPhase('review')}
          className="rounded-xl bg-rose-600 px-4 py-2 text-xs font-bold text-white hover:bg-rose-700 cursor-pointer"
        >
          Submit Test
        </button>
      </div>

      {current && (
        <div className={`rounded-2xl border p-6 shadow-xs ${cardCls}`}>
          <div className="mb-3 flex items-center gap-2 text-xs font-bold">
            <span className="rounded-lg bg-blue-600 px-2.5 py-1 text-white">
              Question {idx + 1} of {questions.length}
            </span>
            <span className="rounded-lg bg-slate-500/10 px-2.5 py-1">{current.exam_session}</span>
          </div>

          <p className="mb-4 text-base font-medium leading-relaxed">
            {lang === 'ta' && current.question_ta ? current.question_ta : current.question_en}
          </p>

          {current.options ? (
            <div className="space-y-2.5">
              {current.options.map((opt) => (
                <button
                  key={opt.key}
                  type="button"
                  onClick={() => setSelected((prev) => ({ ...prev, [current.id]: opt.key }))}
                  className={`flex w-full items-center gap-3 rounded-xl border px-4 py-3 text-left text-sm cursor-pointer ${
                    selected[current.id] === opt.key
                      ? 'border-blue-500 bg-blue-500/10 font-semibold text-blue-700 dark:text-blue-300'
                      : dark
                        ? 'border-slate-700 bg-slate-800/50'
                        : 'border-slate-200 bg-slate-50'
                  }`}
                >
                  <span className="flex h-7 w-7 shrink-0 items-center justify-center rounded-full border border-current text-xs font-bold uppercase">
                    {opt.key}
                  </span>
                  <span>{lang === 'ta' && opt.ta ? opt.ta : opt.en}</span>
                </button>
              ))}
            </div>
          ) : (
            <div className="rounded-xl bg-slate-500/10 p-4 text-sm text-slate-500">
              Work this out on paper and click Submit Test when ready to compare with the official Answer Key.
            </div>
          )}

          <div className="mt-5 flex justify-between">
            <button
              type="button"
              disabled={idx === 0}
              onClick={() => setIdx((i) => i - 1)}
              className="rounded-xl border border-slate-300 px-4 py-2 text-sm font-semibold disabled:opacity-40 dark:border-slate-700 cursor-pointer"
            >
              Previous
            </button>
            <button
              type="button"
              disabled={idx + 1 >= questions.length}
              onClick={() => setIdx((i) => i + 1)}
              className="rounded-xl bg-slate-900 px-4 py-2 text-sm font-semibold text-white disabled:opacity-40 dark:bg-blue-600 cursor-pointer"
            >
              Next
            </button>
          </div>
        </div>
      )}
    </div>
  )
}
