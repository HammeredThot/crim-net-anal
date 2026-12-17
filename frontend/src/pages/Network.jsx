import { useState, useEffect, useMemo, useCallback } from 'react'
import NetworkGraph from '../components/NetworkGraph.jsx'
import PathFinder from '../components/PathFinder.jsx'
import CentralityPanel from '../components/CentralityPanel.jsx'
import CommunityPanel from '../components/CommunityPanel.jsx'
import AnomalyPanel from '../components/AnomalyPanel.jsx'
import FinancialPanel from '../components/FinancialPanel.jsx'
import FinancialChains from '../components/FinancialChains.jsx'
import TimelinePanel from '../components/TimelinePanel.jsx'
import EntityDetails from '../components/EntityDetails.jsx'
import LoadingSpinner from '../components/LoadingSpinner.jsx'
import ErrorMessage from '../components/ErrorMessage.jsx'
import { getGraph } from '../services/api.js'

const relationshipTypes = [
  'CALLED',
  'TRANSFERRED',
  'MET',
  'OWNS',
  'WORKS_FOR',
  'TRAVELED_TO',
  'LOCATED_AT',
  'ASSOCIATED_WITH'
]


function getTimelineGraph(graph, events) {
  if (events === null) {
    return graph
  }

  const eventIds = new Set(events.map((event) => event.id))

  const edges = graph.edges.filter(
    (edge) => eventIds.has(edge.id)
  )

  const connectedIds = new Set()

  for (const edge of edges) {
    connectedIds.add(edge.source)
    connectedIds.add(edge.target)
  }

  const nodes = graph.nodes.filter(
    (node) => connectedIds.has(node.id)
  )

  return {
    ...graph,
    nodes,
    edges,
    total_nodes: nodes.length,
    total_edges: edges.length
  }
}

