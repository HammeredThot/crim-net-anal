import LoadingSpinner from '../components/LoadingSpinner.jsx'
import ErrorMessage from '../components/ErrorMessage.jsx'
import { useState, useEffect } from 'react'
import { getCaseDetails } from '../services/api.js'

const entityStyles = {
  Person: { label: 'Persons', color: '#2563eb' },
  Organization: { label: 'Organizations', color: '#7c3aed' },
  PhoneNumber: { label: 'Phone Numbers', color: '#0891b2' },
  BankAccount: { label: 'Bank Accounts', color: '#059669' },
  Vehicle: { label: 'Vehicles', color: '#d97706' },
  Location: { label: 'Locations', color: '#64748b' }
}

function CaseDetails({ caseId, onBack, onExploreNetwork }) {
  const [details, setDetails] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  useEffect(() => {
    let ignore = false

    getCaseDetails(caseId)
      .then(data => {
        if (!ignore) setDetails(data)
      })
      .catch(error => {
        if (!ignore) setError(error.message)
      })
      .finally(() => {
        if (!ignore) setLoading(false)
      })

    return () => {
      ignore = true
    }
  }, [caseId])

  const format = value => value.toLocaleString('en-IN')

  const entities = details
    ? Object.entries(details.entity_counts)
    : []

  return (
    <div className="case-detail-page">
      <button
        type="button"
        className="case-back-link"
        onClick={onBack}
      >
        <span aria-hidden="true">&larr;</span>
        Back to Cases
      </button>

      <div className="dashboard-heading">
        <span className="dashboard-eyebrow">CASE OVERVIEW</span>
        <h2 className="page-title">{caseId}</h2>
        <p className="page-description">
          Investigation case overview and entity distribution.
        </p>
      </div>

      {loading ? (
        <LoadingSpinner message="Loading case details..." />
      ) : error ? (
        <ErrorMessage message={error} />
      ) : details && (
        <>
          <section className="case-overview-panel">
            <div className="case-overview-heading">
              <div>
                <h3>Case Summary</h3>
                <p>Overview of the selected investigation dataset.</p>
              </div>

              <button
                type="button"
                className="case-explore-button"
                onClick={() => onExploreNetwork(caseId)}
              >
                <svg width="18" height="18" viewBox="0 0 24 24"
                  fill="none" stroke="currentColor"
                  strokeWidth="1.6" aria-hidden="true">
                  <circle cx="12" cy="4" r="2.5" />
                  <circle cx="5" cy="19" r="2.5" />
                  <circle cx="19" cy="19" r="2.5" />
                  <path d="m11 6-5 11m7-11 5 11M8 19h8" />
                </svg>
                Explore Network
                <span aria-hidden="true">&rarr;</span>
              </button>
            </div>

            <div className="case-summary-grid">
              <div className="case-summary-item">
                <span>Case Identifier</span>
                <strong>{caseId}</strong>
              </div>

              <div className="case-summary-item">
                <span>Total Entities</span>
                <strong>{format(details.total_nodes)}</strong>
              </div>

              <div className="case-summary-item">
                <span>Entity Classifications</span>
                <strong>{entities.length}</strong>
              </div>
            </div>
          </section>

          <section className="case-distribution-panel">
            <div className="register-heading">
              <div>
                <h3>Entity Distribution</h3>
                <p>Composition of entities within this investigation.</p>
              </div>
            </div>

            <div className="case-stacked-bar"
              aria-label="Entity distribution">
              {entities.map(([type, count]) => {
                const percentage = details.total_nodes
                  ? count / details.total_nodes * 100
                  : 0

                return (
                  <div
                    key={type}
                    title={`${type}: ${count}`}
                    style={{
                      width: `${percentage}%`,
                      background: entityStyles[type]?.color || '#64748b'
                    }}
                  />
                )
              })}
            </div>

            <div className="register-table-wrapper">
              <table className="register-table distribution-table">
                <thead>
                  <tr>
                    <th>Entity Type</th>
                    <th>Count</th>
                    <th>Proportion</th>
                    <th>Distribution</th>
                  </tr>
                </thead>

                <tbody>
                  {entities.map(([type, count]) => {
                    const style = entityStyles[type] || {
                      label: type,
                      color: '#64748b'
                    }

                    const percentage = details.total_nodes
                      ? count / details.total_nodes * 100
                      : 0

                    return (
                      <tr key={type}>
                        <td>
                          <div className="distribution-label">
                            <span
                              className="distribution-dot"
                              style={{ background: style.color }}
                            />
                            <strong>{style.label}</strong>
                          </div>
                        </td>

                        <td>{format(count)}</td>
                        <td>{percentage.toFixed(1)}%</td>

                        <td>
                          <div className="distribution-track">
                            <div style={{
                              width: `${percentage}%`,
                              background: style.color
                            }} />
                          </div>
                        </td>
                      </tr>
                    )
                  })}
                </tbody>

                <tfoot>
                  <tr>
                    <td>Total Entities</td>
                    <td>{format(details.total_nodes)}</td>
                    <td>{details.total_nodes ? '100%' : '0%'}</td>
                    <td />
                  </tr>
                </tfoot>
              </table>
            </div>
          </section>
        </>
      )}
    </div>
  )
}

export default CaseDetails
