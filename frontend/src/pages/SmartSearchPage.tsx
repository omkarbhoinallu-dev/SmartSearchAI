import React, { useCallback, useEffect, useMemo, useState } from 'react'
import { useSearchParams } from 'react-router-dom'
import {
  Filter,
  RotateCcw,
  Search,
  SlidersHorizontal,
  Sparkles,
} from 'lucide-react'
import { AppLayout } from '@/layouts/AppLayout'
import { jobsApi, savedJobsApi, searchApi } from '@/services/api'
import type {
  Job,
  QueryIntentSummary,
  RankedJobResult,
  RankingWeightsInput,
} from '@/types'
import { useAuth } from '@/context/AuthContext'
import { Button } from '@/components/ui/Button'
import { Card } from '@/components/ui/Card'
import { Badge } from '@/components/ui/Badge'
import { Input, Select } from '@/components/ui/Input'
import { Skeleton } from '@/components/ui/Skeleton'
import { JobCard } from '@/components/JobCard'

const DEFAULT_WEIGHTS: RankingWeightsInput = {
  semantic: 0.5,
  skill: 0.25,
  experience: 0.1,
  location: 0.1,
  employment_type: 0.05,
}

const SAMPLE_PROMPTS = [
  'I want a Python developer job with machine learning skills.',
  'Find entry-level software engineering internships in Pune.',
  'Remote jobs requiring React, FastAPI and PostgreSQL.',
  'AI engineer roles suitable for fresh graduates.',
]

