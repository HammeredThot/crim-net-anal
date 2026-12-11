import { useState } from 'react'
import { getShortestPath } from '../services/api.js'

const inputStyle = {
  padding: '10px',
  backgroundColor: '#1e293b',
  color: '#e2e8f0',
  border: '1px solid #475569',
  borderRadius: '6px',
  width: '100%'
}

function getNodeLabel(node) {
  const properties = node.properties

  return properties.name ||
    properties.number ||
    properties.account_number ||
    properties.registration_number ||
    node.id
}

export default function PathFinder({
  caseId,
  nodes,
  onPathChange
}) {
  const [source, setSource] = useState('')
  const [target, setTarget] = useState('')
  const [directed, setDirected] = useState(false)
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)

  function clearPath() {
    setResult(null)
    setError(null)
    onPathChange(null)
  }

  async function handleFindPath(event) {
    event.preventDefault()

    if (!source || !target || loading) return

    clearPath()
    setLoading(true)

    try {
      const data = await getShortestPath(
        caseId,
        source,
        target,
        directed
      )

      setResult(data)
      onPathChange(data.found ? data : null)
    } catch (error) {
      setError(error.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div style={{
      padding: '16px',
      margin: '20px 0',
      backgroundColor: '#0f172a',
      border: '1px solid #334155',
      borderRadius: '8px'
    }}>
      <h3>Shortest Path Analysis</h3>

      <p>Find the shortest connection between two entities.</p>

      <form onSubmit={handleFindPath}>
        <fieldset disabled={loading} style={{
          border: 0,
          padding: 0,
          margin: 0
        }}>
          <div style={{
            display: 'grid',
            gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))',
            gap: '12px'
          }}>
            <div>
              <label htmlFor="path-source">Source entity</label>

              <select
                id="path-source"
                value={source}
                required
                style={inputStyle}
                onChange={(event) => {
                  setSource(event.target.value)
                  clearPath()
                }}
              >
                <option value="">Select source</option>

                {nodes.map((node) => (
                  <option key={node.id} value={node.id}>
                    {node.id} - {getNodeLabel(node)}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label htmlFor="path-target">Target entity</label>

              <select
                id="path-target"
                value={target}
                required
                style={inputStyle}
                onChange={(event) => {
                  setTarget(event.target.value)
                  clearPath()
                }}
              >
                <option value="">Select target</option>

                {nodes.map((node) => (
                  <option key={node.id} value={node.id}>
                    {node.id} - {getNodeLabel(node)}
                  </option>
                ))}
              </select>
            </div>
          </div>

          <label style={{
            display: 'block',
            margin: '16px 0'
          }}>
            <input
              type="checkbox"
              checked={directed}
              onChange={(event) => {
                setDirected(event.target.checked)
                clearPath()
              }}
            />
            {' '}Respect relationship direction
          </label>

          <button
            type="submit"
            disabled={!source || !target || loading}
          >
            {loading ? 'Finding path...' : 'Find Shortest Path'}
          </button>

          <button
            type="button"
            onClick={clearPath}
            style={{ marginLeft: '10px' }}
          >
            Clear Path
          </button>
        </fieldset>
      </form>

      {error && (
        <p style={{ color: '#f87171' }}>
          {error}
        </p>
      )}

      {result && (
        <div style={{ marginTop: '16px' }}>
          {result.found ? (
            <>
              <p>Path length: {result.path_length} hops</p>
              <p>Path: {result.nodes.join(' -> ')}</p>
              <p>Relationships: {result.edges.length}</p>
            </>
          ) : (
            <p>No connecting path found.</p>
          )}
        </div>
      )}
    </div>
  )
}
