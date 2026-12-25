import { formatInputOnBlur } from '../utils/format'

export default function AccountancyTable({
  table,
  lang,
  answers,
  checkResult,
  onInputChange,
  onEnterNext,
}) {
  const isFourCol = table.columns.length === 4
  const isTAccount =
    isFourCol &&
    (table.columns[0]?.label_en?.includes('Dr.') ||
      table.id?.includes('debtors') ||
      table.id?.includes('creditors') ||
      table.id?.includes('br') ||
      table.id?.includes('bp') ||
      table.id?.includes('trading'))

  return (
    <div className="mb-5 last:mb-0">
      <div className="mb-2 flex items-center justify-between">
        <h3 className="text-sm font-bold text-slate-900">
          {lang === 'ta' ? table.title_ta : table.title_en}
        </h3>
        {isTAccount && (
          <div className="flex items-center gap-2 text-xs font-bold">
            <span className="rounded bg-amber-100 px-2 py-0.5 text-amber-800">
              {lang === 'ta' ? 'பற்று (Dr.)' : 'Dr.'}
            </span>
            <span className="rounded bg-indigo-100 px-2 py-0.5 text-indigo-800">
              {lang === 'ta' ? 'வரவு (Cr.)' : 'Cr.'}
            </span>
          </div>
        )}
      </div>

      <div className="overflow-x-auto rounded-xl border border-slate-300 bg-white shadow-xs">
        <table className="w-full border-collapse text-sm">
          <thead>
            <tr className="bg-slate-100 text-slate-800 border-b border-slate-300">
              {table.columns.map((col, idx) => {
                const centerDivider = isFourCol && idx === 1 ? 'border-r-2 border-slate-400' : 'border-r border-slate-200 last:border-r-0'
                return (
                  <th
                    key={col.key}
                    className={`px-3 py-2.5 font-bold ${
                      col.type === 'amount' ? 'text-right w-36' : 'text-left'
                    } ${centerDivider}`}
                  >
                    {lang === 'ta' ? col.label_ta : col.label_en}
                  </th>
                )
              })}
            </tr>
          </thead>
          <tbody>
            {table.rows.map((row, rIdx) => {
              const isTotalRow = row.some(
                (c) =>
                  c.type === 'text' &&
                  (c.en === 'Total' ||
                    c.en?.startsWith('Adjusted') ||
                    c.en?.startsWith('Profit') ||
                    c.en?.startsWith('Total sales') ||
                    c.en?.startsWith('Total purchases'))
              )

              return (
                <tr
                  key={rIdx}
                  className={`border-b border-slate-200 last:border-b-0 ${
                    isTotalRow ? 'bg-slate-50/90 font-semibold' : 'hover:bg-slate-50/50'
                  }`}
                >
                  {row.map((cell, cIdx) => {
                    const centerDivider =
                      isFourCol && cIdx === 1
                        ? 'border-r-2 border-slate-400'
                        : 'border-r border-slate-200 last:border-r-0'

                    if (cell.type === 'empty') {
                      return <td key={cIdx} className={`px-3 py-2 ${centerDivider}`} />
                    }

                    if (cell.type === 'text') {
                      return (
                        <td key={cIdx} className={`px-3 py-2 text-slate-800 ${centerDivider}`}>
                          {lang === 'ta' ? cell.ta : cell.en}
                        </td>
                      )
                    }

                    const status = checkResult?.results?.[cell.cell_id]
                    const stateClasses =
                      status === true
                        ? 'border-emerald-500 bg-emerald-50 text-emerald-900 font-semibold'
                        : status === false
                          ? 'border-rose-500 bg-rose-50 text-rose-900'
                          : 'border-slate-300 bg-white text-slate-900 focus:border-blue-600 focus:ring-2 focus:ring-blue-500/20'

                    return (
                      <td key={cIdx} className={`px-2 py-1.5 text-right ${centerDivider}`}>
                        <input
                          type="text"
                          inputMode="numeric"
                          data-answer-input="true"
                          placeholder="0"
                          value={answers[cell.cell_id] ?? ''}
                          onChange={(e) => onInputChange(cell.cell_id, e.target.value)}
                          onBlur={(e) => {
                            const formatted = formatInputOnBlur(e.target.value)
                            if (formatted !== e.target.value) {
                              onInputChange(cell.cell_id, formatted)
                            }
                          }}
                          onKeyDown={(e) => {
                            if (e.key === 'Enter') {
                              e.preventDefault()
                              onEnterNext(e.currentTarget)
                            }
                          }}
                          className={`w-full rounded-md border px-2.5 py-1.5 text-right font-mono text-sm transition focus:outline-none ${stateClasses}`}
                        />
                      </td>
                    )
                  })}
                </tr>
              )
            })}
          </tbody>
        </table>
      </div>
    </div>
  )
}
