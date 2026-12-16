function MetricIcon({ type }) {
  const paths = {
    cases: <path d="M3 7V5a2 2 0 0 1 2-2h5l3 3h6a2 2 0 0 1 2 2v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2Z"/>,
    entities: <><circle cx="12" cy="7" r="4"/><path d="M4 21v-3a8 8 0 0 1 16 0v3"/></>,
    relationships: <><circle cx="5" cy="12" r="3"/><circle cx="19" cy="5" r="3"/><circle cx="19" cy="19" r="3"/><path d="m8 11 8-5M8 13l8 5"/></>,
    types: <><rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/></>
  }

  return (
    <svg width="20" height="20" viewBox="0 0 24 24"
      fill="none" stroke="currentColor" strokeWidth="1.6"
      strokeLinecap="round" strokeLinejoin="round"
      aria-hidden="true">
      {paths[type]}
    </svg>
  )
}

function Dashboard({ cases, loading, error, onSelectCase }) {
  const totalNodes = cases.reduce(
    (total, item) => total + item.node_count, 0
  )

  const totalRelationships = cases.reduce(
    (total, item) => total + item.relationship_count, 0
  )

  const format = value => value.toLocaleString('en-IN')

  const metrics = [
    {
      label: 'Investigation Cases',
      value: cases.length,
      description: 'Available case datasets',
      icon: 'cases'
    },
    {
      label: 'Total Entities',
      value: totalNodes,
      description: 'Entities across all cases',
      icon: 'entities'
    },
    {
      label: 'Total Relationships',
      value: totalRelationships,
      description: 'Recorded network connections',
      icon: 'relationships'
    },
    {
      label: 'Entity Types',
      value: 6,
      description: 'Supported classifications',
      icon: 'types'
    }
  ]

  if (loading) {
    return <p>Loading dashboard...</p>
  }

  if (error) {
    return <p className="error-message">Error: {error}</p>
  }

  return (
    <div className="dashboard-page">
      <div className="dashboard-heading">
        <span className="dashboard-eyebrow">INTELLIGENCE OVERVIEW</span>
        <h2 className="page-title">Dashboard</h2>
        <p className="page-description">
          Overview of investigation cases and network intelligence.
        </p>
      </div>

      <div className="dashboard-metrics">
        {metrics.map(metric => (
          <article className="dashboard-metric" key={metric.icon}>
            <div className="metric-top">
              <span>{metric.label}</span>
              <div className="metric-icon">
                <MetricIcon type={metric.icon} />
              </div>
            </div>
            <strong className="metric-value">
              {format(metric.value)}
            </strong>
            <span className="metric-description">
              {metric.description}
            </span>
          </article>
        ))}
      </div>

      <section className="dashboard-register">
        <div className="register-heading">
          <div>
            <h3>Investigation Register</h3>
            <p>Browse available case datasets.</p>
          </div>
          <span className="register-count">
            {cases.length} cases
          </span>
        </div>

        {cases.length === 0 ? (
          <div className="register-empty">
            No investigation cases available.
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
                {cases.map(item => (
                  <tr key={item.case_id}>
                    <td>
                      <div className="register-case">
                        <MetricIcon type="cases" />
                        <strong>{item.case_id}</strong>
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
      </section>

      <div className="dashboard-footnote">
        <span className="dashboard-info-icon" aria-hidden="true">i</span>
        <p>
          This workspace uses synthetic investigation data.
          Analytical results are intended for decision support only.
        </p>
      </div>
    </div>
  )
}

export default Dashboard
