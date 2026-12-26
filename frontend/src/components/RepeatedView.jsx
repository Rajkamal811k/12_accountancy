import { useEffect, useState } from 'react'
import { Eye, EyeOff, Flame } from 'lucide-react'

export default function RepeatedView({ apiBase, lang, dark }) {
  const [items, setItems] = useState([])
  const [openMap, setOpenMap] = useState({})
  const [loading, setLoading] = useState(true)

  const cardCls = dark ? 'bg-slate-900 border-slate-800 text-slate-100' : 'bg-white border-slate-200 text-slate-900'

  useEffect(() => {
    setLoading(true)
    fetch(`${apiBase}/api/qb/repeated`)
      .then((r) => r.json())
      .then((data) => setItems(Array.isArray(data) ? data : []))
      .finally(() => setLoading(false))
  }, [apiBase])

  if (loading) {
    return <div className={`rounded-2xl border p-8 text-center text-sm ${cardCls}`}>Loading repeated questions...</div>
  }

  return (
    <div className="space-y-4">
      <div className={`rounded-2xl border p-5 ${cardCls}`}>
        <div className="flex items-center gap-2 text-lg font-bold">
          <Flame className="h-5 w-5 text-rose-500" />
          Important &amp; Often Repeated Questions ({items.length})
        </div>
        <p className="mt-1 text-sm text-slate-500">
          Questions that appeared in multiple Public Exam papers (2022–2026) with their official answers.
        </p>
      </div>

      {items.map((item) => {
        const isOpen = Boolean(openMap[item.repeat_group])
        return (
          <div key={item.repeat_group} className={`rounded-2xl border p-5 shadow-xs ${cardCls}`}>
            <div className="mb-3 flex flex-wrap items-center gap-2">
              <span className="rounded-lg bg-rose-500/15 px-2.5 py-1 text-xs font-bold text-rose-600 dark:text-rose-400">
                Often Repeated · {item.occurrences} Times
              </span>
              <span className="rounded-lg bg-purple-500/10 px-2.5 py-1 text-xs font-bold text-purple-600 dark:text-purple-400">
                {item.marks} {item.marks === 1 ? 'Mark' : 'Marks'}
              </span>
              <span className="rounded-lg bg-slate-500/10 px-2.5 py-1 text-xs font-semibold">
                Years: {(item.years || []).join(', ')}
              </span>
              <span className="rounded-lg bg-indigo-500/10 px-2.5 py-1 text-xs font-semibold text-indigo-600 dark:text-indigo-400">
                {item.chapter_name}
              </span>
            </div>

            <p className="text-base leading-relaxed">
              {lang === 'ta' && item.question_ta ? item.question_ta : item.question_en}
            </p>

            {item.options && (
              <div className="mt-3 grid grid-cols-1 gap-2 sm:grid-cols-2">
                {item.options.map((opt) => (
                  <div
                    key={opt.key}
                    className={`rounded-lg border px-3 py-2 text-xs ${
                      isOpen && opt.key === item.correct_option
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

            <div className="mt-4">
              <button
                type="button"
                onClick={() =>
                  setOpenMap((prev) => ({ ...prev, [item.repeat_group]: !prev[item.repeat_group] }))
                }
                className="inline-flex items-center gap-1.5 rounded-xl bg-slate-900 px-4 py-2 text-xs font-bold text-white hover:bg-slate-800 dark:bg-blue-600 dark:hover:bg-blue-700 cursor-pointer"
              >
                {isOpen ? <EyeOff className="h-3.5 w-3.5" /> : <Eye className="h-3.5 w-3.5" />}
                {isOpen ? 'Hide Answer' : 'Show Answer'}
              </button>
            </div>

            {isOpen && (
              <div className="mt-4 rounded-xl border border-emerald-500/30 bg-emerald-500/5 p-4 text-sm leading-relaxed">
                {lang === 'tanglish' && item.answer_tanglish
                  ? item.answer_tanglish
                  : lang === 'ta' && item.answer_ta
                    ? item.answer_ta
                    : item.answer_en || 'Answer not available'}
              </div>
            )}
          </div>
        )
      })}
    </div>
  )
}
