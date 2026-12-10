import { useEffect, useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'
import {
  ArrowLeft,
  Bookmark,
  BookmarkCheck,
  Briefcase,
  Building2,
  CheckCircle2,
  Clock,
  DollarSign,
  ExternalLink,
  MapPin,
  Send,
} from 'lucide-react'
import { AppLayout } from '@/layouts/AppLayout'
import { applicationsApi, jobsApi, savedJobsApi } from '@/services/api'
import type { Job } from '@/types'
import { useAuth } from '@/context/AuthContext'
import { formatRelativeDate, formatSalary } from '@/lib/utils'
import { Badge } from '@/components/ui/Badge'
import { Button } from '@/components/ui/Button'
import { Card } from '@/components/ui/Card'
import { Textarea } from '@/components/ui/Input'
import { Skeleton } from '@/components/ui/Skeleton'
import { MatchBreakdown } from '@/components/MatchBreakdown'

export function JobDetailsPage() {
  const { jobId } = useParams<{ jobId: string }>()
  const navigate = useNavigate()
  const { isAuthenticated } = useAuth()

  const [job, setJob] = useState<Job | null>(null)
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)
  const [applying, setApplying] = useState(false)
  const [showApplyForm, setShowApplyForm] = useState(false)
  const [coverNote, setCoverNote] = useState('')
  const [feedback, setFeedback] = useState<string | null>(null)

  useEffect(() => {
    const load = async () => {
      if (!jobId) return
      setLoading(true)
      try {
        const data = await jobsApi.getById(Number(jobId))
        setJob(data)
      } catch {
        setJob(null)
      } finally {
        setLoading(false)
      }
    }
    load()
  }, [jobId])

  const handleToggleSave = async () => {
    if (!job) return
    if (!isAuthenticated) {
      navigate('/login')
      return
    }
    setSaving(true)
    try {
      if (job.is_saved) {
        await savedJobsApi.remove(job.id)
        setJob({ ...job, is_saved: false })
      } else {
        await savedJobsApi.save(job.id)
        setJob({ ...job, is_saved: true })
      }
    } finally {
      setSaving(false)
    }
  }

  const handleApply = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!job) return
    if (!isAuthenticated) {
      navigate('/login')
      return
    }
    setApplying(true)
    try {
      await applicationsApi.apply(job.id, coverNote || undefined)
      setJob({ ...job, application_status: 'applied' })
      setShowApplyForm(false)
      setFeedback('Application recorded in your Application Tracker!')
    } catch (err: any) {
      setFeedback(err?.response?.data?.detail || 'Could not submit application.')
    } finally {
      setApplying(false)
    }
  }

  if (loading) {
    return (
      <AppLayout>
        <div className="space-y-4">
          <Skeleton className="h-10 w-40" />
          <Skeleton className="h-64 w-full" />
        </div>
      </AppLayout>
    )
  }

  if (!job) {
    return (
      <AppLayout>
        <Card className="p-10 text-center">
          <p className="text-lg font-semibold">Job not found</p>
          <Link to="/search" className="mt-4 inline-block">
            <Button variant="outline">Back to Smart Search</Button>
          </Link>
        </Card>
      </AppLayout>
    )
  }

  return (
    <AppLayout>
      <div className="space-y-6">
        <Link
          to="/search"
          className="inline-flex items-center gap-1.5 text-sm text-muted-foreground hover:text-foreground"
        >
          <ArrowLeft className="h-4 w-4" /> Back to Search
        </Link>

        {feedback && (
          <div className="flex items-center gap-2 rounded-xl border border-emerald-500/30 bg-emerald-500/10 px-4 py-3 text-sm text-emerald-600 dark:text-emerald-400">
            <CheckCircle2 className="h-4 w-4" /> {feedback}
          </div>
        )}

        <div className="grid gap-6 lg:grid-cols-3">
          {/* Main Column */}
          <div className="space-y-6 lg:col-span-2">
            <Card className="p-6">
              <div className="flex flex-wrap items-start justify-between gap-4">
                <div className="space-y-2">
                  <div className="flex flex-wrap items-center gap-2">
                    <h1 className="text-2xl font-bold tracking-tight">{job.title}</h1>
                    {job.is_demo && (
                      <Badge variant="outline" className="text-xs uppercase">
                        Demo Listing
                      </Badge>
                    )}
                  </div>
                  <div className="flex flex-wrap items-center gap-x-4 gap-y-1 text-sm text-muted-foreground">
                    <span className="inline-flex items-center gap-1.5 font-medium text-foreground">
                      <Building2 className="h-4 w-4" /> {job.company}
                    </span>
                    <span className="inline-flex items-center gap-1.5">
                      <MapPin className="h-4 w-4" /> {job.location}
                    </span>
                    <span className="inline-flex items-center gap-1.5">
                      <Clock className="h-4 w-4" /> Posted {formatRelativeDate(job.posted_date)}
                    </span>
                  </div>
                </div>

                <div className="flex flex-wrap gap-2">
                  <Button variant="outline" onClick={handleToggleSave} disabled={saving}>
                    {job.is_saved ? (
                      <>
                        <BookmarkCheck className="h-4 w-4 text-primary" /> Saved
                      </>
                    ) : (
                      <>
                        <Bookmark className="h-4 w-4" /> Save Job
                      </>
                    )}
                  </Button>
                  {job.application_status ? (
                    <Link to="/applications">
                      <Button variant="secondary" className="capitalize">
                        Status: {job.application_status}
                      </Button>
                    </Link>
                  ) : (
                    <Button onClick={() => setShowApplyForm((prev) => !prev)}>
                      <Send className="h-4 w-4" /> Track Application
                    </Button>
                  )}
                </div>
              </div>

              <div className="mt-5 flex flex-wrap gap-2">
                <Badge variant="secondary">
                  <Briefcase className="h-3.5 w-3.5" /> {job.employment_type}
                </Badge>
                <Badge variant="secondary">{job.work_mode}</Badge>
                <Badge variant="secondary">
                  {job.experience_level} ({job.min_years_experience}
                  {job.max_years_experience ? `–${job.max_years_experience}` : '+'} yrs)
                </Badge>
                <Badge variant="outline">
                  <DollarSign className="h-3.5 w-3.5" />
                  {formatSalary(job.salary_min, job.salary_max, job.salary_currency)}
                </Badge>
              </div>

              {showApplyForm && (
                <form
                  onSubmit={handleApply}
                  className="mt-6 space-y-3 rounded-xl border border-border bg-secondary/40 p-4"
                >
                  <p className="text-sm font-semibold">Submit & Track Demo Application</p>
                  <Textarea
                    value={coverNote}
                    onChange={(e) => setCoverNote(e.target.value)}
                    placeholder="Optional cover note highlighting relevant skills or projects..."
                  />
                  <div className="flex justify-end gap-2">
                    <Button
                      type="button"
                      variant="ghost"
                      size="sm"
                      onClick={() => setShowApplyForm(false)}
                    >
                      Cancel
                    </Button>
                    <Button type="submit" size="sm" disabled={applying}>
                      {applying ? 'Submitting...' : 'Confirm Application'}
                    </Button>
                  </div>
                </form>
              )}

              <div className="mt-6 space-y-4 border-t border-border pt-6">
                <h2 className="text-lg font-semibold">Role Overview</h2>
                <p className="whitespace-pre-line text-sm leading-relaxed text-muted-foreground">
                  {job.description}
                </p>

                <div className="pt-2">
                  <h3 className="mb-2.5 text-sm font-semibold">Required Technical Skills</h3>
                  <div className="flex flex-wrap gap-2">
                    {job.required_skills.map((skill) => (
                      <Badge key={skill} variant="default">
                        {skill}
                      </Badge>
                    ))}
                  </div>
                </div>

                <div className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-border bg-secondary/30 p-4 text-xs text-muted-foreground">
                  <span>
                    Source: <strong className="text-foreground">{job.source}</strong> —{' '}
                    {job.is_demo
                      ? 'Seeded demo opportunity for portfolio & semantic search testing.'
                      : 'Custom listing.'}
                  </span>
                  <a
                    href={job.application_url}
                    target="_blank"
                    rel="noreferrer"
                    className="inline-flex items-center gap-1 font-medium text-primary hover:underline"
                  >
                    Demo External URL <ExternalLink className="h-3.5 w-3.5" />
                  </a>
                </div>
              </div>
            </Card>
          </div>

          {/* Match Breakdown Sidebar */}
          <div className="space-y-6">
            <Card className="p-6">
              <h2 className="mb-4 text-lg font-semibold">AI Match Analysis</h2>
              {job.match_breakdown ? (
                <MatchBreakdown breakdown={job.match_breakdown} />
              ) : (
                <div className="space-y-3 text-sm text-muted-foreground">
                  <p>
                    Sign in and complete your candidate profile to unlock personalized semantic,
                    skill, experience, and location compatibility scores for this job.
                  </p>
                  <Link to="/login">
                    <Button size="sm" className="w-full">
                      Sign In for Match Breakdown
                    </Button>
                  </Link>
                </div>
              )}
            </Card>
          </div>
        </div>
      </div>
    </AppLayout>
  )
}
