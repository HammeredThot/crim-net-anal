import LoadingSpinner from '../components/LoadingSpinner.jsx'
import ErrorMessage from '../components/ErrorMessage.jsx'

import { useState } from 'react'
import { getEntities } from '../services/api.js'
import EntityDetails from '../components/EntityDetails.jsx'

const ENTITY_TYPES = [
  'Person',
  'Organization',
  'PhoneNumber',
  'BankAccount',
  'Vehicle',
  'Location'
]

function EntitySearch({ cases }) {
  const [caseId, setCaseId] = useState(cases[0]?.case_id || '')
  const [search, setSearch] = useState('')
  const [entityType, setEntityType] = useState('')
  const [entities, setEntities] = useState([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [hasSearched, setHasSearched] = useState(false)
  const [selectedEntity, setSelectedEntity] = useState(null)
  const [resultCaseId, setResultCaseId] = useState('')

  async function handleSearch(event) {
    event.preventDefault()

    setLoading(true)
    setError(null)
    setEntities([])
    setSelectedEntity(null)
    setHasSearched(true)

    try {
      const data = await getEntities(caseId, search, entityType)
      setEntities(data.entities)
      setResultCaseId(caseId)
    } catch (error) {
      setError(error.message)
    } finally {
      setLoading(false)
    }
  }

  function getEntityName(entity) {
    const properties = entity.properties

    return (
      properties.name ||
      properties.number ||
      properties.account_number ||
      properties.registration_number ||
      entity.id
    )
  }

  return (
    <div>
      <h2 className="page-title">Search Entities</h2>

      <p className="page-description">
        Search and explore entities within an investigation case.
      </p>

      <form className="search-form" onSubmit={handleSearch}>
        <div className="form-group">
          <label htmlFor="case-select">Investigation Case</label>

          <select
            id="case-select"
            value={caseId}
            disabled={loading}
            onChange={(event) => {
              setCaseId(event.target.value)
              setEntities([])
              setSelectedEntity(null)
              setHasSearched(false)
              setError(null)
            }}
            required
          >
            <option value="">Select a case</option>

            {cases.map((item) => (
              <option key={item.case_id} value={item.case_id}>
                {item.case_id}
              </option>
            ))}
          </select>
        </div>

        <div className="form-group">
          <label htmlFor="entity-type">Entity Type</label>

          <select
            id="entity-type"
            value={entityType}
            onChange={(event) => setEntityType(event.target.value)}
          >
            <option value="">All Entity Types</option>

            {ENTITY_TYPES.map((type) => (
              <option key={type} value={type}>
                {type}
              </option>
            ))}
          </select>
        </div>

        <div className="form-group">
          <label htmlFor="entity-search">Search Query</label>

          <input
            id="entity-search"
            type="text"
            placeholder="Enter entity name or ID..."
            value={search}
            onChange={(event) => setSearch(event.target.value)}
          />
        </div>

        <button
          className="primary-button"
          type="submit"
          disabled={loading || !caseId}
        >
          {loading ? 'Searching...' : 'Search'}
        </button>
      </form>

      {loading && <LoadingSpinner message="Searching entities..." />}

      {error && <ErrorMessage message={error} />}

      <div className={`search-layout ${selectedEntity ? 'with-details' : ''}`}>
        <div>
          {!loading && !error && hasSearched && (
            <div>
              <h3>Search Results ({entities.length})</h3>

              {entities.length === 0 ? (
                <p>No matching entities found.</p>
              ) : (
                <div className="entity-results">
                  {entities.map((entity) => (
                    <button
                      type="button"
                      className={`entity-card ${
                        selectedEntity === entity.id ? 'selected' : ''
                      }`}
                      key={entity.id}
                      onClick={() => setSelectedEntity(entity.id)}
                    >
                      <strong className="entity-name">
                        {getEntityName(entity)}
                      </strong>

                      <span>Entity ID: {entity.id}</span>
                      <span>Type: {entity.entity_type}</span>
                    </button>
                  ))}
                </div>
              )}
            </div>
          )}
        </div>

        {selectedEntity && (
          <EntityDetails
            key={`${resultCaseId}-${selectedEntity}`}
            caseId={resultCaseId}
            entityId={selectedEntity}
            onClose={() => setSelectedEntity(null)}
          />
        )}
      </div>
    </div>
  )
}

export default EntitySearch

