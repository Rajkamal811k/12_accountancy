import { useState } from 'react'
import './App.css'

const DEFAULT_API_URL = import.meta.env.VITE_API_URL || 'https://12-accountancy-sps9.vercel.app'

function App() {
  const [apiUrl, setApiUrl] = useState(DEFAULT_API_URL)
  const [healthResult, setHealthResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)

  const checkBackend = async () => {
    const baseUrl = apiUrl.trim().replace(/\/+$/, '')
    if (!baseUrl) {
      setError('Please enter the backend URL or set VITE_API_URL.')
      return
    }
    setLoading(true)
    setError(null)
    setHealthResult(null)
    try {
      const res = await fetch(`${baseUrl}/api/health`)
      if (!res.ok) {
        throw new Error(`HTTP ${res.status}`)
      }
      const data = await res.json()
      setHealthResult(data)
    } catch (err) {
      setError(err.message || 'Failed to connect to backend')
    } finally {
      setLoading(false)
    }
  }

  return (
    <main style={{ maxWidth: 640, margin: '4rem auto', padding: '0 1.5rem', fontFamily: 'system-ui, sans-serif' }}>
      <h1>12th Accountancy</h1>
      <p>Frontend deployed and ready. Once the FastAPI backend is deployed, test the connection below.</p>

      <div style={{ display: 'flex', gap: '0.5rem', marginTop: '1.5rem' }}>
        <input
          type="url"
          placeholder="https://your-backend.vercel.app"
          value={apiUrl}
          onChange={(e) => setApiUrl(e.target.value)}
          style={{ flex: 1, padding: '0.6rem 0.8rem', borderRadius: 6, border: '1px solid #ccc' }}
        />
        <button
          type="button"
          onClick={checkBackend}
          disabled={loading}
          style={{ padding: '0.6rem 1.2rem', borderRadius: 6, cursor: 'pointer' }}
        >
          {loading ? 'Checking...' : 'Check Backend'}
        </button>
      </div>

      {error && (
        <pre style={{ marginTop: '1rem', padding: '1rem', background: '#fee2e2', color: '#991b1b', borderRadius: 6, overflowX: 'auto' }}>
          Error: {error}
        </pre>
      )}

      {healthResult && (
        <pre style={{ marginTop: '1rem', padding: '1rem', background: '#ecfdf5', color: '#065f46', borderRadius: 6, overflowX: 'auto' }}>
          {JSON.stringify(healthResult, null, 2)}
        </pre>
      )}
    </main>
  )
}

export default App
