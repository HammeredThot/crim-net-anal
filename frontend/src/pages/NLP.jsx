import { useState } from 'react'
import { extractInformation } from '../services/api'

export default function NLP() {
  const [text, setText] = useState('')
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  async function handleExtract() {
    if (!text.trim()) {
      setError('Please enter some text.')
      return
    }

    setLoading(true)
    setError('')
    setResult(null)

    try {
      const data = await extractInformation(text)
      setResult(data)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  function clearText() {
    setText('')
    setResult(null)
    setError('')
  }

  return (
    <div className="nlp-page">
      <div className="dashboard-heading">
        <span className="dashboard-eyebrow">TEXT INTELLIGENCE</span>
        <h2 className="page-title">NLP Information Extraction</h2>
        <p className="page-description">
          Extract entities and possible relationships from
          synthetic investigation notes.
        </p>
      </div>

      <section className="nlp-input-panel">
        <div className="register-heading">
          <div>
            <h3>Source Document</h3>
            <p>Enter investigation notes for automated text analysis.</p>
          </div>
        </div>

        <div className="nlp-input-body">
          <label htmlFor="nlp-source-text">Investigation Notes</label>

          <textarea
            id="nlp-source-text"
            value={text}
            onChange={(event) => {
              setText(event.target.value)
              setResult(null)
              setError('')
            }}
            placeholder="Enter synthetic investigation notes..."
            maxLength={20000}
            rows={10}
            disabled={loading}
          />

          <div className="nlp-character-counter">
            <span>Plain text input</span>
            <span>
              {text.length.toLocaleString('en-IN')} / 20,000 characters
            </span>
          </div>

          <div className="nlp-input-actions">
            <button
              type="button"
              className="nlp-extract-button"
              onClick={handleExtract}
              disabled={loading || !text.trim()}
            >
              <svg width="17" height="17" viewBox="0 0 24 24"
                fill="none" stroke="currentColor" strokeWidth="1.6"
                strokeLinecap="round" strokeLinejoin="round"
                aria-hidden="true">
                <path d="M4 3h12l4 4v14H4zM16 3v5h4M8 12h8M8 16h5"/>
              </svg>
              {loading ? 'Extracting...' : 'Extract Information'}
            </button>

            <button
              type="button"
              className="nlp-clear-button"
              onClick={clearText}
              disabled={loading || !text}
            >
              Clear Text
            </button>
          </div>
        </div>
      </section>

      {loading && (
        <div className="nlp-loading" role="status">
          <span className="upload-spinner" />
          Analyzing text and extracting information...
        </div>
      )}

      {error && (
        <p className="nlp-error" role="alert">{error}</p>
      )}

      {!result && !loading && !error && (
        <section className="nlp-empty">
          <svg width="30" height="30" viewBox="0 0 24 24"
            fill="none" stroke="currentColor" strokeWidth="1.3"
            strokeLinecap="round" aria-hidden="true">
            <rect x="4" y="3" width="16" height="18" rx="2"/>
            <path d="M8 8h8M8 12h8M8 16h5"/>
          </svg>
          <h3>No extraction results yet</h3>
          <p>Enter investigation notes and select Extract Information.</p>
        </section>
      )}

      {result && (
        <div className="nlp-results">
          <div className="nlp-results-heading">
            <h3>Extraction Results</h3>
            <p>Review detected entity mentions and possible relationships.</p>
          </div>

          <div className="nlp-summary-grid">
            <article className="dashboard-metric">
              <span className="metric-top">Extraction Model</span>
              <strong className="nlp-model-value">{result.model}</strong>
              <span className="metric-description">NLP processing engine</span>
            </article>

            <article className="dashboard-metric">
              <span className="metric-top">Entity Mentions</span>
              <strong className="metric-value">{result.total_entities}</strong>
              <span className="metric-description">Detected in source text</span>
            </article>

            <article className="dashboard-metric">
              <span className="metric-top">Possible Relationships</span>
              <strong className="metric-value">{result.total_relationships}</strong>
              <span className="metric-description">Require manual verification</span>
            </article>
          </div>

          <section className="dashboard-register">
            <div className="register-heading">
              <div>
                <h3>Extracted Entities</h3>
                <p>Entity mentions identified in the source document.</p>
              </div>
              <span className="register-count">
                {result.total_entities} mentions
              </span>
            </div>

            {result.entities.length === 0 ? (
              <div className="register-empty">No entities detected.</div>
            ) : (
              <div className="register-table-wrapper">
                <table className="register-table">
                  <thead>
                    <tr>
                      <th>No.</th>
                      <th>Entity Text</th>
                      <th>Classification</th>
                      <th>Character Offset</th>
                    </tr>
                  </thead>
                  <tbody>
                    {result.entities.map((entity, index) => (
                      <tr key={`${entity.start_char}-${index}`}>
                        <td>{index + 1}</td>
                        <td><strong>{entity.text}</strong></td>
                        <td>
                          <span className="nlp-type-label">
                            {entity.entity_type}
                          </span>
                        </td>
                        <td>{entity.start_char}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </section>

          <section className="dashboard-register">
            <div className="register-heading">
              <div>
                <h3>Extracted Relationships</h3>
                <p>Potential connections inferred from the source text.</p>
              </div>
              <span className="register-count">
                {result.total_relationships} relationships
              </span>
            </div>

            {result.relationships.length === 0 && (
              <div className="register-empty">
                No relationships detected.
              </div>
            )}

            <div className="nlp-relationship-list">
              {result.relationships.map((relationship, index) => (
                <article className="nlp-relationship-card" key={index}>
                  <div className="nlp-relationship-header">
                    <span>Relationship {index + 1}</span>
                    <span className="nlp-unverified">Unverified</span>
                  </div>

                  <div className="nlp-relationship-flow">
                    <div className="nlp-relationship-entity">
                      <strong>{relationship.source}</strong>
                      <span>{relationship.source_type}</span>
                    </div>

                    <div className="nlp-relationship-connector">
                      <span>{relationship.relationship_type}</span>
                      <div className="nlp-connector-line" />
                    </div>

                    <div className="nlp-relationship-entity">
                      <strong>{relationship.target}</strong>
                      <span>{relationship.target_type}</span>
                    </div>
                  </div>

                  <div className="nlp-evidence">
                    <span>Supporting Text</span>
                    <p>{relationship.evidence}</p>
                  </div>

                  <div className="nlp-method">
                    Extraction method: {relationship.extraction_method}
                  </div>
                </article>
              ))}
            </div>
          </section>

          <div className="nlp-disclaimer">
            <strong>Verification Notice</strong>
            <p>{result.disclaimer}</p>
          </div>
        </div>
      )}
    </div>
  )
}
