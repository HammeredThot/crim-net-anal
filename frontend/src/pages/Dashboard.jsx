import CaseCard from '../components/CaseCard.jsx'

function Dashboard({ cases, loading, error, onSelectCase }) {
  const totalNodes = cases.reduce(
    (total, item) => total + item.node_count, 0
  )

  const totalRelationships = cases.reduce(
    (total, item) => total + item.relationship_count, 0
  )

  if (loading) {
    return <p>Loading dashboard...</p>
  }

  if (error) {
    return <p className="error-message">Error: {error}</p>
  }

  return (
    <div>
      <h2 className="page-title">Dashboard</h2>
      <p className="page-description">
        Overview of investigation cases and network data.
      </p>

      <div className="stats-grid">
        <div className="stat-card">
          <p>Total Cases</p>
          <h2>{cases.length}</h2>
        </div>

        <div className="stat-card">
          <p>Total Entities</p>
          <h2>{totalNodes}</h2>
        </div>

        <div className="stat-card">
          <p>Total Relationships</p>
          <h2>{totalRelationships}</h2>
        </div>

        <div className="stat-card">
          <p>Supported Entity Types</p>
          <h2>6</h2>
        </div>
      </div>

      <h3>Available Cases</h3>

      <div className="cases-grid">
        {cases.length === 0 ? (
          <p>No cases available.</p>
        ) : (
          cases.map((item) => (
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
  )
}

export default Dashboard