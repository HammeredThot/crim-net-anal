function CaseCard({ caseId, nodes, relationships, onSelect }) {
  return (
    <button
      type="button"
      className="case-card"
      onClick={() => onSelect(caseId)}
    >
      <span className="case-card-label">INVESTIGATION CASE</span>

      <h3>{caseId}</h3>

      <div className="case-card-stats">
        <div>
          <span>Entities</span>
          <strong>{nodes}</strong>
        </div>

        <div>
          <span>Relationships</span>
          <strong>{relationships}</strong>
        </div>
      </div>

      <span className="case-card-link">View case →</span>
    </button>
  )
}

export default CaseCard