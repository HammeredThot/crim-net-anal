import { useState } from 'react'

function Cases({ cases, loading, error, onSelectCase }) {
  const [search, setSearch] = useState('')
  const [sortBy, setSortBy] = useState('id')

  const filteredCases = cases
    .filter(item =>
      item.case_id.toLowerCase().includes(search.trim().toLowerCase())
    )
    .sort((a, b) => {
      if (sortBy === 'entities') {
        return b.node_count - a.node_count
      }

      if (sortBy === 'relationships') {
        return b.relationship_count - a.relationship_count
      }

      if (sortBy === 'id-desc') {
        return b.case_id.localeCompare(a.case_id, undefined, { numeric: true })
      }

      return a.case_id.localeCompare(b.case_id, undefined, { numeric: true })
    })

  const format = value => value.toLocaleString('en-IN')

  return (
    <div className="cases-page">
      <div className="dashboard-heading">
        <span className="dashboard-eyebrow">CASE MANAGEMENT</span>

        <h2 className="page-title">Investigation Cases</h2>

        <p className="page-description">
          Browse and explore available investigation case datasets.
        </p>
      </div>

      <section className="dashboard-register">
        <div className="register-heading">
          <div>
            <h3>All Cases</h3>
            <p>Search and select a case to begin your investigation.</p>
          </div>

          <span className="register-count">
            {cases.length} total cases
          </span>
        </div>

        <div className="cases-toolbar">
          <div className="cases-search">
            <svg
              width="18"
              height="18"
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              strokeWidth="1.7"
              strokeLinecap="round"
              aria-hidden="true"
            >
              <circle cx="10.5" cy="10.5" r="6.5" />
              <path d="m16 16 5 5" />
            </svg>

            <input
              type="text"
              placeholder="Search by case ID..."
              aria-label="Search by case ID"
              value={search}
              onChange={event => setSearch(event.target.value)}
            />

            {search && (
              <button
                type="button"
                className="cases-clear"
                aria-label="Clear search"
                onClick={() => setSearch('')}
              >
                &times;
              </button>
            )}
          </div>

          <div className="cases-sort">
            <label htmlFor="case-sort">Sort by</label>

            <select
              id="case-sort"
              value={sortBy}
              onChange={event => setSortBy(event.target.value)}
            >
              <option value="id">Case ID: Ascending</option>
              <option value="id-desc">Case ID: Descending</option>
              <option value="entities">Most entities</option>
              <option value="relationships">Most relationships</option>
            </select>
          </div>
        </div>

        {loading ? (
          <div className="register-empty">Loading cases...</div>
        ) : error ? (
          <p className="error-message">Error: {error}</p>
        ) : filteredCases.length === 0 ? (
          <div className="register-empty">
            <h3>No cases found</h3>
            <p>
              {search
                ? 'Try searching with a different case ID.'
                : 'No investigation cases are available.'}
            </p>
          </div>
        ) : (
          <div className="register-table-wrapper">
            <table className="register-table">
              <thead>
                <tr>
                  <th>Case ID</th>
                  <th>Entities</th>
                  <th>Relationships</th>
                  <th>Total Records</th>
                  <th>Action</th>
                </tr>
              </thead>

              <tbody>
                {filteredCases.map(item => (
                  <tr key={item.case_id}>
                    <td>
                      <div className="register-case">
                        <div className="case-folder-icon">
                          <svg
                            width="20"
                            height="20"
                            viewBox="0 0 24 24"
                            fill="none"
                            stroke="currentColor"
                            strokeWidth="1.6"
                            strokeLinecap="round"
                            strokeLinejoin="round"
                            aria-hidden="true"
                          >
                            <path d="M3 7V5a2 2 0 0 1 2-2h5l3 3h6a2 2 0 0 1 2 2v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2Z" />
                          </svg>
                        </div>

                        <div>
                          <strong>{item.case_id}</strong>
                          <span className="case-table-caption">
                            Investigation dataset
                          </span>
                        </div>
                      </div>
                    </td>

                    <td>{format(item.node_count)}</td>

                    <td>{format(item.relationship_count)}</td>

                    <td>
                      {format(item.node_count + item.relationship_count)}
                    </td>

                    <td>
                      <button
                        type="button"
                        className="register-action"
                        onClick={() => onSelectCase(item.case_id)}
                      >
                        Open case <span aria-hidden="true">&rarr;</span>
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}

        {!loading && !error && (
          <div className="cases-table-footer" aria-live="polite">
            Showing {filteredCases.length} of {cases.length} cases
          </div>
        )}
      </section>
    </div>
  )
}

export default Cases
