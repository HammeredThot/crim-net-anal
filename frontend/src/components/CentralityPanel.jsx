import { useState } from 'react'
import { getCentrality } from '../services/api'

function CentralityPanel({ caseId, onEntitySelect }) {
  const [metric, setMetric] = useState('degree')
  const [limit, setLimit] = useState(10)
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  async function handleAnalyze() {
    setLoading(true)
    setError('')
    setResult(null)

    try {
      const data = await getCentrality(caseId, metric, limit)
      setResult(data)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  function getEntityLabel(entity) {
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
    <section className="centrality-panel">
      <h3>Centrality Analysis</h3>

      <p>
        Rank entities by their connectivity or bridging role
        within the network.
      </p>

      <fieldset disabled={loading}>
        <label>
          Centrality metric
          <select
            value={metric}
            onChange={(event) => {
              setMetric(event.target.value)
              setResult(null)
              setError('')
            }}
          >
            <option value="degree">
              Degree centrality
            </option>
            <option value="betweenness">
              Betweenness centrality
            </option>
          </select>
        </label>

        <label>
          Number of results
          <select
            value={limit}
            onChange={(event) => {
              setLimit(Number(event.target.value))
              setResult(null)
              setError('')
            }}
          >
            <option value={5}>Top 5</option>
            <option value={10}>Top 10</option>
            <option value={20}>Top 20</option>
            <option value={50}>Top 50</option>
          </select>
        </label>

        <button type="button" onClick={handleAnalyze}>
          {loading ? 'Analyzing...' : 'Analyze Network'}
        </button>
      </fieldset>

      {error && <p role="alert">{error}</p>}

      {result && (
        <div>
          <p>
            Showing {result.returned_entities} of{' '}
            {result.total_entities} entities
          </p>

          <div style={{ overflowX: 'auto' }}>
            <table>
              <thead>
                <tr>
                  <th>Rank</th>
                  <th>Entity</th>
                  <th>Type</th>
                  <th>Connections</th>
                  <th>Degree</th>
                  <th>Betweenness</th>
                </tr>
              </thead>

              <tbody>
                {result.results.map((entity) => (
                  <tr key={entity.id}>
                    <td>{entity.rank}</td>

                    <td>
                      <button
                        type="button"
                        onClick={() => onEntitySelect(entity.id)}
                      >
                        {getEntityLabel(entity)}
                      </button>
                    </td>

                    <td>{entity.entity_type}</td>
                    <td>{entity.degree}</td>
                    <td>{entity.degree_centrality.toFixed(4)}</td>
                    <td>
                      {entity.betweenness_centrality.toFixed(4)}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <p>
            Centrality scores describe network structure.
            They do not indicate criminal involvement or guilt.
          </p>
        </div>
      )}
    </section>
  )
}

export default CentralityPanel
