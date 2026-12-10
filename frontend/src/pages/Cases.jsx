import { useState } from 'react'
import CaseCard from '../components/CaseCard.jsx'

function Cases({ cases, loading, error, onSelectCase }) {
  const [search, setSearch] = useState('')

  const filteredCases = cases.filter((item) =>
    item.case_id.toLowerCase().includes(search.toLowerCase())
  )

  return (
    <div>
      <h2 className="page-title">Investigation Cases</h2>

      <p className="page-description">
        Browse and manage available investigation cases.
      </p>

      <input
        className="search-input"
        type="text"
        placeholder="Search by case ID..."
        aria-label="Search by case ID"
        value={search}
        onChange={(event) => setSearch(event.target.value)}
      />

      {loading ? (
        <p>Loading cases...</p>
      ) : error ? (
        <p className="error-message">Error: {error}</p>
      ) : (
        <div>
          <h3>Cases ({filteredCases.length})</h3>

          <div className="cases-grid">
            {filteredCases.length === 0 ? (
              <p>No matching cases found.</p>
            ) : (
              filteredCases.map((item) => (
                <CaseCard
                  key={item.case_id}
                  caseId={item.case_id}
                  nodes={item.node_count}
                  relationships={item.relationship_count}
                  onSelect={onSelectCase}
                />
              ))
            )}
          </div>
        </div>
      )}
    </div>
  )
}

export default Cases