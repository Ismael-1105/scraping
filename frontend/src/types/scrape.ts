export type ScrapeMode = 'static' | 'dynamic'
export type RemotePreference = 'any' | 'remote' | 'onsite'

export type JobAnalysis = {
  score: number
  verdict: 'Encaja' | 'Revisar' | 'No conviene'
  remote_match: boolean
  seniority: string
  matched_include: string[]
  matched_exclude: string[]
  missing_include: string[]
  matched_role_terms: string[]
  reasons: string[]
  remote_preference: RemotePreference
  target_role: string
}

export type JobOffer = {
  title: string
  url: string
  score: number
  verdict: JobAnalysis['verdict']
  remote_match: boolean
  seniority: string
  matched_include: string[]
  matched_exclude: string[]
  matched_role_terms: string[]
  reasons: string[]
}

export type ScrapeResponse = {
  success: boolean
  analysis: JobAnalysis
  offers: JobOffer[]
}

export type Metric = {
  label: string
  value: number
}
