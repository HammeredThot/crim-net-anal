import { useState } from 'react'
import LoadingSpinner from '../components/LoadingSpinner.jsx'
import ErrorMessage from '../components/ErrorMessage.jsx'
import EntityDetails from '../components/EntityDetails.jsx'
import { getEntities } from '../services/api.js'

const ENTITY_TYPES = {
  Person: { label: 'Person', color: '#2563eb', bg: '#eff6ff' },
  Organization: { label: 'Organization', color: '#7c3aed', bg: '#f5f3ff' },
  PhoneNumber: { label: 'Phone Number', color: '#0891b2', bg: '#ecfeff' },
  BankAccount: { label: 'Bank Account', color: '#059669', bg: '#ecfdf5' },
  Vehicle: { label: 'Vehicle', color: '#b45309', bg: '#fffbeb' },
  Location: { label: 'Location', color: '#64748b', bg: '#f1f5f9' }
}

function SearchIcon() {
  return (
    <svg width="18" height="18" viewBox="0 0 24 24"
      fill="none" stroke="currentColor" strokeWidth="1.7"
      strokeLinecap="round" aria-hidden="true">
      <circle cx="10.5" cy="10.5" r="6.5" />
      <path d="m16 16 5 5" />
    </svg>
  )
}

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
      const data = await getEntities(caseId, search.trim(), entityType)
      setEntities(data.entities)
      setResultCaseId(caseId)
    } catch (error) {
      setError(error.message)
    } finally {
      setLoading(false)
    }
  }

  function resetSearch() {
    setSearch('')
    setEntityType('')
    setEntities([])
    setSelectedEntity(null)
    setHasSearched(false)
    setError(null)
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
    <div className="entity-search-page">
      <div className="dashboard-heading">
        <span className="dashboard-eyebrow">ENTITY INTELLIGENCE</span>
        <h2 className="page-title">Search Entities</h2>
        <p className="page-description">
          Discover entities and examine their connections within a case.
        </p>
      </div>

      <section className="entity-filter-panel">
        <div className="register-heading">
          <div>
            <h3>Search Parameters</h3>
            <p>Specify a case and refine your search.</p>
          </div>
        </div>

        <form className="entity-filter-form" onSubmit={handleSearch}>
          <div className="form-group">
            <label htmlFor="case-select">Investigation Case</label>
            <select
              id="case-select"
              value={caseId}
              disabled={loading}
              required
              onChange={event => {
                setCaseId(event.target.value)
                setEntities([])
                setSelectedEntity(null)
                setHasSearched(false)
                setError(null)
              }}
            >
              <option value="">Select a case</option>

              {cases.map(item => (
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
              disabled={loading}
              onChange={event => setEntityType(event.target.value)}
            >
              <option value="">All Entity Types</option>

              {Object.entries(ENTITY_TYPES).map(([type, style]) => (
                <option key={type} value={type}>
                  {style.label}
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
              disabled={loading}
              onChange={event => setSearch(event.target.value)}
            />
          </div>

          <div className="entity-filter-actions">
            <button
              type="submit"
              className="primary-button entity-search-button"
              disabled={loading || !caseId}
            >
              <SearchIcon />
              {loading ? 'Searching...' : 'Search'}
            </button>

            <button
              type="button"
              className="entity-reset-button"
              disabled={loading}
              onClick={resetSearch}
            >
              Reset
            </button>
          </div>
        </form>
      </section>

      {loading && <LoadingSpinner message="Searching entities..." />}
      {error && <ErrorMessage message={error} />}

      {!loading && !error && (
        <div className={`search-layout ${selectedEntity ? 'with-details' : ''}`}>
          <section className="dashboard-register entity-results-panel">
            <div className="register-heading">
              <div>
                <h3>Search Results</h3>
                <p>
                  {hasSearched
                    ? `Results from ${resultCaseId}`
                    : 'Matching entities will appear here.'}
                </p>
              </div>

              {hasSearched && (
                <span className="register-count">
                  {entities.length} entities
                </span>
              )}
            </div>

            {!hasSearched ? (
              <div className="entity-empty-state">
                <div className="entity-empty-icon">
                  <SearchIcon />
                </div>
                <h3>Begin your investigation</h3>
                <p>
                  Select a case and search for entities.
                  Leave the query empty to browse all matching records.
                </p>
              </div>
            ) : entities.length === 0 ? (
              <div className="entity-empty-state">
                <div className="entity-empty-icon">
                  <SearchIcon />
                </div>
                <h3>No matching entities</h3>
                <p>Try a different query or entity type.</p>
              </div>
            ) : (
              <div className="register-table-wrapper">
                <table className="register-table entity-result-table">
                  <thead>
                    <tr>
                      <th>Entity Name</th>
                      <th>Entity ID</th>
                      <th>Classification</th>
                      <th>Action</th>
                    </tr>
                  </thead>

                  <tbody>
                    {entities.map(entity => {
                      const style = ENTITY_TYPES[entity.entity_type] || {
                        label: entity.entity_type,
                        color: '#64748b',
                        bg: '#f1f5f9'
                      }

                      const selected = selectedEntity === entity.id

                      return (
                        <tr
                          key={entity.id}
                          className={selected ? 'entity-row-selected' : ''}
                        >
                          <td>
                            <strong className="entity-table-name">
                              {getEntityName(entity)}
                            </strong>
                          </td>

                          <td>
                            <span className="entity-id-text">
                              {entity.id}
                            </span>
                          </td>

                          <td>
                            <span
                              className="entity-type-label"
                              style={{
                                color: style.color,
                                background: style.bg
                              }}
                            >
                              <span style={{ background: style.color }} />
                              {style.label}
                            </span>
                          </td>

                          <td>
                            <button
                              type="button"
                              className="register-action"
                              aria-pressed={selected}
                              onClick={() => setSelectedEntity(entity.id)}
                            >
                              {selected ? 'Selected' : 'View details'}
                            </button>
                          </td>
                        </tr>
                      )
                    })}
                  </tbody>
                </table>
              </div>
            )}
          </section>

          {selectedEntity && (
            <EntityDetails
              key={`${resultCaseId}-${selectedEntity}`}
              caseId={resultCaseId}
              entityId={selectedEntity}
              onClose={() => setSelectedEntity(null)}
            />
          )}
        </div>
      )}
    </div>
  )
}

export default EntitySearch
