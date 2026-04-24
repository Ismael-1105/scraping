import type { JobAnalysis, JobOffer } from '../types/scrape'
import { verdictTone } from '../utils/scrape'

type ScrapeResultsPanelProps = {
  analysis: JobAnalysis | null
  offers: JobOffer[]
}

export function ScrapeResultsPanel({ analysis, offers }: ScrapeResultsPanelProps) {
  return (
    <section className="results-panel" aria-live="polite">
      <div className="panel-header">
        <div>
          <p className="panel-label">Results</p>
          <h2>Job Compatibility Report</h2>
        </div>
        {analysis ? (
          <span className={`status-banner ${verdictTone(analysis.verdict)}`}>
            {analysis.verdict === 'Encaja' ? '✓' : analysis.verdict === 'Revisar' ? '○' : '✕'} {analysis.verdict}
          </span>
        ) : (
          <span className="status-banner neutral">Ready to Analyze</span>
        )}
      </div>

      {analysis ? (
        <div className="results-content">
          {/* Analysis Summary Card */}
          <article className="summary-card analysis-card">
            <div className="analysis-topline">
              <div>
                <p className="panel-label">Compatibility Score</p>
                <h3>{analysis.score}</h3>
              </div>
              <span className={`score-pill score-${verdictTone(analysis.verdict)}`}>
                {analysis.verdict === 'Encaja' ? '✓ Great Fit' : analysis.verdict === 'Revisar' ? 'Consider' : 'Pass'}
              </span>
            </div>

            <div className="score-bar" aria-hidden="true">
              <span style={{ width: `${analysis.score}%` }} />
            </div>

            <div className="analysis-meta">
              <article>
                <span>Target Role</span>
                <strong>{analysis.target_role || 'Not specified'}</strong>
              </article>
              <article>
                <span>Seniority Level</span>
                <strong>{analysis.seniority}</strong>
              </article>
              <article>
                <span>Remote</span>
                <strong>{analysis.remote_match ? 'Detected' : 'Unclear'}</strong>
              </article>
              <article>
                <span>Your Preference</span>
                <strong>{analysis.remote_preference}</strong>
              </article>
            </div>

            <div className="analysis-columns">
              <section>
                <h4>✓ Matches</h4>
                {analysis.matched_include.length || analysis.matched_role_terms.length ? (
                  <div className="chip-stack">
                    {analysis.matched_include.map((term) => (
                      <span key={term} className="match-chip success-chip">{term}</span>
                    ))}
                    {analysis.matched_role_terms.map((term) => (
                      <span key={term} className="match-chip">{term}</span>
                    ))}
                  </div>
                ) : (
                  <p className="empty-copy">No strong matches detected</p>
                )}
              </section>

              <section>
                <h4>⚠️ Alerts</h4>
                {analysis.matched_exclude.length || analysis.missing_include.length ? (
                  <div className="chip-stack">
                    {analysis.matched_exclude.map((term) => (
                      <span key={term} className="match-chip danger-chip">{term}</span>
                    ))}
                    {analysis.missing_include.slice(0, 6).map((term) => (
                      <span key={term} className="match-chip warning-chip">Missing: {term}</span>
                    ))}
                  </div>
                ) : (
                  <p className="empty-copy">No major concerns</p>
                )}
              </section>
            </div>

            <ul className="reason-list">
              {analysis.reasons.map((reason) => (
                <li key={reason}>{reason}</li>
              ))}
            </ul>
          </article>

          {/* Offers Ranking */}
          <article className="summary-card offers-card">
            <div className="compact-header">
              <div>
                <p className="panel-label">Ranking</p>
                <h3>Offers by Match Quality</h3>
              </div>
              <span className="status-banner neutral">
                {offers.length ? `${offers.length} Offers` : 'No offers'}
              </span>
            </div>

            {offers.length ? (
              <div className="offer-list">
                {offers.map((offer, index) => (
                  <article key={`${offer.url}-${index}`} className={`offer-card offer-${verdictTone(offer.verdict)}`}>
                    <div className="offer-topline">
                      <div>
                        <p className="offer-rank">#{index + 1}</p>
                        <h4>{offer.title}</h4>
                        <a href={offer.url} target="_blank" rel="noreferrer">
                          View on LinkedIn →
                        </a>
                      </div>
                      <div className="offer-scorebox">
                        <strong>{offer.score}</strong>
                        <span>{offer.verdict}</span>
                      </div>
                    </div>

                    <div className="offer-bar" aria-hidden="true">
                      <span style={{ width: `${offer.score}%` }} />
                    </div>

                    <div className="offer-meta">
                      <span>{offer.seniority}</span>
                      <span>{offer.remote_match ? '🌐 Remote' : '📍 Onsite'}</span>
                    </div>

                    <div className="chip-stack offer-chips">
                      {offer.matched_include.slice(0, 4).map((term) => (
                        <span key={term} className="match-chip success-chip">{term}</span>
                      ))}
                      {offer.matched_role_terms.slice(0, 3).map((term) => (
                        <span key={term} className="match-chip">{term}</span>
                      ))}
                      {offer.matched_exclude.slice(0, 3).map((term) => (
                        <span key={term} className="match-chip danger-chip">{term}</span>
                      ))}
                    </div>

                    <ul className="offer-reasons">
                      {offer.reasons.slice(0, 3).map((reason) => (
                        <li key={reason}>{reason}</li>
                      ))}
                    </ul>
                  </article>
                ))}
              </div>
            ) : (
              <p className="empty-copy">No job listings found. Try a different job search page.</p>
            )}
          </article>
        </div>
      ) : (
        <div className="empty-state">
          <div className="empty-badge">Ready</div>
          <p>
            Paste a LinkedIn job search URL, configure your filters, and click <strong>Analyze Jobs</strong> to see compatibility scores for all opportunities.
          </p>
        </div>
      )}
    </section>
  )
}

