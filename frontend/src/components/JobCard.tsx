import {
  ArrowUpRight,
  Bookmark,
  BookmarkCheck,
  Briefcase,
  Building2,
  Clock,
  DollarSign,
  MapPin,
  Sparkles,
} from 'lucide-react'
import { Link } from 'react-router-dom'
import type { Job, MatchBreakdown } from '@/types'
import { formatRelativeDate, formatSalary, getScoreColorClasses } from '@/lib/utils'
import { Badge } from '@/components/ui/Badge'
import { Button } from '@/components/ui/Button'
import { Card } from '@/components/ui/Card'

interface JobCardProps {
  job: Job
  breakdown?: MatchBreakdown | null
  onToggleSave?: (job: Job) => void
  savingId?: number | null
}

export function JobCard({ job, breakdown, onToggleSave, savingId }: JobCardProps) {
  const effectiveBreakdown = breakdown ?? job.match_breakdown
  const matchedSet = new Set((effectiveBreakdown?.matched_skills || []).map((s) => s.toLowerCase()))
  const scoreStyle = effectiveBreakdown
    ? getScoreColorClasses(effectiveBreakdown.overall_score)
    : null

  return (
    <Card className="group flex flex-col justify-between p-5 transition-all duration-200 hover:border-primary/40 hover:shadow-glow">
      <div className="space-y-3.5">
        {/* Top Row: Title, Company & Match Score */}
        <div className="flex items-start justify-between gap-3">
          <div className="space-y-1">
            <div className="flex flex-wrap items-center gap-2">
              <Link
                to={`/jobs/${job.id}`}
                className="text-base font-semibold text-foreground transition-colors group-hover:text-primary"
              >
                {job.title}
              </Link>
              {job.is_demo && (
                <Badge variant="outline" className="text-[10px] uppercase tracking-wider">
                  Demo Data
                </Badge>
              )}
              {job.application_status && (
                <Badge variant="default" className="capitalize">
                  {job.application_status}
                </Badge>
              )}
            </div>
            <div className="flex flex-wrap items-center gap-x-3 gap-y-1 text-xs text-muted-foreground">
              <span className="inline-flex items-center gap-1 font-medium text-foreground/80">
                <Building2 className="h-3.5 w-3.5" /> {job.company}
              </span>
              <span className="inline-flex items-center gap-1">
                <MapPin className="h-3.5 w-3.5" /> {job.location}
              </span>
              <span className="inline-flex items-center gap-1">
                <Clock className="h-3.5 w-3.5" /> {formatRelativeDate(job.posted_date)}
              </span>
            </div>
          </div>

          {effectiveBreakdown && scoreStyle && (
            <div
              className={`flex shrink-0 flex-col items-end rounded-xl border px-3 py-1.5 ${scoreStyle.badge}`}
            >
              <span className="flex items-center gap-1 text-sm font-bold">
                <Sparkles className="h-3.5 w-3.5" />
                {Math.round(effectiveBreakdown.overall_score)}%
              </span>
              <span className="text-[10px] opacity-80">Match</span>
            </div>
          )}
        </div>

        {/* Metadata Pills */}
        <div className="flex flex-wrap items-center gap-2 text-xs">
          <Badge variant="secondary">
            <Briefcase className="h-3 w-3" /> {job.employment_type}
          </Badge>
          <Badge variant="secondary">{job.work_mode}</Badge>
          <Badge variant="secondary">{job.experience_level}</Badge>
          <Badge variant="outline">
            <DollarSign className="h-3 w-3" />
            {formatSalary(job.salary_min, job.salary_max, job.salary_currency)}
          </Badge>
        </div>

        {/* Description Snippet */}
        <p className="line-clamp-2 text-sm leading-relaxed text-muted-foreground">
          {job.description}
        </p>

        {/* Skills */}
        <div className="flex flex-wrap gap-1.5">
          {job.required_skills.slice(0, 6).map((skill) => {
            const isMatched = matchedSet.has(skill.toLowerCase())
            return (
              <Badge key={skill} variant={isMatched ? 'success' : 'outline'}>
                {skill}
              </Badge>
            )
          })}
          {job.required_skills.length > 6 && (
            <Badge variant="outline">+{job.required_skills.length - 6}</Badge>
          )}
        </div>

        {/* Why recommended */}
        {effectiveBreakdown && effectiveBreakdown.reasons.length > 0 && (
          <div className="rounded-lg bg-secondary/50 px-3 py-2 text-xs text-muted-foreground">
            <span className="font-medium text-foreground">AI Insight: </span>
            {effectiveBreakdown.reasons[0]}
          </div>
        )}
      </div>

      {/* Footer */}
      <div className="mt-4 flex items-center justify-between border-t border-border/60 pt-3.5">
        <div className="flex items-center gap-2 text-xs text-muted-foreground">
          {effectiveBreakdown && (
            <span>
              Semantic {Math.round(effectiveBreakdown.semantic_score)}% · Skills{' '}
              {Math.round(effectiveBreakdown.skill_score)}%
            </span>
          )}
        </div>
        <div className="flex items-center gap-2">
          {onToggleSave && (
            <Button
              variant="ghost"
              size="sm"
              disabled={savingId === job.id}
              onClick={() => onToggleSave(job)}
              aria-label={job.is_saved ? 'Remove from saved jobs' : 'Save job'}
            >
              {job.is_saved ? (
                <>
                  <BookmarkCheck className="h-4 w-4 text-primary" /> Saved
                </>
              ) : (
                <>
                  <Bookmark className="h-4 w-4" /> Save
                </>
              )}
            </Button>
          )}
          <Link to={`/jobs/${job.id}`}>
            <Button variant="outline" size="sm">
              View Details <ArrowUpRight className="h-3.5 w-3.5" />
            </Button>
          </Link>
        </div>
      </div>
    </Card>
  )
}
