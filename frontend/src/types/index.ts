export interface User {
  id: number
  email: string
  full_name: string
  is_active: boolean
  created_at: string
}

export interface AuthResponse {
  access_token: string
  token_type: string
  user: User
}

export interface CandidateSkill {
  skill_name: string
  proficiency: string
  years: number
}

export interface CandidateProfile {
  id: number
  user_id: number
  full_name: string
  email: string
  headline: string | null
  bio: string | null
  experience_level: string
  years_of_experience: number
  education: string | null
  preferred_roles: string[]
  preferred_locations: string[]
  expected_salary_min: number | null
  expected_salary_max: number | null
  salary_currency: string
  employment_type_preference: string
  work_mode_preference: string
  skills: CandidateSkill[]
  profile_completion: number
  updated_at: string
}

export interface MatchBreakdown {
  overall_score: number
  semantic_score: number
  skill_score: number
  experience_score: number
  location_score: number
  employment_type_score: number
  matched_skills: string[]
  missing_skills: string[]
  reasons: string[]
  weights_used: Record<string, number>
}

export interface Job {
  id: number
  title: string
  company: string
  description: string
  required_skills: string[]
  experience_level: string
  min_years_experience: number
  max_years_experience: number | null
  location: string
  salary_min: number | null
  salary_max: number | null
  salary_currency: string
  employment_type: string
  work_mode: string
  application_url: string
  posted_date: string
  is_demo: boolean
  source: string
  is_saved: boolean
  application_status: string | null
  match_breakdown: MatchBreakdown | null
}

export interface PaginatedJobs {
  items: Job[]
  total: number
  page: number
  page_size: number
  total_pages: number
}

export interface RankingWeightsInput {
  semantic: number
  skill: number
  experience: number
  location: number
  employment_type: number
}

export interface SearchRequestPayload {
  query: string
  location?: string
  work_mode?: string
  employment_type?: string
  experience_level?: string
  min_salary?: number
  limit?: number
  weights?: RankingWeightsInput
}

export interface RankedJobResult {
  job: Job
  match_breakdown: MatchBreakdown
}

export interface QueryIntentSummary {
  extracted_skills: string[]
  inferred_experience_level: string | null
  inferred_work_mode: string | null
  inferred_employment_type: string | null
  inferred_location: string | null
}

export interface SearchResponse {
  query: string
  search_mode: string
  total_results: number
  intent: QueryIntentSummary
  results: RankedJobResult[]
}

export interface SearchHistoryItem {
  id: number
  query: string
  search_mode: string
  filters: Record<string, unknown>
  results_count: number
  matched_skills: string[]
  created_at: string
}

export interface RecommendationsResponse {
  total: number
  based_on: string[]
  recommendations: RankedJobResult[]
}

export interface SavedJob {
  id: number
  job_id: number
  notes: string | null
  created_at: string
  job: Job
}

export type ApplicationStatus = 'applied' | 'interviewing' | 'offer' | 'rejected' | 'withdrawn'

export interface JobApplication {
  id: number
  job_id: number
  status: ApplicationStatus
  cover_note: string | null
  applied_at: string
  updated_at: string
  job: Job
}

export interface SkillStat {
  skill: string
  count: number
}

export interface StatusStat {
  status: string
  count: number
}

export interface SearchTrendPoint {
  date: string
  searches: number
}

export interface AnalyticsDashboard {
  total_jobs: number
  total_searches: number
  saved_jobs_count: number
  applications_count: number
  profile_completion: number
  recent_searches: SearchHistoryItem[]
  top_matched_skills: SkillStat[]
  market_skill_demand: SkillStat[]
  application_status_breakdown: StatusStat[]
  search_activity_trend: SearchTrendPoint[]
}
