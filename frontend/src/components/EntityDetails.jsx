import LoadingSpinner from './LoadingSpinner.jsx'
import ErrorMessage from './ErrorMessage.jsx'

import { useState, useEffect } from 'react'
import {
  getEntityDetails,
  getEntityConnections
} from '../services/api.js'

function EntityDetails({ caseId, entityId, onClose }) {
  const [details, setDetails] = useState(null)
  const [connections, setConnections] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  useEffect(() => {
    let ignore = false

    Promise.all([
      getEntityDetails(caseId, entityId),
      getEntityConnections(caseId, entityId)
    ])
      .then(([entityData, connectionData]) => {
        if (!ignore) {
          setDetails(entityData)
          setConnections(connectionData.connections)
        }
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
  }, [caseId, entityId])

  function getName(properties, fallback) {
    return (
      properties.name ||
      properties.number ||
      properties.account_number ||
      properties.registration_number ||
      fallback
    )
  }

  function formatValue(value) {
    if (value === null || value === undefined) {
      return 'Not available'
    }

    if (typeof value === 'object') {
      return JSON.stringify(value)
    }

    return String(value)
  }

  return (
    <aside className="entity-details-panel">
      <div className="panel-header">
        <h2>Entity Details</h2>

        <button
          className="back-button"
          onClick={onClose}
        >
          Close
        </button>
      </div>

      {loading && <LoadingSpinner message="Loading entity details..." />}

      {error && (
        <ErrorMessage message={error} />
      )}

      {!loading && !error && details && (
        <div>
          <h2>{getName(details.properties, details.id)}</h2>

          <p className="entity-subtitle">
            {details.id} | {details.entity_type}
          </p>

          <h3>Entity Properties</h3>

          <div className="property-list">
            {Object.entries(details.properties).map(
              ([name, value]) => (
                <div className="property-row" key={name}>
                  <span>{name.replaceAll('_', ' ')}</span>
                  <strong>{formatValue(value)}</strong>
                </div>
              )
            )}
          </div>

          <h3>Connections ({connections.length})</h3>

          {connections.length === 0 ? (
            <p>No connections found.</p>
          ) : (
            <div className="connection-list">
              {connections.map((connection) => (
                <div
                  className="connection-card"
                  key={connection.relationship_id}
                >
                  <span className="relationship-label">
                    {connection.relationship_type}
                  </span>

                  <h4>
                    {getName(
                      connection.connected_entity_properties,
                      connection.connected_entity_id
                    )}
                  </h4>

                  <p>
                    {connection.connected_entity_id}
                    {' | '}
                    {connection.connected_entity_type}
                  </p>

                  <p>
                    {connection.source}
                    {' -> '}
                    {connection.target}
                  </p>
                </div>
              ))}
            </div>
          )}
        </div>
      )}
    </aside>
  )
}

export default EntityDetails

