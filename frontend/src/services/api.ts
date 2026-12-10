import axios from 'axios'
import type {
  AnalyticsDashboard,
  ApplicationStatus,
  AuthResponse,
  CandidateProfile,
  Job,
  JobApplication,
  PaginatedJobs,
  RecommendationsResponse,
  SavedJob,
  SearchHistoryItem,
  SearchRequestPayload,
  SearchResponse,
  User,
} from '@/types'

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || '/api'

export const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

apiClient.interceptors.request.use((config) => {
  const token = localStorage.getItem('smartsearch_token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

export const authApi = {
  register: async (full_name: string, email: string, password: string): Promise<AuthResponse> => {
    const { data } = await apiClient.post<AuthResponse>('/auth/register', {
      full_name,
      email,
      password,
    })
    return data
  },
  login: async (email: string, password: string): Promise<AuthResponse> => {
    const { data } = await apiClient.post<AuthResponse>('/auth/login', { email, password })
    return data
  },
  logout: async (): Promise<void> => {
    await apiClient.post('/auth/logout')
  },
  me: async (): Promise<User> => {
    const { data } = await apiClient.get<User>('/auth/me')
    return data
  },
}

export const candidateApi = {
  getProfile: async (): Promise<CandidateProfile> => {
    const { data } = await apiClient.get<CandidateProfile>('/candidates/profile')
    return data
  },
  updateProfile: async (payload: Partial<CandidateProfile>): Promise<CandidateProfile> => {
    const { data } = await apiClient.put<CandidateProfile>('/candidates/profile', payload)
    return data
  },
}

export const jobsApi = {
  list: async (params?: Record<string, string | number | undefined>): Promise<PaginatedJobs> => {
    const { data } = await apiClient.get<PaginatedJobs>('/jobs', { params })
    return data
  },
  getById: async (jobId: number): Promise<Job> => {
    const { data } = await apiClient.get<Job>(`/jobs/${jobId}`)
    return data
  },
  create: async (payload: Partial<Job>): Promise<Job> => {
    const { data } = await apiClient.post<Job>('/jobs', payload)
    return data
  },
}

export const searchApi = {
  semantic: async (payload: SearchRequestPayload): Promise<SearchResponse> => {
    const { data } = await apiClient.post<SearchResponse>('/search/semantic', payload)
    return data
  },
  hybrid: async (payload: SearchRequestPayload): Promise<SearchResponse> => {
    const { data } = await apiClient.post<SearchResponse>('/search/hybrid', payload)
    return data
  },
  history: async (): Promise<SearchHistoryItem[]> => {
    const { data } = await apiClient.get<SearchHistoryItem[]>('/search/history')
    return data
  },
}

export const recommendationsApi = {
  list: async (limit = 6): Promise<RecommendationsResponse> => {
    const { data } = await apiClient.get<RecommendationsResponse>('/recommendations', {
      params: { limit },
    })
    return data
  },
}

export const savedJobsApi = {
  list: async (): Promise<SavedJob[]> => {
    const { data } = await apiClient.get<SavedJob[]>('/saved-jobs')
    return data
  },
  save: async (jobId: number, notes?: string): Promise<SavedJob> => {
    const { data } = await apiClient.post<SavedJob>(`/saved-jobs/${jobId}`, { notes })
    return data
  },
  remove: async (jobId: number): Promise<void> => {
    await apiClient.delete(`/saved-jobs/${jobId}`)
  },
}

export const applicationsApi = {
  list: async (): Promise<JobApplication[]> => {
    const { data } = await apiClient.get<JobApplication[]>('/applications')
    return data
  },
  apply: async (jobId: number, cover_note?: string): Promise<JobApplication> => {
    const { data } = await apiClient.post<JobApplication>(`/applications/${jobId}`, { cover_note })
    return data
  },
  updateStatus: async (
    applicationId: number,
    status: ApplicationStatus,
    cover_note?: string
  ): Promise<JobApplication> => {
    const { data } = await apiClient.put<JobApplication>(`/applications/${applicationId}`, {
      status,
      cover_note,
    })
    return data
  },
}

export const analyticsApi = {
  dashboard: async (): Promise<AnalyticsDashboard> => {
    const { data } = await apiClient.get<AnalyticsDashboard>('/analytics/dashboard')
    return data
  },
}
