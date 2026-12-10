import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { Briefcase } from 'lucide-react'
import { AppLayout } from '@/layouts/AppLayout'
import { applicationsApi } from '@/services/api'
import type { ApplicationStatus, JobApplication } from '@/types'
import { Card } from '@/components/ui/Card'
import { Button } from '@/components/ui/Button'
import { Badge } from '@/components/ui/Badge'
import { Select } from '@/components/ui/Input'
import { Skeleton } from '@/components/ui/Skeleton'
import { formatRelativeDate } from '@/lib/utils'

const STATUS_BADGE: Record<ApplicationStatus, 'default' | 'warning' | 'success' | 'danger' | 'outline'> = {
  applied: 'default',
  interviewing: 'warning',
  offer: 'success',
  rejected: 'danger',
  withdrawn: 'outline',
}

export function ApplicationsPage() {
  const [applications, setApplications] = useState<JobApplication[]>([])
  const [loading, setLoading] = useState(true)
  const [filterStatus, setFilterStatus] = useState<'all' | ApplicationStatus>('all')

  useEffect(() => {
    const load = async () => {
      setLoading(true)
      try {
        const data = await applicationsApi.list()
        setApplications(data)
      } finally {
        setLoading(false)
      }
    }
    load()
  }, [])

  const handleStatusChange = async (appId: number, status: ApplicationStatus) => {
    const updated = await applicationsApi.updateStatus(appId, status)
    setApplications((prev) => prev.map((a) => (a.id === appId ? updated : a)))
  }

  const visible =
    filterStatus === 'all'
      ? applications
      : applications.filter((a) => a.status === filterStatus)

  return (
    <AppLayout>
      <div className="space-y-6">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h1 className="text-2xl font-bold tracking-tight">Application Tracker</h1>
            <p className="text-sm text-muted-foreground">
              Manage your active job applications and update interview stages.
            </p>
          </div>
          <div className="flex flex-wrap gap-1.5">
            {(['all', 'applied', 'interviewing', 'offer', 'rejected', 'withdrawn'] as const).map(
              (st) => (
                <button
                  key={st}
                  type="button"
                  onClick={() => setFilterStatus(st)}
                  className={`rounded-lg px-3 py-1.5 text-xs font-medium capitalize transition-colors ${
                    filterStatus === st
                      ? 'bg-primary text-primary-foreground'
                      : 'bg-secondary text-muted-foreground hover:text-foreground'
                  }`}
                >
                  {st}
                </button>
              )
            )}
          </div>
        </div>

        {loading ? (
          <Skeleton className="h-64 w-full" />
        ) : visible.length === 0 ? (
          <Card className="p-10 text-center">
            <Briefcase className="mx-auto h-8 w-8 text-muted-foreground" />
            <p className="mt-3 font-semibold">No applications in this view</p>
            <p className="mt-1 text-sm text-muted-foreground">
              Explore open roles and click “Track Application” on any job details page.
            </p>
            <Link to="/search" className="mt-4 inline-block">
              <Button>Find Roles</Button>
            </Link>
          </Card>
        ) : (
          <div className="space-y-3">
            {visible.map((app) => (
              <Card
                key={app.id}
                className="flex flex-col justify-between gap-4 p-5 sm:flex-row sm:items-center"
              >
                <div className="space-y-1.5">
                  <div className="flex flex-wrap items-center gap-2">
                    <Link
                      to={`/jobs/${app.job_id}`}
                      className="text-base font-semibold hover:text-primary"
                    >
                      {app.job.title}
                    </Link>
                    <Badge variant={STATUS_BADGE[app.status]} className="capitalize">
                      {app.status}
                    </Badge>
                  </div>
                  <p className="text-xs text-muted-foreground">
                    {app.job.company} · {app.job.location} · Applied{' '}
                    {formatRelativeDate(app.applied_at)}
                  </p>
                  {app.cover_note && (
                    <p className="text-xs text-muted-foreground">Note: {app.cover_note}</p>
                  )}
                </div>

                <div className="flex items-center gap-2 sm:w-52">
                  <Select
                    value={app.status}
                    onChange={(e) =>
                      handleStatusChange(app.id, e.target.value as ApplicationStatus)
                    }
                  >
                    <option value="applied">Applied</option>
                    <option value="interviewing">Interviewing</option>
                    <option value="offer">Offer</option>
                    <option value="rejected">Rejected</option>
                    <option value="withdrawn">Withdrawn</option>
                  </Select>
                </div>
              </Card>
            ))}
          </div>
        )}
      </div>
    </AppLayout>
  )
}