export function SmartSearchPage() {
  const [searchParams, setSearchParams] = useSearchParams()
  const { isAuthenticated } = useAuth()

  const initialQ = searchParams.get('q') || ''
  const [query, setQuery] = useState(initialQ)
  const [searchMode, setSearchMode] = useState<'hybrid' | 'semantic'>('hybrid')
  const [locationFilter, setLocationFilter] = useState('')
  const [workMode, setWorkMode] = useState('All')
  const [employmentType, setEmploymentType] = useState('All')
  const [experienceLevel, setExperienceLevel] = useState('All')
  const [sortBy, setSortBy] = useState<'match' | 'date' | 'salary'>('match')

  const [showWeights, setShowWeights] = useState(false)
  const [weights, setWeights] = useState<RankingWeightsInput>(DEFAULT_WEIGHTS)

  const [results, setResults] = useState<RankedJobResult[]>([])
  const [browseJobs, setBrowseJobs] = useState<Job[]>([])
  const [intent, setIntent] = useState<QueryIntentSummary | null>(null)
  const [activeQuery, setActiveQuery] = useState(initialQ)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [savingId, setSavingId] = useState<number | null>(null)

  const [page, setPage] = useState(1)
  const [totalPages, setTotalPages] = useState(1)
  const [totalJobs, setTotalJobs] = useState(0)

  const runSearch = useCallback(
    async (qText: string) => {
      const cleaned = qText.trim()
      if (!cleaned) {
        setLoading(true)
        setError(null)
        try {
          const data = await jobsApi.list({
            location: locationFilter || undefined,
            work_mode: workMode !== 'All' ? workMode : undefined,
            employment_type: employmentType !== 'All' ? employmentType : undefined,
            experience_level: experienceLevel !== 'All' ? experienceLevel : undefined,
            sort_by: sortBy === 'salary' ? 'salary_max' : 'posted_date',
            page,
            page_size: 10,
          })
          setBrowseJobs(data.items)
          setTotalPages(data.total_pages)
          setTotalJobs(data.total)
          setResults([])
          setIntent(null)
        } catch {
          setError('Failed to fetch jobs.')
        } finally {
          setLoading(false)
        }
        return
      }

      setLoading(true)
      setError(null)
      try {
        const payload = {
          query: cleaned,
          location: locationFilter || undefined,
          work_mode: workMode !== 'All' ? workMode : undefined,
          employment_type: employmentType !== 'All' ? employmentType : undefined,
          experience_level: experienceLevel !== 'All' ? experienceLevel : undefined,
          limit: 20,
          weights: searchMode === 'hybrid' ? weights : undefined,
        }
        const res =
          searchMode === 'hybrid'
            ? await searchApi.hybrid(payload)
            : await searchApi.semantic(payload)
        setResults(res.results)
        setIntent(res.intent)
        setActiveQuery(cleaned)
      } catch (err: any) {
        setError(err?.response?.data?.detail || 'Search request failed. Please try again.')
      } finally {
        setLoading(false)
      }
    },
    [locationFilter, workMode, employmentType, experienceLevel, searchMode, weights, sortBy, page]
  )

  useEffect(() => {
    runSearch(initialQ)
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [searchMode, workMode, employmentType, experienceLevel, page])

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    setPage(1)
    if (query.trim()) {
      setSearchParams({ q: query.trim() })
    } else {
      setSearchParams({})
    }
    runSearch(query)
  }

  const handleSampleClick = (sample: string) => {
    setQuery(sample)
    setSearchParams({ q: sample })
    runSearch(sample)
  }

  const handleToggleSave = async (job: Job) => {
    if (!isAuthenticated) {
      setError('Please sign in to save jobs.')
      return
    }
    setSavingId(job.id)
    try {
      if (job.is_saved) {
        await savedJobsApi.remove(job.id)
      } else {
        await savedJobsApi.save(job.id)
      }
      setResults((prev) =>
        prev.map((r) =>
          r.job.id === job.id ? { ...r, job: { ...r.job, is_saved: !job.is_saved } } : r
        )
      )
      setBrowseJobs((prev) =>
        prev.map((j) => (j.id === job.id ? { ...j, is_saved: !job.is_saved } : j))
      )
    } finally {
      setSavingId(null)
    }
  }

  const sortedResults = useMemo(() => {
    const copy = [...results]
    if (sortBy === 'date') {
      copy.sort(
        (a, b) => new Date(b.job.posted_date).getTime() - new Date(a.job.posted_date).getTime()
      )
    } else if (sortBy === 'salary') {
      copy.sort((a, b) => (b.job.salary_max || 0) - (a.job.salary_max || 0))
    } else {
      copy.sort((a, b) => b.match_breakdown.overall_score - a.match_breakdown.overall_score)
    }
    return copy
  }, [results, sortBy])

  return (
    <AppLayout>
      <div className="space-y-6">
        {/* Search Hero */}
        <Card className="p-5 sm:p-6">
          <div className="flex flex-col gap-4">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div>
                <h1 className="text-xl font-bold tracking-tight sm:text-2xl">
                  AI Semantic Job Search
                </h1>
                <p className="text-xs text-muted-foreground sm:text-sm">
                  Search using natural language. Powered by all-MiniLM-L6-v2 embeddings and hybrid ranking.
                </p>
              </div>
              <div className="flex items-center gap-1 rounded-lg border border-border bg-secondary/40 p-1">
                <button
                  type="button"
                  onClick={() => setSearchMode('hybrid')}
                  className={`rounded-md px-3 py-1 text-xs font-medium transition-colors ${
                    searchMode === 'hybrid'
                      ? 'bg-primary text-primary-foreground shadow-sm'
                      : 'text-muted-foreground hover:text-foreground'
                  }`}
                >
                  Hybrid Ranking
                </button>
                <button
                  type="button"
                  onClick={() => setSearchMode('semantic')}
                  className={`rounded-md px-3 py-1 text-xs font-medium transition-colors ${
                    searchMode === 'semantic'
                      ? 'bg-primary text-primary-foreground shadow-sm'
                      : 'text-muted-foreground hover:text-foreground'
                  }`}
                >
                  Pure Semantic
                </button>
              </div>
            </div>

            <form onSubmit={handleSubmit} className="flex flex-col gap-2.5 sm:flex-row">
              <div className="relative flex-1">
                <Search className="absolute left-3.5 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground" />
                <Input
                  value={query}
                  onChange={(e) => setQuery(e.target.value)}
                  placeholder='e.g. "Remote jobs requiring React, FastAPI and PostgreSQL"'
                  className="h-11 pl-10 text-sm"
                />
              </div>
              <Button type="submit" size="lg" className="shrink-0">
                <Sparkles className="h-4 w-4" /> Search Jobs
              </Button>
              {searchMode === 'hybrid' && (
                <Button
                  type="button"
                  variant="outline"
                  size="lg"
                  onClick={() => setShowWeights((prev) => !prev)}
                >
                  <SlidersHorizontal className="h-4 w-4" /> Weights
                </Button>
              )}
            </form>

            {/* Sample prompts */}
            <div className="flex flex-wrap items-center gap-2">
              <span className="text-xs text-muted-foreground">Examples:</span>
              {SAMPLE_PROMPTS.map((sample) => (
                <button
                  key={sample}
                  type="button"
                  onClick={() => handleSampleClick(sample)}
                  className="rounded-full border border-border bg-secondary/40 px-2.5 py-1 text-xs text-muted-foreground transition-colors hover:border-primary/40 hover:text-foreground"
                >
                  {sample}
                </button>
              ))}
            </div>

            {/* Configurable Ranking Weights */}
            {showWeights && searchMode === 'hybrid' && (
              <div className="rounded-xl border border-border bg-secondary/30 p-4">
                <div className="mb-3 flex items-center justify-between">
                  <div>
                    <p className="text-sm font-semibold">Configurable Hybrid Ranking Weights</p>
                    <p className="text-xs text-muted-foreground">
                      Adjust relative importance (auto-normalized on search).
                    </p>
                  </div>
                  <Button
                    type="button"
                    variant="ghost"
                    size="sm"
                    onClick={() => setWeights(DEFAULT_WEIGHTS)}
                  >
                    <RotateCcw className="h-3.5 w-3.5" /> Reset (50/25/10/10/5)
                  </Button>
                </div>
                <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-5">
                  {(
                    [
                      ['semantic', 'Semantic Similarity'],
                      ['skill', 'Skill Match'],
                      ['experience', 'Experience'],
                      ['location', 'Location / Mode'],
                      ['employment_type', 'Employment Type'],
                    ] as const
                  ).map(([key, label]) => (
                    <div key={key} className="space-y-1">
                      <div className="flex justify-between text-xs">
                        <span>{label}</span>
                        <span className="font-mono font-semibold">
                          {Math.round(weights[key] * 100)}%
                        </span>
                      </div>
                      <input
                        type="range"
                        min={0}
                        max={1}
                        step={0.05}
                        value={weights[key]}
                        onChange={(e) =>
                          setWeights((prev) => ({ ...prev, [key]: parseFloat(e.target.value) }))
                        }
                        className="w-full accent-indigo-500"
                      />
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        </Card>

        {/* Filters Row */}
        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-5">
          <div className="relative">
            <Filter className="absolute left-3 top-1/2 h-3.5 w-3.5 -translate-y-1/2 text-muted-foreground" />
            <Input
              value={locationFilter}
              onChange={(e) => setLocationFilter(e.target.value)}
              placeholder="Location (e.g. Pune, Remote)"
              className="pl-8"
            />
          </div>
          <Select value={workMode} onChange={(e) => setWorkMode(e.target.value)}>
            <option value="All">All Work Modes</option>
            <option value="Remote">Remote</option>
            <option value="Hybrid">Hybrid</option>
            <option value="On-site">On-site</option>
          </Select>
          <Select value={employmentType} onChange={(e) => setEmploymentType(e.target.value)}>
            <option value="All">All Job Types</option>
            <option value="Full-time">Full-time</option>
            <option value="Internship">Internship</option>
            <option value="Part-time">Part-time</option>
            <option value="Contract">Contract</option>
          </Select>
          <Select value={experienceLevel} onChange={(e) => setExperienceLevel(e.target.value)}>
            <option value="All">All Experience Levels</option>
            <option value="Entry">Entry / Fresh Grad</option>
            <option value="Junior">Junior</option>
            <option value="Mid">Mid-level</option>
            <option value="Senior">Senior</option>
          </Select>
          <Select value={sortBy} onChange={(e) => setSortBy(e.target.value as 'match' | 'date' | 'salary')}>
            <option value="match">Sort: Best AI Match</option>
            <option value="date">Sort: Most Recent</option>
            <option value="salary">Sort: Highest Salary</option>
          </Select>
        </div>

        {/* Extracted Intent Summary */}
        {intent && (
          <div className="flex flex-wrap items-center gap-2 rounded-xl border border-primary/20 bg-primary/5 px-4 py-2.5 text-xs">
            <span className="font-semibold text-primary">AI Detected Intent:</span>
            {intent.extracted_skills.map((sk) => (
              <Badge key={sk} variant="default">
                {sk}
              </Badge>
            ))}
            {intent.inferred_experience_level && (
              <Badge variant="secondary">Level: {intent.inferred_experience_level}</Badge>
            )}
            {intent.inferred_work_mode && (
              <Badge variant="secondary">Mode: {intent.inferred_work_mode}</Badge>
            )}
            {intent.inferred_employment_type && (
              <Badge variant="secondary">Type: {intent.inferred_employment_type}</Badge>
            )}
            {intent.inferred_location && (
              <Badge variant="secondary">Location: {intent.inferred_location}</Badge>
            )}
          </div>
        )}

        {error && (
          <div className="rounded-xl border border-rose-500/30 bg-rose-500/10 p-4 text-sm text-rose-600 dark:text-rose-400">
            {error}
          </div>
        )}

        {/* Results */}
        {loading ? (
          <div className="grid gap-4 md:grid-cols-2">
            {[1, 2, 3, 4].map((i) => (
              <Skeleton key={i} className="h-56 w-full" />
            ))}
          </div>
        ) : activeQuery.trim() && query.trim() ? (
          <div className="space-y-4">
            <p className="text-sm text-muted-foreground">
              Showing <span className="font-semibold text-foreground">{sortedResults.length}</span>{' '}
              ranked roles for “{activeQuery}”
            </p>
            {sortedResults.length === 0 ? (
              <Card className="p-10 text-center">
                <p className="font-medium">No jobs matched your strict filters.</p>
                <p className="mt-1 text-sm text-muted-foreground">
                  Try clearing one of the filters or broadening your natural language query.
                </p>
              </Card>
            ) : (
              <div className="grid gap-4 md:grid-cols-2">
                {sortedResults.map((item) => (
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
          </div>
        ) : (
          <div className="space-y-4">
            <p className="text-sm text-muted-foreground">
              Browsing <span className="font-semibold text-foreground">{totalJobs}</span> seeded demo
              jobs (enter a natural language query above for AI semantic ranking)
            </p>
            <div className="grid gap-4 md:grid-cols-2">
              {browseJobs.map((job) => (
                <JobCard
                  key={job.id}
                  job={job}
                  onToggleSave={handleToggleSave}
                  savingId={savingId}
                />
              ))}
            </div>
            {totalPages > 1 && (
              <div className="flex items-center justify-center gap-2 pt-2">
                <Button
                  variant="outline"
                  size="sm"
                  disabled={page <= 1}
                  onClick={() => setPage((p) => p - 1)}
                >
                  Previous
                </Button>
                <span className="text-xs text-muted-foreground">
                  Page {page} of {totalPages}
                </span>
                <Button
                  variant="outline"
                  size="sm"
                  disabled={page >= totalPages}
                  onClick={() => setPage((p) => p + 1)}
                >
                  Next
                </Button>
              </div>
            )}
          </div>
        )}
      </div>
    </AppLayout>
  )
}
