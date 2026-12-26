import {
  Award,
  Bookmark,
  BookOpen,
  CheckCircle2,
  ClipboardCheck,
  FileText,
  Flame,
  Layers,
  ListChecks,
  Search,
} from 'lucide-react'

export default function HomeDashboard({
  summary,
  searchQuery,
  setSearchQuery,
  onSearchSubmit,
  onNavigate,
  dark,
}) {
  const cardBg = dark
    ? 'bg-slate-900 border-slate-800 hover:border-blue-500/60'
    : 'bg-white border-slate-200 hover:border-blue-400'
  const textMain = dark ? 'text-slate-100' : 'text-slate-900'
  const textSub = dark ? 'text-slate-400' : 'text-slate-500'

  const cards = [
    {
      id: 'mcq',
      title: '1 Mark – MCQ Practice',
      count: summary?.marks_1 ?? 100,
      unit: 'MCQs',
      desc: 'Practice multiple choice questions with instant answers & explanations.',
      icon: ListChecks,
      color: 'bg-blue-50 text-blue-600 dark:bg-blue-950/60 dark:text-blue-400',
      action: () => onNavigate('mcq'),
    },
    {
      id: 'm2',
      title: '2 Mark – Short Answers',
      count: summary?.marks_2 ?? 8,
      unit: 'Questions',
      desc: 'Short definitions, ratios & quick sums from public exams.',
      icon: FileText,
      color: 'bg-emerald-50 text-emerald-600 dark:bg-emerald-950/60 dark:text-emerald-400',
      action: () => onNavigate('browse', { marks: 2 }),
    },
    {
      id: 'm3',
      title: '3 Mark – Short Answers',
      count: summary?.marks_3 ?? 8,
      unit: 'Questions',
      desc: 'Step-by-step calculations, journal entries & short sums.',
      icon: BookOpen,
      color: 'bg-amber-50 text-amber-600 dark:bg-amber-950/60 dark:text-amber-400',
      action: () => onNavigate('browse', { marks: 3 }),
    },
    {
      id: 'm5',
      title: '5 Mark – Long Answers',
      count: summary?.marks_5 ?? 4,
      unit: 'Questions',
      desc: 'Full accounting tables, Statements of Affairs & Final Accounts.',
      icon: Layers,
      color: 'bg-purple-50 text-purple-600 dark:bg-purple-950/60 dark:text-purple-400',
      action: () => onNavigate('browse', { marks: 5 }),
    },
    {
      id: 'all',
      title: 'All Questions',
      count: summary?.total ?? 120,
      unit: 'Questions',
      desc: 'Filter by year (2022–2026), marks, chapter, or search.',
      icon: Award,
      color: 'bg-cyan-50 text-cyan-600 dark:bg-cyan-950/60 dark:text-cyan-400',
      action: () => onNavigate('browse', { marks: null }),
    },
    {
      id: 'repeated',
      title: 'Important Questions',
      count: summary?.repeated_groups ?? 17,
      unit: 'Often Repeated',
      desc: 'Questions repeated across multiple public exam years.',
      icon: Flame,
      color: 'bg-rose-50 text-rose-600 dark:bg-rose-950/60 dark:text-rose-400',
      action: () => onNavigate('repeated'),
    },
    {
      id: 'mock',
      title: 'Mock Test',
      count: 'Timed',
      unit: 'Quiz',
      desc: 'Test yourself by year & marks with timer, score & review.',
      icon: ClipboardCheck,
      color: 'bg-indigo-50 text-indigo-600 dark:bg-indigo-950/60 dark:text-indigo-400',
      action: () => onNavigate('mock'),
    },
  ]

  return (
    <div className="space-y-6">
      <div
        className={`rounded-2xl border p-5 sm:p-6 ${
          dark ? 'bg-slate-900 border-slate-800' : 'bg-white border-slate-200'
        } shadow-xs`}
      >
        <h2 className={`text-xl font-bold sm:text-2xl ${textMain}`}>
          12th Accountancy Previous Year Question Bank
        </h2>
        <p className={`mt-1 text-sm ${textSub}`}>
          Official Public Exam Papers &amp; Answer Keys (2022 – 2026) · Choose a section to start practicing.
        </p>

        <form
          onSubmit={(e) => {
            e.preventDefault()
            onSearchSubmit()
          }}
          className="mt-4 flex flex-wrap gap-2"
        >
          <div className="relative flex-1 min-w-[220px]">
            <Search className="pointer-events-none absolute left-3.5 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400" />
            <input
              type="text"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              placeholder="Search by keyword, chapter, or year (e.g., Goodwill, 2025, Ratio)..."
              className={`w-full rounded-xl border py-2.5 pl-10 pr-4 text-sm focus:border-blue-500 focus:outline-none ${
                dark
                  ? 'border-slate-700 bg-slate-800 text-slate-100 placeholder:text-slate-500'
                  : 'border-slate-300 bg-slate-50 text-slate-900 placeholder:text-slate-400'
              }`}
            />
          </div>
          <button
            type="submit"
            className="rounded-xl bg-blue-600 px-5 py-2.5 text-sm font-semibold text-white hover:bg-blue-700 cursor-pointer"
          >
            Search
          </button>
        </form>

        <div className="mt-4 flex flex-wrap gap-3 text-xs font-semibold">
          <span className="inline-flex items-center gap-1.5 rounded-full bg-emerald-500/10 px-3 py-1.5 text-emerald-600 dark:text-emerald-400">
            <CheckCircle2 className="h-4 w-4" />
            My Progress: {summary?.correct_count ?? 0} / {summary?.attempted_count ?? 0} Correct
          </span>
          <button
            type="button"
            onClick={() => onNavigate('browse', { bookmarked_only: true })}
            className="inline-flex items-center gap-1.5 rounded-full bg-amber-500/10 px-3 py-1.5 text-amber-600 hover:bg-amber-500/20 dark:text-amber-400 cursor-pointer"
          >
            <Bookmark className="h-4 w-4" />
            My Bookmarks ({summary?.bookmarked_count ?? 0})
          </button>
        </div>
      </div>

      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {cards.map((c) => {
          const Icon = c.icon
          return (
            <button
              key={c.id}
              type="button"
              onClick={c.action}
              className={`group flex flex-col justify-between rounded-2xl border p-5 text-left shadow-xs transition hover:shadow-md cursor-pointer ${cardBg}`}
            >
              <div>
                <div className="flex items-center justify-between">
                  <div className={`flex h-11 w-11 items-center justify-center rounded-xl ${c.color}`}>
                    <Icon className="h-5 w-5" />
                  </div>
                  <span
                    className={`rounded-full px-2.5 py-1 text-xs font-bold ${
                      dark ? 'bg-slate-800 text-slate-300' : 'bg-slate-100 text-slate-700'
                    }`}
                  >
                    {c.count} {c.unit}
                  </span>
                </div>
                <h3 className={`mt-4 text-base font-bold ${textMain}`}>{c.title}</h3>
                <p className={`mt-1 text-xs leading-relaxed ${textSub}`}>{c.desc}</p>
              </div>
              <div className="mt-4 text-xs font-bold text-blue-600 group-hover:underline dark:text-blue-400">
                Start Practice →
              </div>
            </button>
          )
        })}
      </div>
    </div>
  )
}
