import { CheckCircle2, Sparkles, XCircle } from 'lucide-react'
import type { MatchBreakdown as MatchBreakdownType } from '@/types'
import { getScoreColorClasses } from '@/lib/utils'
import { Progress } from '@/components/ui/Progress'
import { Badge } from '@/components/ui/Badge'

export function MatchBreakdown({ breakdown }: { breakdown: MatchBreakdownType }) {
  const overallColors = getScoreColorClasses(breakdown.overall_score)

  const metrics = [
    {
      label: 'Semantic Similarity',
      score: breakdown.semantic_score,
      weight: Math.round((breakdown.weights_used?.semantic ?? 0.5) * 100),
    },
    {
      label: 'Technical Skill Match',
      score: breakdown.skill_score,
      weight: Math.round((breakdown.weights_used?.skill ?? 0.25) * 100),
    },
    {
      label: 'Experience Compatibility',
      score: breakdown.experience_score,
      weight: Math.round((breakdown.weights_used?.experience ?? 0.1) * 100),
    },
    {
      label: 'Location & Work Mode',
      score: breakdown.location_score,
      weight: Math.round((breakdown.weights_used?.location ?? 0.1) * 100),
    },
    {
      label: 'Employment Type',
      score: breakdown.employment_type_score,
      weight: Math.round((breakdown.weights_used?.employment_type ?? 0.05) * 100),
    },
  ]

  return (
    <div className="space-y-5">
      <div className="flex items-center justify-between rounded-xl border border-border bg-secondary/40 p-4">
        <div className="flex items-center gap-2.5">
          <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-primary/10 text-primary">
            <Sparkles className="h-5 w-5" />
          </div>
          <div>
            <p className="text-xs font-medium uppercase tracking-wider text-muted-foreground">
              Hybrid Match Score
            </p>
            <p className="text-sm text-muted-foreground">Weighted multi-signal ranking (0–100)</p>
          </div>
        </div>
        <div className={`rounded-xl border px-4 py-1.5 text-2xl font-bold ${overallColors.badge}`}>
          {Math.round(breakdown.overall_score)}%
        </div>
      </div>

      <div className="space-y-3">
        {metrics.map((m) => {
          const colors = getScoreColorClasses(m.score)
          return (
            <div key={m.label} className="space-y-1.5">
              <div className="flex items-center justify-between text-xs">
                <span className="font-medium text-foreground">
                  {m.label}{' '}
                  <span className="text-muted-foreground">({m.weight}% weight)</span>
                </span>
                <span className={`font-semibold ${colors.text}`}>{Math.round(m.score)}%</span>
              </div>
              <Progress value={m.score} barClassName={colors.bar} />
            </div>
          )
        })}
      </div>

      {breakdown.reasons.length > 0 && (
        <div className="space-y-2 rounded-xl border border-border bg-secondary/30 p-4">
          <p className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">
            Why this job matches you
          </p>
          <ul className="space-y-1.5">
            {breakdown.reasons.map((reason, idx) => (
              <li key={idx} className="flex items-start gap-2 text-sm text-foreground">
                <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-emerald-500" />
                <span>{reason}</span>
              </li>
            ))}
          </ul>
        </div>
      )}

      {(breakdown.matched_skills.length > 0 || breakdown.missing_skills.length > 0) && (
        <div className="grid gap-3 sm:grid-cols-2">
          <div className="space-y-2">
            <p className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">
              Matched Skills
            </p>
            <div className="flex flex-wrap gap-1.5">
              {breakdown.matched_skills.length > 0 ? (
                breakdown.matched_skills.map((s) => (
                  <Badge key={s} variant="success">
                    <CheckCircle2 className="h-3 w-3" /> {s}
                  </Badge>
                ))
              ) : (
                <span className="text-xs text-muted-foreground">No direct skill overlap</span>
              )}
            </div>
          </div>
          <div className="space-y-2">
            <p className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">
              Skills to Grow
            </p>
            <div className="flex flex-wrap gap-1.5">
              {breakdown.missing_skills.length > 0 ? (
                breakdown.missing_skills.map((s) => (
                  <Badge key={s} variant="outline">
                    <XCircle className="h-3 w-3 text-muted-foreground" /> {s}
                  </Badge>
                ))
              ) : (
                <span className="text-xs text-emerald-600 dark:text-emerald-400">
                  All listed skills covered!
                </span>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
