import { useMemo, useState } from 'react'
import type { FormEvent } from 'react'
import { HeroPanel } from './components/HeroPanel'
import { ScrapeControlPanel } from './components/ScrapeControlPanel'
import { ScrapeResultsPanel } from './components/ScrapeResultsPanel'
import type { JobAnalysis, JobOffer, RemotePreference, ScrapeMode, ScrapeResponse } from './types/scrape'
import { API_BASE, buildMetrics, isLinkedInUrl, normalizeUrl, sampleTargets, splitTerms } from './utils/scrape'
import './App.css'

function App() {
  const [url, setUrl] = useState('https://www.linkedin.com/jobs')
  const [mode, setMode] = useState<ScrapeMode>('static')
  const [targetRole, setTargetRole] = useState('')
  const [includeTerms, setIncludeTerms] = useState('')
  const [excludeTerms, setExcludeTerms] = useState('')
  const [remotePreference, setRemotePreference] = useState<RemotePreference>('any')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [analysis, setAnalysis] = useState<JobAnalysis | null>(null)
  const [offers, setOffers] = useState<JobOffer[]>([])
  const [lastRun, setLastRun] = useState<string | null>(null)

  const metrics = useMemo(() => buildMetrics(analysis, offers), [analysis, offers])

  const includedTerms = useMemo(() => splitTerms(includeTerms), [includeTerms])
  const excludedTerms = useMemo(() => splitTerms(excludeTerms), [excludeTerms])

  async function runScrape(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()

    const normalizedUrl = normalizeUrl(url)

    if (!normalizedUrl) {
      setError('Ingresa una URL válida antes de lanzar el scrape.')
      return
    }

    if (!isLinkedInUrl(normalizedUrl)) {
      setError('Solo se admiten URLs de LinkedIn.')
      return
    }

    setLoading(true)
    setError(null)

    try {
      const response = await fetch(`${API_BASE}/scrape`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          url: normalizedUrl,
          mode,
          target_role: targetRole,
          include_terms: includedTerms,
          exclude_terms: excludedTerms,
          remote_preference: remotePreference,
        }),
      })

      const payload = (await response.json()) as ScrapeResponse | { detail?: string }

      if (!response.ok || !('success' in payload) || !payload.success) {
        throw new Error('detail' in payload && payload.detail ? payload.detail : 'No se pudo completar el scrape.')
      }

      setAnalysis(payload.analysis)
      setOffers(payload.offers ?? [])
      setLastRun(new Date().toLocaleString())
    } catch (scrapeError) {
      const message = scrapeError instanceof Error ? scrapeError.message : 'No se pudo completar el scrape.'
      setError(message)
      setAnalysis(null)
      setOffers([])
    } finally {
      setLoading(false)
    }
  }

  return (
    <main className="app-shell">
      <HeroPanel lastRun={lastRun} metrics={metrics} />

      <section className="workspace-grid">
        <ScrapeControlPanel
          url={url}
          mode={mode}
          targetRole={targetRole}
          includeTerms={includeTerms}
          excludeTerms={excludeTerms}
          remotePreference={remotePreference}
          loading={loading}
          error={error}
          apiBase={API_BASE}
          sampleTargets={sampleTargets}
          onSubmit={runScrape}
          onUrlChange={setUrl}
          onModeChange={setMode}
          onTargetRoleChange={setTargetRole}
          onIncludeTermsChange={setIncludeTerms}
          onExcludeTermsChange={setExcludeTerms}
          onRemotePreferenceChange={setRemotePreference}
        />

        <ScrapeResultsPanel analysis={analysis} offers={offers} />
      </section>
    </main>
  )
}

export default App
