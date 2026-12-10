import LoadingSpinner from '../components/LoadingSpinner.jsx'
import ErrorMessage from '../components/ErrorMessage.jsx'

import { useState, useEffect } from 'react'
import { getCaseDetails } from '../services/api.js'

function CaseDetails({ caseId, onBack, onExploreNetwork }) {
  const [details, setDetails] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  useEffect(() => {
    let ignore = false

    getCaseDetails(caseId)
      .then((data) => {
        if (!ignore) setDetails(data)
      })
      .catch((error) => {
        if (!ignore) setError(error.message)
      })
      .finally(() => {
        if (!ignore) setLoading(false)
      })

    return () => {
      ignore = true
    }
  }, [caseId])

  return (
    <div>
      <button className="back-button" onClick={onBack}>
        Back to Cases
      </button>

      <h2 className="page-title">{caseId}</h2>

      <p className="page-description">
        Investigation case overview and entity breakdown.
      </p>

      {loading ? (
        <LoadingSpinner message="Loading case details..." />
      ) : error ? (
        <ErrorMessage message={error} />
      ) : details && (
        <div>
          <div className="stats-grid">
            <div className="stat-card">
              <p>Total Entities</p>
              <h2>{details.total_nodes}</h2>
            </div>
          </div>

          <button
            className="primary-button"
            type="button"
            onClick={() => onExploreNetwork(caseId)}
            style={{ margin: '16px 0' }}
          >
            Explore Network
          </button>

          <h3>Entity Breakdown</h3>

          <div className="stats-grid">
            {Object.entries(details.entity_counts).map(
              ([entityType, count]) => (
                <div className="stat-card" key={entityType}>
                  <p>{entityType}</p>
                  <h2>{count}</h2>
                </div>
              )
            )}
          </div>
        </div>
      )}
    </div>
  )
}

export default CaseDetails


