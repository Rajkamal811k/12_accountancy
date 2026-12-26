import { useEffect, useState } from 'react'
import { Bookmark, Eye, EyeOff, Flame, Search } from 'lucide-react'
import { fmtInr } from '../utils/format'

export default function QuestionBankList({
  apiBase,
  token,
  summary,
  initialFilter,
  initialSearch,
  lang,
  dark,
  onSummaryRefresh,
}) {
  const [year, setYear] = useState(initialFilter?.year ? String(initialFilter.year) : '')
  const [marks, setMarks] = useState(initialFilter?.marks ? String(initialFilter.marks) : '')
  const [chapter, setChapter] = useState('')
  const [search, setSearch] = useState(initialSearch || '')
  const [repeatedOnly, setRepeatedOnly] = useState(Boolean(initialFilter?.repeated_only))
  const [bookmarkedOnly, setBookmarkedOnly] = useState(Boolean(initialFilter?.bookmarked_only))
  const [questions, setQuestions] = useState([])
  const [openAnswers, setOpenAnswers] = useState({})
  const [loading, setLoading] = useState(true)

  const cardCls = dark ? 'bg-slate-900 border-slate-800 text-slate-100' : 'bg-white border-slate-200 text-slate-900'
  const inputCls = dark
    ? 'border-slate-700 bg-slate-800 text-slate-100'
    : 'border-slate-300 bg-slate-50 text-slate-900'

  useEffect(() => {
    setLoading(true)
    const params = new URLSearchParams()
    if (year) params.set('year', year)
    if (marks) params.set('marks', marks)
    if (chapter) params.set('chapter', chapter)
    if (search.trim()) params.set('search', search.trim())
    if (repeatedOnly) params.set('repeated_only', 'true')
    if (bookmarkedOnly) params.set('bookmarked_only', 'true')

    fetch(`${apiBase}/api/qb/questions?${params.toString()}`, {
      headers: token ? { Authorization: `Bearer ${token}` } : {},
    })
      .then((r) => r.json())
      .then((data) => setQuestions(Array.isArray(data) ? data : []))
      .finally(() => setLoading(false))
  }, [apiBase, token, year, marks, chapter, search, repeatedOnly, bookmarkedOnly])

  const toggleAnswer = (id) => {
    setOpenAnswers((prev) => ({ ...prev, [id]: !prev[id] }))
  }

  const toggleBookmark = async (id) => {
    if (!token) return
    const res = await fetch(`${apiBase}/api/qb/bookmarks/${id}`, {
      method: 'POST',
      headers: { Authorization: `Bearer ${token}` },
    })
    if (res.ok) {
      const { bookmarked } = await res.json()
      setQuestions((prev) =>
        prev
          .map((q) => (q.id === id ? { ...q, is_bookmarked: bookmarked } : q))
          .filter((q) => (!bookmarkedOnly ? true : q.is_bookmarked))
      )
      onSummaryRefresh?.()
    }
  }

  return (
    <div className="space-y-4">
      <div className={`rounded-2xl border p-4 space-y-3 ${cardCls}`}>
        <div className="grid grid-cols-1 gap-2.5 sm:grid-cols-2 lg:grid-cols-4">
          <div className="relative">
            <Search className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400" />
            <input
              type="text"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search questions or keywords..."
              className={`w-full rounded-xl border py-2 pl-9 pr-3 text-sm ${inputCls}`}
            />
          </div>

          <select
            value={year}
            onChange={(e) => setYear(e.target.value)}
            className={`rounded-xl border px-3 py-2 text-sm font-semibold ${inputCls}`}
          >
            <option value="">All Years</option>
            {(summary?.years || []).map((y) => (
              <option key={y} value={y}>
                {y}
              </option>
            ))}
          </select>

          <select
            value={marks}
            onChange={(e) => setMarks(e.target.value)}
            className={`rounded-xl border px-3 py-2 text-sm font-semibold ${inputCls}`}
          >
            <option value="">All Marks</option>
            <option value="1">1 Mark (MCQs)</option>
            <option value="2">2 Marks</option>
            <option value="3">3 Marks</option>
            <option value="5">5 Marks</option>
          </select>

          <select
            value={chapter}
            onChange={(e) => setChapter(e.target.value)}
            className={`rounded-xl border px-3 py-2 text-sm font-semibold ${inputCls}`}
          >
            <option value="">All Chapters</option>
            {(summary?.chapters || []).map((c) => (
              <option key={c} value={c}>
                {c}
              </option>
            ))}
          </select>
        </div>

        <div className="flex flex-wrap items-center justify-between gap-2 text-xs font-semibold">
          <div className="flex flex-wrap gap-2">
            <button
              type="button"
              onClick={() => setRepeatedOnly((v) => !v)}
              className={`inline-flex items-center gap-1.5 rounded-lg border px-3 py-1.5 cursor-pointer ${
                repeatedOnly
                  ? 'border-rose-500 bg-rose-500/10 text-rose-600 dark:text-rose-400'
                  : dark
                    ? 'border-slate-700 text-slate-300'
                    : 'border-slate-300 text-slate-600'
              }`}
            >
              <Flame className="h-3.5 w-3.5" /> Repeated Questions
            </button>
            <button
              type="button"
              onClick={() => setBookmarkedOnly((v) => !v)}
              className={`inline-flex items-center gap-1.5 rounded-lg border px-3 py-1.5 cursor-pointer ${
                bookmarkedOnly
                  ? 'border-amber-500 bg-amber-500/10 text-amber-600 dark:text-amber-400'
                  : dark
                    ? 'border-slate-700 text-slate-300'
                    : 'border-slate-300 text-slate-600'
              }`}
            >
              <Bookmark className="h-3.5 w-3.5" /> Bookmarked Questions
            </button>
          </div>
          <span className="text-slate-500">Showing {questions.length} questions</span>
        </div>
      </div>

      {loading ? (
        <div className={`rounded-2xl border p-8 text-center text-sm ${cardCls}`}>Loading questions...</div>
      ) : questions.length === 0 ? (
        <div className={`rounded-2xl border p-8 text-center text-sm ${cardCls}`}>
          No matching questions found. Try clearing a filter.
        </div>
      ) : (
        <div className="space-y-4">
          {questions.map((q) => {
            const isOpen = Boolean(openAnswers[q.id])
            return (
              <div key={q.id} className={`rounded-2xl border p-5 shadow-xs ${cardCls}`}>
                <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
                  <div className="flex flex-wrap items-center gap-2">
                    <span className="rounded-lg bg-blue-600 px-2.5 py-1 text-xs font-bold text-white">
                      Q{q.question_number}{q.sub_part ? `(${q.sub_part})` : ''}
                    </span>
                    <span className="rounded-lg bg-purple-500/10 px-2.5 py-1 text-xs font-bold text-purple-600 dark:text-purple-400">
                      {q.marks} {q.marks === 1 ? 'Mark' : 'Marks'}
                    </span>
                    <span className="rounded-lg bg-slate-500/10 px-2.5 py-1 text-xs font-semibold">
                      {q.exam_session}
                    </span>
                    <span className="rounded-lg bg-indigo-500/10 px-2.5 py-1 text-xs font-semibold text-indigo-600 dark:text-indigo-400">
                      {q.chapter_name}
                    </span>
                    {q.occurrences > 1 && (
                      <span className="rounded-lg bg-rose-500/10 px-2.5 py-1 text-xs font-bold text-rose-600 dark:text-rose-400">
                        Often Repeated ({q.appeared_years.join(', ')})
                      </span>
                    )}
                  </div>

                  <button
                    type="button"
                    onClick={() => toggleBookmark(q.id)}
                    className={`inline-flex items-center gap-1 rounded-lg border px-2.5 py-1 text-xs font-semibold cursor-pointer ${
                      q.is_bookmarked
                        ? 'border-amber-400 bg-amber-50 text-amber-700 dark:bg-amber-950/50 dark:text-amber-300'
                        : dark
                          ? 'border-slate-700 text-slate-300'
                          : 'border-slate-300 text-slate-600'
                    }`}
                  >
                    <Bookmark className={`h-3.5 w-3.5 ${q.is_bookmarked ? 'fill-current' : ''}`} />
                    {q.is_bookmarked ? 'Saved' : 'Bookmark'}
                  </button>
                </div>

                <p className="text-base leading-relaxed">
                  {lang === 'ta' && q.question_ta ? q.question_ta : q.question_en}
                </p>

                {q.options && (
                  <div className="mt-3 grid grid-cols-1 gap-2 sm:grid-cols-2">
                    {q.options.map((opt) => (
                      <div
                        key={opt.key}
                        className={`rounded-lg border px-3 py-2 text-xs ${
                          isOpen && opt.key === q.correct_option
                            ? 'border-emerald-500 bg-emerald-500/15 font-bold text-emerald-700 dark:text-emerald-300'
                            : dark
                              ? 'border-slate-800 bg-slate-800/50'
                              : 'border-slate-200 bg-slate-50'
                        }`}
                      >
                        <span className="font-bold uppercase mr-1.5">({opt.key})</span>
                        {lang === 'ta' && opt.ta ? opt.ta : opt.en}
                      </div>
                    ))}
                  </div>
                )}

                <div className="mt-4 flex flex-wrap items-center justify-between gap-2">
                  <button
                    type="button"
                    onClick={() => toggleAnswer(q.id)}
                    className="inline-flex items-center gap-1.5 rounded-xl bg-slate-900 px-4 py-2 text-xs font-bold text-white hover:bg-slate-800 dark:bg-blue-600 dark:hover:bg-blue-700 cursor-pointer"
                  >
                    {isOpen ? <EyeOff className="h-3.5 w-3.5" /> : <Eye className="h-3.5 w-3.5" />}
                    {isOpen ? 'Hide Answer' : 'Show Answer'}
                  </button>
                  <span className="text-[11px] text-slate-400">
                    Source: {q.source_qp_file?.slice(0, 38)}...
                  </span>
                </div>

                {isOpen && (
                  <div className="mt-4 space-y-4 rounded-xl border border-emerald-500/30 bg-emerald-500/5 p-4 text-sm">
                    <div className="leading-relaxed whitespace-pre-line">
                      {lang === 'tanglish' && q.answer_tanglish
                        ? q.answer_tanglish
                        : lang === 'ta' && q.answer_ta
                          ? q.answer_ta
                          : q.answer_en || 'Answer not available'}
                    </div>

                    {Array.isArray(q.answer_tables) &&
                      q.answer_tables.map((tbl) => (
                        <div key={tbl.id} className="overflow-x-auto rounded-xl border border-slate-300 dark:border-slate-700">
                          <div className="bg-slate-100 px-3 py-2 text-xs font-bold dark:bg-slate-800">
                            {lang === 'ta' ? tbl.title_ta : tbl.title_en}
                          </div>
                          <table className="w-full border-collapse text-xs">
                            <thead>
                              <tr className="border-b border-slate-300 dark:border-slate-700">
                                {tbl.columns.map((col) => (
                                  <th
                                    key={col.key}
                                    className={`px-3 py-2 font-bold ${
                                      col.type === 'amount' ? 'text-right' : 'text-left'
                                    }`}
                                  >
                                    {lang === 'ta' ? col.label_ta : col.label_en}
                                  </th>
                                ))}
                              </tr>
                            </thead>
                            <tbody>
                              {tbl.rows.map((row, rIdx) => (
                                <tr key={rIdx} className="border-b border-slate-200 last:border-b-0 dark:border-slate-800">
                                  {row.map((cell, cIdx) => {
                                    if (cell.type === 'empty') return <td key={cIdx} className="px-3 py-1.5" />
                                    if (cell.type === 'text') {
                                      return (
                                        <td key={cIdx} className="px-3 py-1.5">
                                          {lang === 'ta' ? cell.ta : cell.en}
                                        </td>
                                      )
                                    }
                                    return (
                                      <td key={cIdx} className="px-3 py-1.5 text-right font-mono font-bold text-emerald-700 dark:text-emerald-400">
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
                  </div>
                )}
              </div>
            )
          })}
        </div>
      )}
    </div>
  )
}
