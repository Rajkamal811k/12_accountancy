export function fmtInr(n) {
  if (n === null || n === undefined || Number.isNaN(n)) return ''
  const neg = n < 0
  const s = String(Math.abs(Math.round(n)))
  let res = s
  if (s.length > 3) {
    const last3 = s.slice(-3)
    const rest = s.slice(0, -3).replace(/\B(?=(\d{2})+(?!\d))/g, ',')
    res = `${rest},${last3}`
  }
  return neg ? `-${res}` : res
}

export function parseAmount(raw) {
  if (raw === null || raw === undefined) return null
  if (typeof raw === 'number') return Math.round(raw)
  let s = String(raw).trim()
  if (!s) return null
  let isNeg = false
  if (s.startsWith('(') && s.endsWith(')')) {
    isNeg = true
    s = s.slice(1, -1).trim()
  }
  s = s.replace(/[₹,\s]/g, '')
  if (!s) return null
  const num = Number(s)
  if (Number.isNaN(num)) return null
  const rounded = Math.round(num)
  return isNeg ? -rounded : rounded
}

export function formatInputOnBlur(raw) {
  const parsed = parseAmount(raw)
  if (parsed === null) return raw
  return fmtInr(parsed)
}
