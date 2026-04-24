import type { FormEvent } from 'react'
import type { RemotePreference, ScrapeMode } from '../types/scrape'

type ScrapeControlPanelProps = {
  url: string
  mode: ScrapeMode
  targetRole: string
  includeTerms: string
  excludeTerms: string
  remotePreference: RemotePreference
  loading: boolean
  error: string | null
  apiBase: string
  sampleTargets: string[]
  onSubmit: (event: FormEvent<HTMLFormElement>) => void
  onUrlChange: (value: string) => void
  onModeChange: (value: ScrapeMode) => void
  onTargetRoleChange: (value: string) => void
  onIncludeTermsChange: (value: string) => void
  onExcludeTermsChange: (value: string) => void
  onRemotePreferenceChange: (value: RemotePreference) => void
}

export function ScrapeControlPanel({
  url,
  mode,
  targetRole,
  includeTerms,
  excludeTerms,
  remotePreference,
  loading,
  error,
  apiBase,
  sampleTargets,
  onSubmit,
  onUrlChange,
  onModeChange,
  onTargetRoleChange,
  onIncludeTermsChange,
  onExcludeTermsChange,
  onRemotePreferenceChange,
}: ScrapeControlPanelProps) {
  return (
    <form className="control-panel" onSubmit={onSubmit}>
      <div className="panel-header">
        <div>
          <p className="panel-label">Input</p>
          <h2>Configure Your Scrape</h2>
        </div>
        <span className={`mode-badge mode-${mode}`}>{mode === 'static' ? '📄 Static' : '⚙️ Dynamic'}</span>
      </div>

      {/* URL Input Section */}
      <label className="field">
        <span>LinkedIn URL</span>
        <input
          value={url}
          onChange={(event) => onUrlChange(event.target.value)}
          type="url"
          placeholder="https://www.linkedin.com/jobs/search/?keywords=python"
          autoComplete="off"
          spellCheck={false}
        />
      </label>

      {/* Quick URL Examples */}
      {sampleTargets.length > 0 && (
        <div className="sample-row" aria-label="Sample URLs">
          {sampleTargets.map((target) => (
            <button key={target} type="button" className="sample-chip" onClick={() => onUrlChange(target)}>
              {target.replace(/^https?:\/\//, '').split('/').slice(0, 2).join('/')}
            </button>
          ))}
        </div>
      )}

      {/* Job Filters Block */}
      <div className="filter-block">
        <p className="panel-label">Job Filters</p>

        <label className="field">
          <span>Target Role (Optional)</span>
          <input
            value={targetRole}
            onChange={(event) => onTargetRoleChange(event.target.value)}
            type="text"
            placeholder="e.g., Senior Frontend Engineer"
            autoComplete="off"
          />
        </label>

        <label className="field">
          <span>Required Skills (Comma-separated)</span>
          <textarea
            value={includeTerms}
            onChange={(event) => onIncludeTermsChange(event.target.value)}
            rows={3}
            placeholder="e.g., React, TypeScript, GraphQL"
          />
        </label>

        <label className="field">
          <span>Exclude Keywords (Comma-separated)</span>
          <textarea
            value={excludeTerms}
            onChange={(event) => onExcludeTermsChange(event.target.value)}
            rows={3}
            placeholder="e.g., Legacy .NET, Enterprise"
          />
        </label>

        <label className="field">
          <span>Work Mode</span>
          <select
            value={remotePreference}
            onChange={(event) => onRemotePreferenceChange(event.target.value as RemotePreference)}
          >
            <option value="any">Any (Remote / Onsite)</option>
            <option value="remote">Remote Only</option>
            <option value="onsite">Onsite Only</option>
          </select>
        </label>
      </div>

      {/* Scrape Mode Toggle */}
      <div className="toggle-group" role="radiogroup" aria-label="Scrape mode">
        <button
          type="button"
          className={mode === 'static' ? 'toggle-button active' : 'toggle-button'}
          onClick={() => onModeChange('static')}
        >
          📄 Static
        </button>
        <button
          type="button"
          className={mode === 'dynamic' ? 'toggle-button active' : 'toggle-button'}
          onClick={() => onModeChange('dynamic')}
        >
          ⚙️ Dynamic
        </button>
      </div>

      {/* Submit Button */}
      <div className="action-row">
        <button type="submit" className="primary-action" disabled={loading}>
          {loading ? '🔄 Analyzing...' : '▶️ Analyze Jobs'}
        </button>
      </div>

      {/* Helper Text */}
      <p className="helper-text">
        <strong>API Endpoint:</strong> {apiBase}
        <br />
        <strong>Tip:</strong> Use job search result pages for best results. The analyzer filters offers by your profile automatically.
      </p>

      {/* Error Banner */}
      {error ? <div className="status-banner error">⚠️ {error}</div> : null}
    </form>
  )
}

