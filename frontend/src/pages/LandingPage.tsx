import React, { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import {
  ArrowRight,
  Cpu,
  Database,
  Layers,
  Search,
  ShieldCheck,
  Sliders,
  Sparkles,
  Zap,
} from 'lucide-react'
import { ThemeToggle } from '@/components/ThemeToggle'
import { Button } from '@/components/ui/Button'
import { Card } from '@/components/ui/Card'
import { Badge } from '@/components/ui/Badge'
import { useAuth } from '@/context/AuthContext'

const EXAMPLE_QUERIES = [
  'I want a Python developer job with machine learning skills.',
  'Find entry-level software engineering internships in Pune.',
  'Remote jobs requiring React, FastAPI and PostgreSQL.',
  'AI engineer roles suitable for fresh graduates.',
]

export function LandingPage() {
  const [query, setQuery] = useState('')
  const navigate = useNavigate()
  const { isAuthenticated } = useAuth()

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault()
    const target = query.trim()
      ? `/search?q=${encodeURIComponent(query.trim())}`
      : '/search'
    navigate(target)
  }

  return (
    <div className="min-h-screen bg-background text-foreground">
      {/* Header */}
      <header className="sticky top-0 z-40 border-b border-border bg-card/80 backdrop-blur-md">
        <div className="mx-auto flex h-14 max-w-7xl items-center justify-between px-4 sm:px-6">
          <Link to="/" className="flex items-center gap-2 font-bold tracking-tight">
            <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-primary text-primary-foreground">
              <Sparkles className="h-4 w-4" />
            </div>
            <span>
              SmartSearch <span className="text-primary">AI</span>
            </span>
          </Link>

          <div className="flex items-center gap-2">
            <ThemeToggle />
            <Link to="/search">
              <Button variant="ghost" size="sm">
                Explore Jobs
              </Button>
            </Link>
            {isAuthenticated ? (
              <Link to="/dashboard">
                <Button size="sm">Open Dashboard</Button>
              </Link>
            ) : (
              <>
                <Link to="/login">
                  <Button variant="ghost" size="sm">
                    Sign In
                  </Button>
                </Link>
                <Link to="/register">
                  <Button size="sm">Get Started</Button>
                </Link>
              </>
            )}
          </div>
        </div>
      </header>

      {/* Hero Section */}
      <section className="relative overflow-hidden border-b border-border/60">
        <div className="pointer-events-none absolute inset-0 bg-[radial-gradient(ellipse_at_top,rgba(99,102,241,0.14),transparent_60%)]" />
        <div className="relative mx-auto max-w-5xl px-4 py-20 text-center sm:px-6 sm:py-28">
          <Badge variant="default" className="mb-5 px-3 py-1 text-xs">
            <Sparkles className="h-3.5 w-3.5" /> Powered by all-MiniLM-L6-v2 + pgvector Hybrid Search
          </Badge>

          <h1 className="mx-auto max-w-3xl text-4xl font-extrabold tracking-tight sm:text-6xl">
            Discover jobs by <span className="text-primary">meaning & intent</span>, not brittle
            keywords.
          </h1>

          <p className="mx-auto mt-5 max-w-2xl text-base text-muted-foreground sm:text-lg">
            SmartSearch AI combines dense semantic embeddings, skill extraction, and transparent
            multi-signal ranking to match candidates with the right engineering and AI roles.
          </p>

          {/* Natural Language Search Bar */}
          <form onSubmit={handleSearch} className="mx-auto mt-9 max-w-3xl">
            <div className="flex flex-col gap-2 rounded-2xl border border-border bg-card p-2 shadow-glow sm:flex-row sm:items-center">
              <div className="flex flex-1 items-center gap-2.5 px-3">
                <Search className="h-5 w-5 shrink-0 text-primary" />
                <input
                  type="text"
                  value={query}
                  onChange={(e) => setQuery(e.target.value)}
                  placeholder="Describe your ideal role in plain English..."
                  className="h-11 w-full bg-transparent text-sm outline-none placeholder:text-muted-foreground sm:text-base"
                />
              </div>
              <Button type="submit" size="lg" className="shrink-0">
                Semantic Search <ArrowRight className="h-4 w-4" />
              </Button>
            </div>
          </form>

          {/* Example Query Chips */}
          <div className="mx-auto mt-5 flex max-w-3xl flex-wrap items-center justify-center gap-2">
            <span className="text-xs font-medium text-muted-foreground">Try asking:</span>
            {EXAMPLE_QUERIES.map((example) => (
              <button
                key={example}
                type="button"
                onClick={() => navigate(`/search?q=${encodeURIComponent(example)}`)}
                className="rounded-full border border-border bg-card px-3 py-1 text-xs text-muted-foreground transition-colors hover:border-primary/50 hover:text-foreground"
              >
                “{example}”
              </button>
            ))}
          </div>

          <p className="mt-6 text-xs text-muted-foreground">
            Includes clearly labeled demo job postings seeded with real 384-dim vector embeddings.
          </p>
        </div>
      </section>

      {/* Feature Highlights */}
      <section className="mx-auto max-w-7xl px-4 py-16 sm:px-6">
        <div className="mb-10 text-center">
          <h2 className="text-2xl font-bold tracking-tight sm:text-3xl">
            Built for transparent AI job discovery
          </h2>
          <p className="mt-2 text-sm text-muted-foreground">
            Every recommendation explains exactly why it scored well across five configurable dimensions.
          </p>
        </div>

        <div className="grid gap-5 md:grid-cols-3">
          {[
            {
              icon: Cpu,
              title: 'Sentence Transformer Embeddings',
              desc: 'Encodes natural language queries and job descriptions into 384-dimensional normalized vectors via all-MiniLM-L6-v2.',
            },
            {
              icon: Sliders,
              title: 'Configurable Hybrid Ranking',
              desc: 'Blends semantic similarity (50%), skill overlap (25%), experience (10%), location (10%), and employment type (5%).',
            },
            {
              icon: Database,
              title: 'pgvector Similarity Retrieval',
              desc: 'Executes fast cosine distance retrieval backed by PostgreSQL + pgvector HNSW indexing and SQLAlchemy ORM.',
            },
            {
              icon: Zap,
              title: 'Skill & Intent Extraction',
              desc: 'Automatically parses skills, seniority, remote preferences, and cities from conversational search queries.',
            },
            {
              icon: Layers,
              title: 'Personalized Feed & Tracking',
              desc: 'Tracks saved jobs, application stages, and search history to continuously refine dashboard recommendations.',
            },
            {
              icon: ShieldCheck,
              title: 'Secure Full-Stack Architecture',
              desc: 'JWT authentication, bcrypt password hashing, Pydantic validation, and rate-limited search endpoints.',
            },
          ].map((feat) => {
            const Icon = feat.icon
            return (
              <Card key={feat.title} className="p-6 transition-all hover:border-primary/40">
                <div className="mb-4 flex h-10 w-10 items-center justify-center rounded-lg bg-primary/10 text-primary">
                  <Icon className="h-5 w-5" />
                </div>
                <h3 className="text-base font-semibold">{feat.title}</h3>
                <p className="mt-2 text-sm leading-relaxed text-muted-foreground">{feat.desc}</p>
              </Card>
            )
          })}
        </div>
      </section>

      {/* How It Works */}
      <section className="border-t border-border/60 bg-secondary/30 py-16">
        <div className="mx-auto max-w-6xl px-4 sm:px-6">
          <h2 className="text-center text-2xl font-bold tracking-tight sm:text-3xl">
            How SmartSearch AI works
          </h2>
          <div className="mt-10 grid gap-6 md:grid-cols-3">
            {[
              {
                step: '01',
                title: 'Understand Query Intent',
                body: 'Your natural language query is converted into a 384-dim semantic vector while our skill extractor identifies roles, skills, and location hints.',
              },
              {
                step: '02',
                title: 'Vector Retrieval in pgvector',
                body: 'PostgreSQL + pgvector computes cosine distance against indexed job embeddings to surface the most contextually relevant roles.',
              },
              {
                step: '03',
                title: 'Explainable Hybrid Ranking',
                body: 'Each candidate role is scored 0–100 across semantic alignment, skills, experience, location, and job type with clear match reasons.',
              },
            ].map((item) => (
              <Card key={item.step} className="p-6">
                <span className="font-mono text-xs font-semibold text-primary">STEP {item.step}</span>
                <h3 className="mt-2 text-lg font-semibold">{item.title}</h3>
                <p className="mt-2 text-sm text-muted-foreground">{item.body}</p>
              </Card>
            ))}
          </div>

          <div className="mt-12 flex flex-wrap items-center justify-center gap-3">
            <Link to="/register">
              <Button size="lg">
                Create Candidate Profile <ArrowRight className="h-4 w-4" />
              </Button>
            </Link>
            <Link to="/login">
              <Button variant="outline" size="lg">
                Try Demo Account
              </Button>
            </Link>
          </div>
        </div>
      </section>
    </div>
  )
}
