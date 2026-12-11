import { useEffect, useRef } from 'react'
import cytoscape from 'cytoscape'

const entityStyles = {
  Person: { color: '#3b82f6', shape: 'ellipse' },
  Organization: { color: '#14b8a6', shape: 'rectangle' },
  PhoneNumber: { color: '#a855f7', shape: 'round-rectangle' },
  BankAccount: { color: '#22c55e', shape: 'diamond' },
  Vehicle: { color: '#f97316', shape: 'hexagon' },
  Location: { color: '#ef4444', shape: 'triangle' }
}

function getNodeLabel(node) {
  const properties = node.properties

  return (
    properties.name ||
    properties.number ||
    properties.account_number ||
    properties.registration_number ||
    node.id
  )
}

export default function NetworkGraph({
  graph,
  onNodeSelect,
  selectedEntityId,
  pathResult,
  communityNodeIds = [],
  selectedAnomaly = null
}) {
  const containerRef = useRef(null)
  const cyRef = useRef(null)
  const originalPositions = useRef(new Map())

  useEffect(() => {
    if (!graph || !containerRef.current) return

    const nodes = graph.nodes.map((node) => ({
      data: {
        id: node.id,
        label: getNodeLabel(node),
        entityType: node.entity_type,
        properties: node.properties
      }
    }))

    const edges = graph.edges.map((edge) => ({
      data: {
        id: `edge-${edge.id}`,
        source: edge.source,
        target: edge.target,
        relationshipType: edge.relationship_type,
        properties: edge.properties
      }
    }))

    const typeStyles = Object.entries(entityStyles).map(
      ([type, config]) => ({
        selector: `node[entityType = "${type}"]`,
        style: {
          'background-color': config.color,
          'shape': config.shape
        }
      })
    )

    const cy = cytoscape({
      container: containerRef.current,

      elements: [...nodes, ...edges],

      style: [
        {
          selector: 'node',
          style: {
            'background-color': '#64748b',
            'label': 'data(label)',
            'color': '#e2e8f0',
            'font-size': 10,
            'text-valign': 'bottom',
            'text-margin-y': 6,
            'text-max-width': '100px',
            'text-wrap': 'ellipsis',
            'width': 32,
            'height': 32
          }
        },

        ...typeStyles,

        {
          selector: '.dimmed',
          style: {
            'opacity': 0.12
          }
        },

        {
          selector: 'edge.highlighted',
          style: {
            'width': 3,
            'line-color': '#facc15',
            'target-arrow-color': '#facc15',
            'opacity': 1
          }
        },

        {
          selector: 'node:selected',
          style: {
            'border-width': 4,
            'border-color': '#facc15',
            'overlay-opacity': 0
          }
        },

        {
          selector: 'edge',
          style: {
            'width': 1.5,
            'line-color': '#64748b',
            'target-arrow-color': '#64748b',
            'target-arrow-shape': 'triangle',
            'curve-style': 'bezier',
            'label': 'data(relationshipType)',
            'font-size': 7,
            'color': '#94a3b8',
            'text-rotation': 'autorotate',
            'text-background-color': '#0f172a',
            'text-background-opacity': 0.8,
            'text-background-padding': '2px',
            'min-zoomed-font-size': 7
          }
        },

        {
          selector: 'node.community-node',
          style: {
            'border-width': 4,
            'border-color': '#f472b6',
            'opacity': 1
          }
        },

        {
          selector: 'edge.community-edge',
          style: {
            'width': 3,
            'line-color': '#f472b6',
            'target-arrow-color': '#f472b6',
            'opacity': 1
          }
        },

        {
          selector: 'node.anomaly-node',
          style: {
            'border-width': 5,
            'border-color': '#fb923c',
            'opacity': 1
          }
        },

        {
          selector: 'edge.anomaly-edge',
          style: {
            'width': 4,
            'line-color': '#fb923c',
            'target-arrow-color': '#fb923c',
            'color': '#fb923c',
            'opacity': 1
          }
        },

        {
          selector: 'node.path-node',
          style: {
            'border-width': 4,
            'border-color': '#22d3ee',
            'opacity': 1
          }
        },

        {
          selector: 'edge.path-edge',
          style: {
            'width': 4,
            'line-color': '#22d3ee',
            'target-arrow-color': '#22d3ee',
            'color': '#22d3ee',
            'opacity': 1
          }
        }
      ],

      layout: {
        name: 'cose',
        animate: false,
        padding: 40
      },

      minZoom: 0.1,
      maxZoom: 5
    })

    cyRef.current = cy

    originalPositions.current = new Map(
      cy.nodes().map((node) => [
        node.id(),
        { ...node.position() }
      ])
    )

    cy.on('tap', 'node', (event) => {
      onNodeSelect(event.target.id())
    })

    cy.on('tap', (event) => {
      if (event.target === cy) {
        onNodeSelect(null)
      }
    })

    return () => {
      cy.destroy()
      cyRef.current = null
    }
  }, [graph, onNodeSelect])

  useEffect(() => {
    const cy = cyRef.current

    if (!cy) return

    cy.nodes().unselect()
    cy.elements().removeClass(
      'dimmed highlighted path-node path-edge community-node community-edge anomaly-node anomaly-edge'
    )

    if (pathResult?.found) {
      const nodeIds = new Set(pathResult.nodes)

      const edgeIds = new Set(
        pathResult.edges.map((edge) => `edge-${edge.id}`)
      )

      const pathNodes = cy.nodes().filter(
        (node) => nodeIds.has(node.id())
      )

      const pathEdges = cy.edges().filter(
        (edge) => edgeIds.has(edge.id())
      )

      const pathElements = pathNodes.union(pathEdges)

      cy.elements()
        .difference(pathElements)
        .addClass('dimmed')

      pathNodes.addClass('path-node')
      pathEdges.addClass('path-edge')

      if (pathElements.length > 0) {
        cy.fit(pathElements, 80)
      }

      return
    }

    if (communityNodeIds.length > 0) {
      const memberIds = new Set(communityNodeIds)

      const communityNodes = cy.nodes().filter(
        (node) => memberIds.has(node.id())
      )

      const communityEdges = cy.edges().filter(
        (edge) =>
          memberIds.has(edge.source().id()) &&
          memberIds.has(edge.target().id())
      )

      const communityElements =
        communityNodes.union(communityEdges)

      cy.elements()
        .difference(communityElements)
        .addClass('dimmed')

      communityNodes.addClass('community-node')
      communityEdges.addClass('community-edge')

      if (communityElements.length > 0) {
        cy.fit(communityElements, 80)
      }

      return
    }

    if (selectedAnomaly) {
      let anomalyNodes
      let anomalyEdges = cy.collection()

      if (selectedAnomaly.anomaly_type === 'transaction_amount') {
        anomalyEdges = cy.getElementById(
          `edge-${selectedAnomaly.id}`
        )

        anomalyNodes = anomalyEdges.connectedNodes()
      } else {
        anomalyNodes = cy.getElementById(
          selectedAnomaly.id
        )
      }

      const anomalyElements =
        anomalyNodes.union(anomalyEdges)

      if (anomalyElements.length > 0) {
        cy.elements()
          .difference(anomalyElements)
          .addClass('dimmed')

        anomalyNodes.addClass('anomaly-node')
        anomalyEdges.addClass('anomaly-edge')

        cy.fit(anomalyElements, 100)
      }

      return
    }

    if (selectedEntityId) {
      const node = cy.getElementById(selectedEntityId)

      if (node.length > 0) {
        node.select()

        const neighborhood = node.closedNeighborhood()

        cy.elements()
          .difference(neighborhood)
          .addClass('dimmed')

        node.connectedEdges().addClass('highlighted')

        cy.animate({
          center: { eles: node },
          zoom: Math.max(cy.zoom(), 1.5),
          duration: 400
        })
      }
    }
  }, [selectedEntityId, graph, pathResult, communityNodeIds, selectedAnomaly, onNodeSelect])

  function zoomGraph(factor) {
    const cy = cyRef.current

    if (!cy) return

    cy.zoom({
      level: cy.zoom() * factor,
      renderedPosition: {
        x: cy.width() / 2,
        y: cy.height() / 2
      }
    })
  }

  function fitGraph() {
    cyRef.current?.fit(undefined, 40)
  }

  function resetLayout() {
    const cy = cyRef.current

    if (!cy) return

    cy.nodes().positions((node) =>
      originalPositions.current.get(node.id()) || node.position()
    )

    cy.fit(undefined, 40)
  }

  return (
    <>
      <div style={{
        display: 'flex',
        flexWrap: 'wrap',
        gap: '8px',
        margin: '16px 0'
      }}>
        <button
          type="button"
          className="primary-button"
          onClick={() => zoomGraph(1.25)}
        >
          + Zoom In
        </button>

        <button
          type="button"
          className="primary-button"
          onClick={() => zoomGraph(0.8)}
        >
          - Zoom Out
        </button>

        <button
          type="button"
          className="primary-button"
          onClick={fitGraph}
        >
          Fit Graph
        </button>

        <button
          type="button"
          className="primary-button"
          onClick={resetLayout}
        >
          Reset Layout
        </button>
      </div>
      <div style={{
        display: 'flex',
        flexWrap: 'wrap',
        gap: '16px',
        margin: '16px 0'
      }}>
        {Object.entries(entityStyles).map(([type, config]) => (
          <span
            key={type}
            style={{
              display: 'flex',
              alignItems: 'center',
              gap: '6px',
              fontSize: '13px'
            }}
          >
            <span style={{
              width: '12px',
              height: '12px',
              borderRadius: '50%',
              backgroundColor: config.color
            }} />
            {type}
          </span>
        ))}
      </div>

      <div
        ref={containerRef}
        style={{
          width: '100%',
          height: '600px',
          backgroundColor: '#0f172a',
          borderRadius: '12px'
        }}
      />
    </>
  )
}








