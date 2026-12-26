import { useCallback, useEffect, useState } from 'react'
import { Bookmark, Home, LogOut, Moon, Sun } from 'lucide-react'
import HomeDashboard from './components/HomeDashboard'
import LoginScreen from './components/LoginScreen'
import McqPractice from './components/McqPractice'
import MockTestView from './components/MockTestView'
import QuestionBankList from './components/QuestionBankList'
import RepeatedView from './components/RepeatedView'
import { supabase } from './lib/supabase'

const API_BASE = (import.meta.env.VITE_API_URL || 'https://12-accountancy-sps9.vercel.app').replace(/\/+$/, '')

function App() {
  const [session, setSession] = useState(null)
  const [authLoading, setAuthLoading] = useState(Boolean(supabase))
  const [lang, setLang] = useState('en')
  const [dark, setDark] = useState(() => localStorage.getItem('acc12_theme') === 'dark')
  const [view, setView] = useState('home') // home | mcq | browse | repeated | mock
  const [browseFilter, setBrowseFilter] = useState({})
  const [searchQuery, setSearchQuery] = useState('')
  const [summary, setSummary] = useState(null)

  useEffect(() => {
    localStorage.setItem('acc12_theme', dark ? 'dark' : 'light')
  }, [dark])

  useEffect(() => {
    if (!supabase) {
      setAuthLoading(false)
      return
    }
    supabase.auth.getSession().then(({ data }) => {
      setSession(data.session ?? null)
      setAuthLoading(false)
    })
    const { data: listener } = supabase.auth.onAuthStateChange((_event, nextSession) => {
      setSession(nextSession ?? null)
      setAuthLoading(false)
    })
    return () => {
      listener.subscription.unsubscribe()
    }
  }, [])

  const fetchSummary = useCallback(() => {
    fetch(`${API_BASE}/api/qb/summary`, {
      headers: session?.access_token ? { Authorization: `Bearer ${session.access_token}` } : {},
    })
      .then((r) => (r.ok ? r.json() : null))
      .then((data) => {
        if (data) setSummary(data)
      })
      .catch(() => {})
  }, [session?.access_token])

  useEffect(() => {
    if (session) fetchSummary()
  }, [session, fetchSummary])

  const handleNavigate = (nextView, filterOpts = {}) => {
    setBrowseFilter(filterOpts)
    setView(nextView)
  }

  const handleSearchSubmit = () => {
    setBrowseFilter({})
    setView('browse')
  }

  if (authLoading) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-slate-50 text-sm text-slate-500">
        Loading...
      </div>
    )
  }

  if (!session) {
    return <LoginScreen />
  }

  const token = session.access_token
  const userName = session.user?.user_metadata?.full_name || session.user?.email || 'Student'
  const avatarUrl = session.user?.user_metadata?.avatar_url

  return (
    <div
      className={`min-h-screen transition-colors ${
        dark ? 'dark bg-slate-950 text-slate-100' : 'bg-slate-50 text-slate-900'
      }`}
    >
      <header
        className={`sticky top-0 z-20 border-b backdrop-blur-sm ${
          dark ? 'border-slate-800 bg-slate-900/95' : 'border-slate-200 bg-white/95'
        }`}
      >
        <div className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-3 px-4 py-3">
          <div className="flex items-center gap-2.5">
            <button
              type="button"
              onClick={() => handleNavigate('home')}
              className={`inline-flex items-center gap-1.5 rounded-xl px-3 py-1.5 text-sm font-bold cursor-pointer ${
                view === 'home'
                  ? 'bg-blue-600 text-white'
                  : dark
                    ? 'bg-slate-800 text-slate-200 hover:bg-slate-700'
                    : 'bg-slate-100 text-slate-800 hover:bg-slate-200'
              }`}
            >
              <Home className="h-4 w-4" /> Home
            </button>
            <span className="hidden text-sm font-bold sm:inline">12th Accountancy Question Bank</span>
          </div>

          <div className="flex flex-wrap items-center gap-2">
            <button
              type="button"
              onClick={() => handleNavigate('browse', { bookmarked_only: true })}
              className={`inline-flex items-center gap-1.5 rounded-lg border px-2.5 py-1.5 text-xs font-semibold cursor-pointer ${
                dark
                  ? 'border-slate-700 text-slate-200 hover:bg-slate-800'
                  : 'border-slate-300 text-slate-700 hover:bg-slate-100'
              }`}
            >
              <Bookmark className="h-3.5 w-3.5 text-amber-500" />
              <span className="hidden sm:inline">My Bookmarks</span>
            </button>

            <div
              className={`inline-flex overflow-hidden rounded-lg border p-0.5 ${
                dark ? 'border-slate-700 bg-slate-800' : 'border-slate-300 bg-slate-100'
              }`}
            >
              {[
                { id: 'en', label: 'English' },
                { id: 'ta', label: 'தமிழ்' },
                { id: 'tanglish', label: 'Tanglish' },
              ].map((mode) => (
                <button
                  key={mode.id}
                  type="button"
                  onClick={() => setLang(mode.id)}
                  className={`rounded-md px-2.5 py-1 text-xs font-semibold transition cursor-pointer ${
                    lang === mode.id
                      ? 'bg-blue-600 text-white'
                      : dark
                        ? 'text-slate-300 hover:text-white'
                        : 'text-slate-600 hover:text-slate-900'
                  }`}
                >
                  {mode.label}
                </button>
              ))}
            </div>

            <button
              type="button"
              aria-label="Toggle Light/Dark Mode"
              onClick={() => setDark((d) => !d)}
              className={`rounded-lg border p-1.5 cursor-pointer ${
                dark
                  ? 'border-slate-700 bg-slate-800 text-amber-300 hover:bg-slate-700'
                  : 'border-slate-300 bg-white text-slate-700 hover:bg-slate-100'
              }`}
            >
              {dark ? <Sun className="h-4 w-4" /> : <Moon className="h-4 w-4" />}
            </button>

            <div className="flex items-center gap-2 border-l border-slate-300 pl-2 dark:border-slate-700">
              {avatarUrl && (
                <img
                  src={avatarUrl}
                  alt={userName}
                  className="h-7 w-7 rounded-full border border-slate-300"
                />
              )}
              <button
                type="button"
                onClick={() => supabase?.auth.signOut()}
                className={`inline-flex items-center gap-1 rounded-lg border px-2.5 py-1 text-xs font-semibold cursor-pointer ${
                  dark
                    ? 'border-slate-700 text-slate-300 hover:bg-slate-800'
                    : 'border-slate-300 text-slate-700 hover:bg-slate-100'
                }`}
              >
                <LogOut className="h-3.5 w-3.5" />
                <span className="hidden sm:inline">Sign out</span>
              </button>
            </div>
          </div>
        </div>
      </header>

      <main className="mx-auto max-w-6xl px-4 py-6">
        {view === 'home' && (
          <HomeDashboard
            summary={summary}
            searchQuery={searchQuery}
            setSearchQuery={setSearchQuery}
            onSearchSubmit={handleSearchSubmit}
            onNavigate={handleNavigate}
            dark={dark}
          />
        )}

        {view === 'mcq' && (
          <McqPractice
            apiBase={API_BASE}
            token={token}
            years={summary?.years || [2026, 2025, 2024, 2023, 2022]}
            lang={lang}
            dark={dark}
            onSummaryRefresh={fetchSummary}
          />
        )}

        {view === 'browse' && (
          <QuestionBankList
            apiBase={API_BASE}
            token={token}
            summary={summary}
            initialFilter={browseFilter}
            initialSearch={searchQuery}
            lang={lang}
            dark={dark}
            onSummaryRefresh={fetchSummary}
          />
        )}

        {view === 'repeated' && (
          <RepeatedView apiBase={API_BASE} lang={lang} dark={dark} />
        )}

        {view === 'mock' && (
          <MockTestView
            apiBase={API_BASE}
            years={summary?.years || [2026, 2025, 2024, 2023, 2022]}
            lang={lang}
            dark={dark}
          />
        )}
      </main>
    </div>
  )
}

export default App
