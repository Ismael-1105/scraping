import type { JobAnalysis, JobOffer, Metric } from '../types/scrape'

export const API_BASE = import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:8000'

export const sampleTargets = ['https://www.linkedin.com/jobs/search/?keywords=python']

export function normalizeUrl(input: string) {
  const trimmed = input.trim()

  if (!trimmed) {
    return ''
  }

  try {
    return new URL(trimmed).toString()
  } catch {
    return new URL(`https://${trimmed}`).toString()
  }
}

export function isLinkedInUrl(value: string) {
  try {
    return new URL(value).hostname.includes('linkedin.com')
  } catch {
    return false
  }
}

export function splitTerms(value: string) {
  return value
    .split(/[,\n;]/)
    .map((item) => item.trim())
    .filter(Boolean)
}

export function verdictTone(verdict: JobAnalysis['verdict']) {
  if (verdict === 'Encaja') {
    return 'positive'
  }

  if (verdict === 'No conviene') {
    return 'negative'
  }

  return 'warning'
}

export function buildMetrics(analysis: JobAnalysis | null, offers: JobOffer[]): Metric[] {
  if (!analysis) {
    return [
      { label: 'Ofertas', value: 0 },
      { label: 'Score top', value: 0 },
      { label: 'Encaja', value: 0 },
      { label: 'Revisar', value: 0 },
    ]
  }

  const verdictCounts = offers.reduce(
    (accumulator, offer) => {
      if (offer.verdict === 'Encaja') {
        accumulator.good += 1
      } else if (offer.verdict === 'Revisar') {
        accumulator.review += 1
      }

      return accumulator
    },
    { good: 0, review: 0 },
  )

  return [
    { label: 'Ofertas', value: offers.length },
    { label: 'Score top', value: analysis.score },
    { label: 'Encaja', value: verdictCounts.good },
    { label: 'Revisar', value: verdictCounts.review },
  ]
}
