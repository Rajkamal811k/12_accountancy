import { fmtInr, parseAmount } from '../utils/format'

export default function SolutionPanel({
  solution,
  lang,
  expLang,
  setExpLang,
  answers,
  checkResult,
}) {
  if (!solution) return null

  return (
    <section className="rounded-2xl border border-emerald-200 bg-white p-5 shadow-sm transition-all">
      <div className="mb-4 flex flex-wrap items-center justify-between gap-3 border-b border-slate-200 pb-3">
        <div>
          <h3 className="text-base font-bold text-slate-900">
            {lang === 'ta'
              ? 'தீர்வு மற்றும் விளக்கம்'
              : lang === 'tanglish'
                ? 'Worked Solution & Easy Explanation'
                : 'Worked Solution & Explanation'}
          </h3>
          <p className="text-xs text-slate-500">
            {lang === 'ta'
              ? 'தவறான விடைகளுக்குப் பக்கத்தில் சரியான விடை காட்டப்படும்.'
              : lang === 'tanglish'
                ? 'Thappu panna box pakkathulaye correct answer green-la kaattum.'
                : 'Wrong entries (if any) are shown side-by-side with the correct figures.'}
          </p>
        </div>

        <div className="inline-flex rounded-lg border border-slate-200 bg-slate-100 p-0.5">
          {[
            { id: 'tanglish', label: 'Tanglish' },
            { id: 'en', label: 'English' },
            { id: 'ta', label: 'தமிழ்' },
          ].map((tab) => (
            <button
              key={tab.id}
              type="button"
              onClick={() => setExpLang(tab.id)}
              className={`rounded-md px-3 py-1 text-xs font-semibold transition cursor-pointer ${
                expLang === tab.id
                  ? 'bg-slate-900 text-white shadow-xs'
                  : 'text-slate-600 hover:text-slate-900'
              }`}
            >
              {tab.label}
            </button>
          ))}
        </div>
      </div>

      <div className="mb-5 rounded-xl border border-blue-100 bg-blue-50/60 p-4 text-sm leading-relaxed text-slate-800 whitespace-pre-line">
        {expLang === 'tanglish'
          ? solution.explanation_tanglish
          : expLang === 'ta'
            ? solution.explanation_ta
            : solution.explanation_en}
      </div>

      <div className="space-y-5">
        {solution.answer_tables.map((tbl) => {
          const isFourCol = tbl.columns.length === 4
          return (
            <div key={tbl.id}>
              <h4 className="mb-1.5 text-sm font-bold text-slate-800">
                {lang === 'ta' ? tbl.title_ta : tbl.title_en}
              </h4>
              <div className="overflow-x-auto rounded-xl border border-slate-300">
                <table className="w-full border-collapse text-sm">
                  <thead>
                    <tr className="bg-slate-100 text-slate-800 border-b border-slate-300">
                      {tbl.columns.map((col, idx) => (
                        <th
                          key={col.key}
                          className={`px-3 py-2 font-bold ${
                            col.type === 'amount' ? 'text-right w-44' : 'text-left'
                          } ${
                            isFourCol && idx === 1
                              ? 'border-r-2 border-slate-400'
                              : 'border-r border-slate-200 last:border-r-0'
                          }`}
                        >
                          {lang === 'ta' ? col.label_ta : col.label_en}
                        </th>
                      ))}
                    </tr>
                  </thead>
                  <tbody>
                    {tbl.rows.map((row, rIdx) => (
                      <tr key={rIdx} className="border-b border-slate-200 last:border-b-0">
                        {row.map((cell, cIdx) => {
                          const divCls =
                            isFourCol && cIdx === 1
                              ? 'border-r-2 border-slate-400'
                              : 'border-r border-slate-200 last:border-r-0'
                          if (cell.type === 'empty') {
                            return <td key={cIdx} className={`px-3 py-2 ${divCls}`} />
                          }
                          if (cell.type === 'text') {
                            return (
                              <td key={cIdx} className={`px-3 py-2 text-slate-800 ${divCls}`}>
                                {lang === 'ta' ? cell.ta : cell.en}
                              </td>
                            )
                          }

                          const userRaw = answers[cell.cell_id]
                          const userNum = parseAmount(userRaw)
                          const wasWrong =
                            checkResult?.results?.[cell.cell_id] === false && userNum !== null

                          return (
                            <td key={cIdx} className={`px-3 py-2 text-right font-mono ${divCls}`}>
                              {wasWrong && (
                                <span className="mr-2 text-xs text-rose-600 line-through">
                                  {fmtInr(userNum)}
                                </span>
                              )}
                              <span className="font-bold text-emerald-700">
                                {fmtInr(cell.expected)}
                              </span>
                            </td>
                          )
                        })}
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )
        })}
      </div>
    </section>
  )
}
