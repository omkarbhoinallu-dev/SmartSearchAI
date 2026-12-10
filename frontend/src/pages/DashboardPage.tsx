import { useEffect, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import {
  ArrowRight,
  Bookmark,
  Briefcase,
  Clock,
  Search,
  Sparkles,
  UserCheck,
} from 'lucide-react'
import { AppLayout } from '@/layouts/AppLayout'
import { useAuth } from '@/context/AuthContext'
import { analyticsApi, recommendationsApi, savedJobsApi } from '@/services/api'
import type { AnalyticsDashboard, Job, RankedJobResult, SavedJob } from '@/types'
import { Card } from '@/components/ui/Card'
import { Button } from '@/components/ui/Button'
import { Progress } from '@/components/ui/Progress'
import { Badge } from '@/components/ui/Badge'
import { Skeleton } from '@/components/ui/Skeleton'
import { JobCard } from '@/components/JobCard'
import { formatRelativeDate } from '@/lib/utils'

export function DashboardPage() {
  const { user } = useAuth()
  const navigate = useNavigate()
  const [analytics, setAnalytics] = useState<AnalyticsDashboard | null>(null)
  const [recommendations, setRecommendations] = useState<RankedJobResult[]>([])
  const [basedOn, setBasedOn] = useState<string[]>([])
  const [savedJobs, setSavedJobs] = useState<SavedJob[]>([])
  const [loading, setLoading] = useState(true)
  const [savingId, setSavingId] = useState<number | null>(null)
  const [quickQuery, setQuickQuery] = useState('')

  const loadDashboard = async () => {
    setLoading(true)
    try {
      const [anaData, recData, savedData] = await Promise.all([
        analyticsApi.dashboard(),
        recommendationsApi.list(4),
        savedJobsApi.list(),
      ])
      setAnalytics(anaData)
      setRecommendations(recData.recommendations)
      setBasedOn(recData.based_on)
      setSavedJobs(savedData)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadDashboard()
  }, [])

  const handleToggleSave = async (job: Job) => {
    setSavingId(job.id)
    try {
      if (job.is_saved) {
        await savedJobsApi.remove(job.id)
      } else {
        await savedJobsApi.save(job.id)
      }
      await loadDashboard()
    } finally {
      setSavingId(null)
    }
  }

  const handleQuickSearch = (e: React.FormEvent) => {
    e.preventDefault()
    if (!quickQuery.trim()) return
    navigate(`/search?q=${encodeURIComponent(quickQuery.trim())}`)
  }

  return (
    <AppLayout>
      <div className="space-y-8">
        {/* Welcome Banner */}
        <div className="flex flex-col justify-between gap-4 rounded-2xl border border-border bg-card p-6 shadow-subtle lg:flex-row lg:items-center">
          <div className="space-y-1.5">
            <Badge variant="default">
              <Sparkles className="h-3 w-3" /> Candidate Workspace
            </Badge>
            <h1 className="text-2xl font-bold tracking-tight sm:text-3xl">
              Welcome back, {user?.full_name}
            </h1>
            <p className="text-sm text-muted-foreground">
              Your AI career assistant has ranked top opportunities based on your skills and search activity.
            </p>
          </div>

          <form onSubmit={handleQuickSearch} className="flex w-full max-w-md gap-2">
            <input
              type="text"
              value={quickQuery}
              onChange={(e) => setQuickQuery(e.target.value)}
              placeholder="Search jobs in natural language..."
              className="h-10 flex-1 rounded-xl border border-input bg-background px-3.5 text-sm outline-none focus:ring-2 focus:ring-ring"
            />
            <Button type="submit">
              <Search className="h-4 w-4" /> Search
            </Button>
          </form>
        </div>

        {/* Stat Cards + Profile Completion */}
        {loading || !analytics ? (
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            {[1, 2, 3, 4].map((i) => (
              <Skeleton key={i} className="h-28 w-full" />
            ))}
          </div>
        ) : (
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            <Card className="p-5">
              <div className="flex items-center justify-between">
                <span className="text-xs font-medium text-muted-foreground">Profile Completion</span>
                <UserCheck className="h-4 w-4 text-primary" />
              </div>
              <p className="mt-2 text-2xl font-bold">{analytics.profile_completion}%</p>
              <Progress value={analytics.profile_completion} className="mt-2.5" />
              <Link
                to="/profile"
                className="mt-2 inline-flex items-center gap-1 text-xs font-medium text-primary hover:underline"
              >
                Update skills & preferences <ArrowRight className="h-3 w-3" />
              </Link>
            </Card>

            <Card className="p-5">
              <div className="flex items-center justify-between">
                <span className="text-xs font-medium text-muted-foreground">Semantic Searches</span>
                <Search className="h-4 w-4 text-indigo-500" />
              </div>
              <p className="mt-2 text-2xl font-bold">{analytics.total_searches}</p>
              <p className="mt-1 text-xs text-muted-foreground">
                Across {analytics.total_jobs} indexed demo roles
              </p>
            </Card>

            <Card className="p-5">
              <div className="flex items-center justify-between">
                <span className="text-xs font-medium text-muted-foreground">Saved Jobs</span>
                <Bookmark className="h-4 w-4 text-amber-500" />
              </div>
              <p className="mt-2 text-2xl font-bold">{analytics.saved_jobs_count}</p>
              <Link
                to="/saved"
                className="mt-1 inline-flex items-center gap-1 text-xs text-primary hover:underline"
              >
                Review bookmarks <ArrowRight className="h-3 w-3" />
              </Link>
            </Card>

            <Card className="p-5">
              <div className="flex items-center justify-between">
                <span className="text-xs font-medium text-muted-foreground">Applications</span>
                <Briefcase className="h-4 w-4 text-emerald-500" />
              </div>
              <p className="mt-2 text-2xl font-bold">{analytics.applications_count}</p>
              <Link
                to="/applications"
                className="mt-1 inline-flex items-center gap-1 text-xs text-primary hover:underline"
              >
                Track statuses <ArrowRight className="h-3 w-3" />
              </Link>
            </Card>
          </div>
        )}

        {/* Personalized Recommendations */}
        <section className="space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div>
              <h2 className="text-xl font-bold tracking-tight">Recommended for You</h2>
              <p className="text-xs text-muted-foreground">
                Personalized via{' '}
                {basedOn.length > 0 ? basedOn.join(', ') : 'semantic profile signals'}
              </p>
            </div>
            <Link to="/search">
              <Button variant="outline" size="sm">
                Explore All Roles <ArrowRight className="h-3.5 w-3.5" />
              </Button>
            </Link>
          </div>

          {loading ? (
            <div className="grid gap-4 md:grid-cols-2">
              {[1, 2, 3, 4].map((i) => (
                <Skeleton key={i} className="h-56 w-full" />
              ))}
            </div>
          ) : (
            <div className="grid gap-4 md:grid-cols-2">
              {recommendations.map((item) => (
                <JobCard
                  key={item.job.id}
                  job={item.job}
                  breakdown={item.match_breakdown}
                  onToggleSave={handleToggleSave}
                  savingId={savingId}
                />
              ))}
            </div>
          )}
        </section>

        {/* Bottom Grid: Recent Searches & Saved Jobs */}
        <div className="grid gap-6 lg:grid-cols-2">
          <Card className="p-5">
            <div className="mb-4 flex items-center justify-between">
              <h3 className="text-base font-semibold">Recent Searches</h3>
              <Link to="/analytics" className="text-xs text-primary hover:underline">
                View analytics
              </Link>
            </div>
            {analytics?.recent_searches?.length ? (
              <div className="space-y-2.5">
                {analytics.recent_searches.slice(0, 5).map((s) => (
                  <button
                    key={s.id}
                    type="button"
                    onClick={() => navigate(`/search?q=${encodeURIComponent(s.query)}`)}
                    className="flex w-full items-center justify-between rounded-lg border border-border/70 bg-secondary/30 px-3 py-2.5 text-left transition-colors hover:border-primary/40"
                  >
                    <div className="min-w-0 pr-3">
                      <p className="truncate text-sm font-medium">{s.query}</p>
                      <p className="text-xs text-muted-foreground">
                        {s.search_mode} · {s.results_count} results
                      </p>
                    </div>
                    <span className="inline-flex shrink-0 items-center gap-1 text-xs text-muted-foreground">
                      <Clock className="h-3 w-3" /> {formatRelativeDate(s.created_at)}
                    </span>
                  </button>
                ))}
              </div>
            ) : (
              <p className="text-sm text-muted-foreground">
                No searches recorded yet. Try Smart Search to see query history here.
              </p>
            )}
          </Card>

          <Card className="p-5">
            <div className="mb-4 flex items-center justify-between">
              <h3 className="text-base font-semibold">Saved Jobs</h3>
              <Link to="/saved" className="text-xs text-primary hover:underline">
                Manage saved ({savedJobs.length})
              </Link>
            </div>
            {savedJobs.length ? (
              <div className="space-y-2.5">
                {savedJobs.slice(0, 5).map((item) => (
                  <Link
                    key={item.id}
                    to={`/jobs/${item.job_id}`}
                    className="flex items-center justify-between rounded-lg border border-border/70 bg-secondary/30 px-3 py-2.5 transition-colors hover:border-primary/40"
                  >
                    <div className="min-w-0 pr-3">
                      <p className="truncate text-sm font-medium">{item.job.title}</p>
                      <p className="text-xs text-muted-foreground">
                        {item.job.company} · {item.job.location}
                      </p>
                    </div>
                    <Badge variant="secondary">{item.job.work_mode}</Badge>
                  </Link>
                ))}
              </div>
            ) : (
              <p className="text-sm text-muted-foreground">
                Bookmark promising roles to compare and revisit them quickly.
              </p>
            )}
          </Card>
        </div>
      </div>
    </AppLayout>
  )
}
