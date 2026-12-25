import { useState } from 'react'
import { fmtInr } from '../utils/format'

export default function CalculatorDrawer({ open, onClose, lang }) {
  const [expr, setExpr] = useState('')
  const [result, setResult] = useState(null)
  const [copied, setCopied] = useState(false)

  if (!open) return null

  const evaluate = (input) => {
    const cleaned = input.replace(/[^0-9+\-*/().% ]/g, '')
    if (!cleaned.trim()) return null
    try {
      const normalized = cleaned.replace(/(\d+(?:\.\d+)?)%/g, '($1/100)')
      const val = Function(`"use strict"; return (${normalized})`)()
      return typeof val === 'number' && Number.isFinite(val) ? val : null
    } catch {
      return null
    }
  }

  const handlePress = (token) => {
    setCopied(false)
    if (token === 'AC') {
      setExpr('')
      setResult(null)
      return
    }
    if (token === 'DEL') {
      const next = expr.slice(0, -1)
      setExpr(next)
      setResult(evaluate(next))
      return
    }
    if (token === '=') {
      const val = evaluate(expr)
      if (val !== null) {
        setResult(val)
        setExpr(String(Math.round(val * 100) / 100))
      }
      return
    }
    const next = expr + token
    setExpr(next)
    setResult(evaluate(next))
  }

  const handleCopy = () => {
    const val = result ?? evaluate(expr)
    if (val === null) return
    navigator.clipboard?.writeText(String(Math.round(val)))
    setCopied(true)
    setTimeout(() => setCopied(false), 1500)
  }

  const keys = [
    ['AC', 'DEL', '%', '/'],
    ['7', '8', '9', '*'],
    ['4', '5', '6', '-'],
    ['1', '2', '3', '+'],
    ['0', '00', '.', '='],
  ]

  return (
    <div className="fixed bottom-4 right-4 z-40 w-72 rounded-2xl border border-slate-300 bg-white shadow-2xl overflow-hidden">
      <div className="flex items-center justify-between bg-slate-900 px-3.5 py-2.5 text-white">
        <span className="text-xs font-semibold tracking-wide uppercase">
          {lang === 'ta' ? 'கணக்கீட்டுப் பலகை' : 'Rough Calculator'}
        </span>
        <button
          type="button"
          onClick={onClose}
          className="rounded px-1.5 py-0.5 text-xs text-slate-300 hover:bg-slate-800 hover:text-white cursor-pointer"
        >
          ✕
        </button>
      </div>

      <div className="bg-slate-50 p-3 border-b border-slate-200">
        <input
          type="text"
          value={expr}
          onChange={(e) => {
            setExpr(e.target.value)
            setResult(evaluate(e.target.value))
          }}
          onKeyDown={(e) => {
            if (e.key === 'Enter') handlePress('=')
          }}
          placeholder="0"
          className="w-full bg-transparent text-right text-lg font-mono font-semibold text-slate-900 focus:outline-none"
        />
        <div className="mt-1 flex items-center justify-between text-xs text-slate-500">
          <button
            type="button"
            onClick={handleCopy}
            className="rounded bg-slate-200 px-2 py-0.5 font-medium text-slate-700 hover:bg-slate-300 cursor-pointer"
          >
            {copied ? (lang === 'ta' ? 'நகலெடுக்கப்பட்டது' : 'Copied!') : (lang === 'ta' ? 'நகலெடு' : 'Copy')}
          </button>
          <span className="font-mono font-semibold text-emerald-700">
            {result !== null ? `= ₹${fmtInr(result)}` : ''}
          </span>
        </div>
      </div>

      <div className="grid grid-cols-4 gap-1.5 p-2.5 bg-white">
        {keys.flat().map((k) => {
          const isOp = ['/', '*', '-', '+', '='].includes(k)
          const isCtrl = ['AC', 'DEL', '%'].includes(k)
          return (
            <button
              key={k}
              type="button"
              onClick={() => handlePress(k)}
              className={`rounded-lg py-2 text-sm font-semibold transition cursor-pointer ${
                k === '='
                  ? 'bg-blue-600 text-white hover:bg-blue-700'
                  : isOp
                    ? 'bg-blue-50 text-blue-700 hover:bg-blue-100'
                    : isCtrl
                      ? 'bg-slate-100 text-slate-700 hover:bg-slate-200'
                      : 'bg-slate-50 text-slate-900 hover:bg-slate-100 border border-slate-200'
              }`}
            >
              {k}
            </button>
          )
        })}
      </div>
    </div>
  )
}