export default function Network({ cases, initialCaseId }) {
  const [caseId, setCaseId] = useState(
    cases.some((item) => item.case_id === initialCaseId)
      ? initialCaseId
      : cases[0]?.case_id || ''
  )
  const [graph, setGraph] = useState(null)
  const [pathResult, setPathResult] = useState(null)
  const [communityNodeIds, setCommunityNodeIds] = useState([])
  const [selectedAnomaly, setSelectedAnomaly] = useState(null)
  const [timelineEvents, setTimelineEvents] = useState(null)
  const [search, setSearch] = useState('')
  const [relationshipType, setRelationshipType] = useState('')
  const [selectedEntityId, setSelectedEntityId] = useState(null)
  const [loading, setLoading] = useState(Boolean(caseId))
  const [error, setError] = useState(null)
  const [retry, setRetry] = useState(0)

  useEffect(() => {
    if (!caseId) return

    let ignore = false

    getGraph(caseId, relationshipType)
      .then((data) => {
        if (!ignore) setGraph(data)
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
  }, [caseId, relationshipType, retry])

  function handleCaseChange(event) {
    setTimelineEvents(null)
    setSelectedAnomaly(null)
    setCommunityNodeIds([])
    setPathResult(null)
    setSearch('')
    setSelectedEntityId(null)
    setGraph(null)
    setError(null)
    setLoading(true)
    setCaseId(event.target.value)
  }

  function handleRelationshipChange(event) {
    setTimelineEvents(null)
    setSelectedAnomaly(null)
    setCommunityNodeIds([])
    setPathResult(null)
    setSearch('')
    setSelectedEntityId(null)
    setGraph(null)
    setError(null)
    setLoading(true)
    setRelationshipType(event.target.value)
  }

  function handleRetry() {
    setError(null)
    setLoading(true)
    setRetry((value) => value + 1)
  }

  const handleNodeSelect = useCallback((entityId) => {
    if (entityId) setPathResult(null)
    setSelectedAnomaly(null)
    setCommunityNodeIds([])
    setSelectedEntityId(entityId)
  }, [])

  const visibleGraph = useMemo(
    () => graph ? getTimelineGraph(graph, timelineEvents) : null,
    [graph, timelineEvents]
  )

  const timelineActive = timelineEvents !== null

  const searchResults = search.trim() && visibleGraph
    ? visibleGraph.nodes.filter((node) => {
        const query = search.trim().toLowerCase()

        return [
          node.id,
          node.properties.name,
          node.properties.number,
          node.properties.account_number,
          node.properties.registration_number
        ].some((value) =>
          String(value ?? '').toLowerCase().includes(query)
        )
      })
    : []

  return (
    <section className="network-page">
      <div className="dashboard-heading">
        <span className="dashboard-eyebrow">NETWORK INTELLIGENCE</span>
        <h2 className="page-title">Network Graph</h2>
        <p className="page-description">
          Explore entities and relationships within an investigation case.
        </p>
      </div>

      {cases.length === 0 ? (
        <p>No investigation cases available. Upload a dataset first.</p>
      ) : (
        <>
          <div className="network-filter-bar">
          <div className="network-filter-group">
            <label htmlFor="network-case">Investigation Case</label>

            <select
              id="network-case"
              value={caseId}
              onChange={handleCaseChange}
              style={{
                padding: '10px',
                backgroundColor: '#ffffff',
                color: '#334155',
                border: '1px solid #dce2ea',
                borderRadius: '6px'
              }}
            >
              {cases.map((item) => (
                <option key={item.case_id} value={item.case_id}>
                  {item.case_id}
                </option>
              ))}
            </select>
          </div>

          <div className="network-filter-group">
            <label htmlFor="relationship-filter">
              Relationship Type
            </label>

            <select
              id="relationship-filter"
              value={relationshipType}
              onChange={handleRelationshipChange}
              style={{
                marginLeft: 0,
                padding: '10px',
                backgroundColor: '#ffffff',
                color: '#334155',
                border: '1px solid #dce2ea',
                borderRadius: '6px'
              }}
            >
              <option value="">All relationships</option>

              {relationshipTypes.map((type) => (
                <option key={type} value={type}>
                  {type}
                </option>
              ))}
            </select>
          </div>

          </div>

          {loading && (
            <LoadingSpinner message="Loading network graph..." />
          )}

          {error && (
            <ErrorMessage message={error} onRetry={handleRetry} />
          )}

          {!loading && !error && graph && (
            <>
              <div className="network-counts">
                <div>
                  <span className="network-count-dot" />
                  <strong>{visibleGraph.total_nodes}</strong> Entities
                </div>
                <div>
                  <span className="network-count-dot relationship-dot" />
                  <strong>{visibleGraph.total_edges}</strong> Relationships
                </div>
                {timelineActive && (
                  <span className="network-filter-status">
                    Timeline filter active
                  </span>
                )}
              </div>

              <div className="network-search-group">
                <label htmlFor="graph-search">Find entity</label>

                <input
                  id="graph-search"
                  type="search"
                  placeholder="Search by name, ID, phone or account..."
                  value={search}
                  onChange={(event) => setSearch(event.target.value)}
                  style={{
                    display: 'block',
                    width: '100%',
                    maxWidth: '100%',
                    padding: '12px',
                    marginTop: '8px',
                    backgroundColor: '#ffffff',
                    color: '#334155',
                    border: '1px solid #dce2ea',
                    borderRadius: '6px'
                  }}
                />

                {search.trim() && (
                  <div style={{
                    maxHeight: '240px',
                    overflowY: 'auto',
                    maxWidth: '100%',
                    marginTop: '8px'
                  }}>
                    <p>{searchResults.length} matching entities</p>

                    {searchResults.map((node) => (
                      <button
                        key={node.id}
                        type="button"
                        onClick={() => {
                          setSelectedAnomaly(null)
                          setCommunityNodeIds([])
                          setPathResult(null)
                          setSelectedEntityId(node.id)
                          setSearch('')
                        }}
                        style={{
                          display: 'block',
                          width: '100%',
                          textAlign: 'left',
                          padding: '10px',
                          marginBottom: '4px',
                          backgroundColor: '#ffffff',
                          color: '#334155',
                          border: '1px solid #dce2ea',
                          borderRadius: '6px',
                          cursor: 'pointer'
                        }}
                      >
                        {node.properties.name ||
                          node.properties.number ||
                          node.properties.account_number ||
                          node.properties.registration_number ||
                          node.id}
                        {' | '}
                        {node.id}
                        {' | '}
                        {node.entity_type}
                      </button>
                    ))}
                  </div>
                )}
              </div>


              <div className="network-visualization">
              {visibleGraph.nodes.length > 0 ? (
                <div style={{
                  display: 'flex',
                  flexWrap: 'wrap',
                  gap: '20px',
                  alignItems: 'flex-start'
                }}>
                  <div style={{
                    flex: '1 1 500px',
                    minWidth: 0
                  }}>
                    <NetworkGraph
                      key={caseId}
                      graph={visibleGraph}
                      pathResult={pathResult}
                      selectedAnomaly={selectedAnomaly}
                      communityNodeIds={communityNodeIds}
                      selectedEntityId={selectedEntityId}
                      onNodeSelect={handleNodeSelect}
                    />
                  </div>

                  {selectedEntityId && (
                    <div style={{
                      flex: '0 1 340px',
                      maxWidth: '100%',
                      maxHeight: '700px',
                      overflowY: 'auto'
                    }}>
                      <EntityDetails
                        key={`${caseId}-${selectedEntityId}`}
                        caseId={caseId}
                        entityId={selectedEntityId}
                        onClose={() => setSelectedEntityId(null)}
                      />
                    </div>
                  )}
                </div>
              ) : (
                <p>
                  {timelineActive
                    ? 'No relationships match the applied timeline and graph filters.'
                    : 'No entities available in this case.'}
                </p>
              )}
              </div>

              <section className="network-analysis-section">
                <div className="network-analysis-heading">
                  <h3>Analytical Tools</h3>
                  <p>Investigate patterns, connections and network behaviour.</p>
                </div>
              {!relationshipType && !timelineActive ? (
                <PathFinder
                  key={caseId}
                  caseId={caseId}
                  nodes={graph.nodes}
                  onPathChange={(result) => {
                    setSelectedAnomaly(null)
                    setCommunityNodeIds([])
                    if (result?.found) setSelectedEntityId(null)
                    setPathResult(result)
                  }}
                />
              ) : (
                <p>
                  Reset the timeline and select All relationships to use shortest path analysis.
                </p>
              )}

              {!relationshipType && !timelineActive && (
                <CentralityPanel
                  key={caseId}
                  caseId={caseId}
                  onEntitySelect={(entityId) => {
                    setPathResult(null)
                    setSelectedAnomaly(null)
                    setCommunityNodeIds([])
                    setSelectedEntityId(entityId)
                  }}
                />
              )}

              {!relationshipType && !timelineActive && (
                <CommunityPanel
                  key={`community-${caseId}`}
                  caseId={caseId}
                  communityNodeIds={communityNodeIds}
                  onCommunitySelect={(nodeIds) => {
                    setPathResult(null)
                    setSelectedEntityId(null)
                    setSelectedAnomaly(null)
                    setCommunityNodeIds(nodeIds)
                  }}
                />
              )}

              {!relationshipType && !timelineActive && (
                <AnomalyPanel
                  key={`anomaly-${caseId}`}
                  caseId={caseId}
                  selectedAnomaly={selectedAnomaly}
                  onAnomalySelect={(anomaly) => {
                    if (anomaly) {
                      setPathResult(null)
                      setCommunityNodeIds([])
                      setSelectedEntityId(null)
                    }

                    setSelectedAnomaly(anomaly)
                  }}
                />
              )}

              {!timelineActive && (!relationshipType || relationshipType === 'TRANSFERRED') && (
                <>
                  <FinancialPanel
                    key={`financial-${caseId}`}
                    caseId={caseId}
                  />

                  <FinancialChains
                    key={`chains-${caseId}`}
                    caseId={caseId}
                    nodes={graph.nodes}
                    onChainSelect={(result) => {
                      setSelectedAnomaly(null)
                      setCommunityNodeIds([])
                      if (result?.found) setSelectedEntityId(null)
                      setPathResult(result)
                    }}
                  />
                </>
              )}

              <TimelinePanel
                key={`timeline-${caseId}-${relationshipType}`}
                caseId={caseId}
                onTimelineApply={(events) => {
                  setTimelineEvents(events)
                  setSelectedAnomaly(null)
                  setCommunityNodeIds([])
                  setSearch('')
                  setPathResult(null)
                  setSelectedEntityId(null)
                }}
              />

              {timelineEvents !== null && (
                <p>
                  Timeline filter active.
                  Only matching relationships are displayed. Other analytical tools are unavailable until the timeline is reset.
                </p>
              )}

              </section>

            </>
          )}
        </>
      )}
    </section>
  )
}










