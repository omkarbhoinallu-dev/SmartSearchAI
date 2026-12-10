import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { Bookmark, Trash2 } from 'lucide-react'
import { AppLayout } from '@/layouts/AppLayout'
import { savedJobsApi } from '@/services/api'
import type { SavedJob } from '@/types'
import { Card } from '@/components/ui/Card'
import { Button } from '@/components/ui/Button'
import { Badge } from '@/components/ui/Badge'
import { Skeleton } from '@/components/ui/Skeleton'
import { formatRelativeDate, formatSalary } from '@/lib/utils'

export function SavedJobsPage() {
  const [items, setItems] = useState<SavedJob[]>([])
  const [loading, setLoading] = useState(true)

  const load = async () => {
    setLoading(true)
    try {
      const data = await savedJobsApi.list()
      setItems(data)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    load()
  }, [])

  const handleRemove = async (jobId: number) => {
    await savedJobsApi.remove(jobId)
    setItems((prev) => prev.filter((item) => item.job_id !== jobId))
  }

  return (
    <AppLayout>
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold tracking-tight">Saved Jobs</h1>
            <p className="text-sm text-muted-foreground">
              Bookmarked roles are also factored into your personalized recommendations.
            </p>
          </div>
          <Link to="/search">
            <Button variant="outline" size="sm">
              Discover More Jobs
            </Button>
          </Link>
        </div>

        {loading ? (
          <div className="grid gap-4 md:grid-cols-2">
            {[1, 2].map((i) => (
              <Skeleton key={i} className="h-44 w-full" />
            ))}
          </div>
        ) : items.length === 0 ? (
          <Card className="p-10 text-center">
            <Bookmark className="mx-auto h-8 w-8 text-muted-foreground" />
            <p className="mt-3 font-semibold">No saved jobs yet</p>
            <p className="mt-1 text-sm text-muted-foreground">
              Bookmark interesting opportunities from Smart Search to review them here.
            </p>
            <Link to="/search" className="mt-4 inline-block">
              <Button>Go to Smart Search</Button>
            </Link>
          </Card>
        ) : (
          <div className="grid gap-4 md:grid-cols-2">
            {items.map((saved) => (
              <Card key={saved.id} className="flex flex-col justify-between p-5">
                <div className="space-y-3">
                  <div className="flex items-start justify-between gap-2">
                    <div>
                      <Link
                        to={`/jobs/${saved.job_id}`}
                        className="text-base font-semibold hover:text-primary"
                      >
                        {saved.job.title}
                      </Link>
                      <p className="text-xs text-muted-foreground">
                        {saved.job.company} · {saved.job.location}
                      </p>
                    </div>
                    <Button
                      variant="ghost"
                      size="icon"
                      onClick={() => handleRemove(saved.job_id)}
                      title="Remove bookmark"
                    >
                      <Trash2 className="h-4 w-4 text-muted-foreground hover:text-destructive" />
                    </Button>
                  </div>

                  <div className="flex flex-wrap gap-1.5">
                    <Badge variant="secondary">{saved.job.work_mode}</Badge>
                    <Badge variant="secondary">{saved.job.employment_type}</Badge>
                    <Badge variant="outline">
                      {formatSalary(
                        saved.job.salary_min,
                        saved.job.salary_max,
                        saved.job.salary_currency
                      )}
                    </Badge>
                  </div>

                  {saved.notes && (
                    <p className="rounded-lg bg-secondary/50 px-3 py-2 text-xs text-muted-foreground">
                      Note: {saved.notes}
                    </p>
                  )}
                </div>

                <div className="mt-4 flex items-center justify-between border-t border-border/60 pt-3 text-xs text-muted-foreground">
                  <span>Saved {formatRelativeDate(saved.created_at)}</span>
                  <Link to={`/jobs/${saved.job_id}`}>
                    <Button size="sm" variant="outline">
                      View Details
                    </Button>
                  </Link>
                </div>
              </Card>
            ))}
          </div>
        )}
      </div>
    </AppLayout>
  )
}
