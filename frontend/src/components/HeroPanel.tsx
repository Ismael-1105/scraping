import type { Metric } from '../types/scrape'

type HeroPanelProps = {
  lastRun: string | null
  metrics: Metric[]
}

export function HeroPanel({ lastRun, metrics }: HeroPanelProps) {
  return (
    <section className="hero-panel">
      <div className="hero-copy">
        <p className="eyebrow">🚀 Job Scraper &amp; Analyzer</p>
        <h1>Smart job filtering powered by your profile</h1>
        <p className="hero-description">
          Paste any LinkedIn job search URL and get intelligent compatibility scoring based on your profile.
          We filter opportunities by your criteria and show you the best matches first.
        </p>

        <div className="hero-pills">
          <span>POST /scrape</span>
          <span>Real-time Analysis</span>
          <span>Smart Filtering</span>
        </div>
      </div>

      <div className="hero-panel-card">
        <div>
          <p className="panel-label">Latest Run</p>
          <strong>{lastRun ?? 'No scrapes yet'}</strong>
        </div>
        <div className="hero-stats">
          {metrics.map((metric) => (
            <article key={metric.label}>
              <span>{metric.label}</span>
              <strong>{metric.value}</strong>
            </article>
          ))}
        </div>
      </div>
    </section>
  )
}

