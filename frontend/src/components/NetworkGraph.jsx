import { useEffect, useRef } from 'react'
import cytoscape from 'cytoscape'

const iconPaths = {
  Person: '<circle cx="12" cy="7" r="4"/><path d="M4 22v-3a8 8 0 0 1 16 0v3"/>',
  Organization: '<rect x="4" y="2" width="16" height="20" rx="1"/><path d="M8 6h2m4 0h2M8 10h2m4 0h2M8 14h2m4 0h2M10 22v-4h4v4"/>',
  PhoneNumber: '<rect x="5" y="1" width="14" height="22" rx="3"/><path d="M10 4h4m-3 16h2"/>',
  BankAccount: '<path d="M2 8l10-6 10 6H2zm2 14h16M5 19h14M6 10v9m6-9v9m6-9v9"/>',
  Vehicle: '<path d="M3 11l3-7h12l3 7M3 11h18v9H3zM3 20v3m18-3v3M6 15h2m8 0h2"/>',
  Location: '<path d="M20 9c0 6-8 14-8 14S4 15 4 9a8 8 0 0 1 16 0z"/><circle cx="12" cy="9" r="3"/>'
}

function getEntityIcon(type) {
  const svg = `<svg xmlns="http://www.w3.org/2000/svg"
    width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="white"
    stroke-width="2" stroke-linecap="round"
    stroke-linejoin="round">${iconPaths[type] || ''}</svg>`

  return `data:image/svg+xml;charset=utf-8,${encodeURIComponent(svg)}`
}

const entityStyles = {
  Person: { color: '#2563eb', shape: 'ellipse' },
  Organization: { color: '#7c3aed', shape: 'rectangle' },
  PhoneNumber: { color: '#0891b2', shape: 'round-rectangle' },
  BankAccount: { color: '#059669', shape: 'diamond' },
  Vehicle: { color: '#d97706', shape: 'hexagon' },
  Location: { color: '#64748b', shape: 'triangle' }
}

const iconScales = {
  Person: 0.65,
  Organization: 0.65,
  PhoneNumber: 0.70,
  BankAccount: 0.48,
  Vehicle: 0.60,
  Location: 0.42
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
        displayLabel: edge.relationship_type
          .toLowerCase()
          .replaceAll('_', ' ')
          .replace(/^./, (char) => char.toUpperCase()),
        properties: edge.properties
      }
    }))

    const typeStyles = Object.entries(entityStyles).map(
      ([type, config]) => ({
        selector: `node[entityType = "${type}"]`,
        style: {
          'background-color': config.color,
          'shape': config.shape,
          'background-image': getEntityIcon(type),
          'background-image-opacity': 1,
          'background-image-containment': 'inside',
          'background-fit': 'none',
          'background-repeat': 'no-repeat',
          'background-clip': 'node',
          'background-position-x': '50%',
          'background-position-y': '50%',
          'background-offset-x': 0,
          'background-offset-y': 0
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
            'color': '#0f172a',
            'font-size': 11,
            'font-weight': 700,
            'text-halign': 'center',
            'text-outline-color': '#f8fafc',
            'text-outline-width': 1,
            'text-valign': 'bottom',
            'text-margin-y': 6,
            'text-max-width': '140px',
            'text-wrap': 'ellipsis',
            'width': 30,
            'height': 30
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
            'line-color': '#ca8a04',
            'target-arrow-color': '#ca8a04',
            'opacity': 1
          }
        },

        {
          selector: 'node:selected',
          style: {
            'border-width': 4,
            'border-color': '#ca8a04',
            'overlay-opacity': 0
          }
        },

        {
          selector: 'edge',
          style: {
            'width': 1.5,
            'line-color': '#94a3b8',
            'target-arrow-color': '#94a3b8',
            'target-arrow-shape': 'triangle',
            'curve-style': 'bezier',
            'control-point-step-size': 45,
            'label': 'data(displayLabel)',
            'font-weight': 400,
            'text-opacity': 0,
            'font-size': 7,
            'color': '#64748b',
            'text-rotation': 'autorotate',
            'text-background-color': '#e2e8f0',
            'text-background-shape': 'roundrectangle',
            'text-background-opacity': 0,
            'text-background-padding': '2px',
            'min-zoomed-font-size': 0
          }
        },

        {
          selector: 'node.community-node',
          style: {
            'border-width': 4,
            'border-color': '#db2777',
            'opacity': 1
          }
        },

        {
          selector: 'edge.community-edge',
          style: {
            'width': 3,
            'line-color': '#db2777',
            'target-arrow-color': '#db2777',
            'opacity': 1
          }
        },

        {
          selector: 'node.anomaly-node',
          style: {
            'border-width': 5,
            'border-color': '#ea580c',
            'opacity': 1
          }
        },

        {
          selector: 'edge.anomaly-edge',
          style: {
            'width': 4,
            'line-color': '#ea580c',
            'target-arrow-color': '#ea580c',
            'color': '#ea580c',
            'opacity': 1
          }
        },

        {
          selector: 'node.path-node',
          style: {
            'border-width': 4,
            'border-color': '#0284c7',
            'opacity': 1
          }
        },

        {
          selector: 'edge.path-edge',
          style: {
            'width': 4,
            'line-color': '#0284c7',
            'target-arrow-color': '#0284c7',
            'color': '#0284c7',
            'opacity': 1
          }
        }
      ],

      layout: {
        name: 'cose',
        animate: false,
        padding: 40,
        nodeDimensionsIncludeLabels: true,
        nodeRepulsion: () => 8500,
        idealEdgeLength: () => 90,
        edgeElasticity: () => 100,
        nodeOverlap: 20,
        componentSpacing: 75,
        numIter: 1500
      },

      minZoom: 0.1,
      maxZoom: 5
    })

    cyRef.current = cy

    function adaptLayoutToCanvas() {
      const nodes = cy.nodes()

      if (nodes.length < 2) return

      const bounds = nodes.boundingBox({
        includeLabels: false,
        includeOverlays: false
      })

      const availableWidth = Math.max(1, cy.width() - 100)
      const availableHeight = Math.max(1, cy.height() - 100)

      const targetRatio = availableWidth / availableHeight
      const currentRatio = bounds.w / Math.max(bounds.h, 1)

      const adjustment = Math.max(
        0.25,
        Math.min(4, targetRatio / currentRatio)
      )

      const scaleX = Math.sqrt(adjustment)
      const scaleY = 1 / scaleX

      const centerX = (bounds.x1 + bounds.x2) / 2
      const centerY = (bounds.y1 + bounds.y2) / 2

      nodes.positions((node) => {
        const position = node.position()

        return {
          x: centerX + (position.x - centerX) * scaleX,
          y: centerY + (position.y - centerY) * scaleY
        }
      })

      cy.fit(undefined, 40)
    }

    adaptLayoutToCanvas()

    function makeLayoutOrganic() {
      const nodes = cy.nodes().toArray()

      if (nodes.length < 2) return

      const zoom = Math.max(cy.zoom(), 0.01)
      const variation = 22 / zoom
      const minimumDistance = 28 / zoom

      const positions = nodes.map((node) => {
        const position = node.position()

        return {
          node,
          x: position.x + (Math.random() * 2 - 1) * variation,
          y: position.y + (Math.random() * 2 - 1) * variation
        }
      })

      // Resolve node collisions.
      for (let iteration = 0; iteration < 60; iteration++) {
        let collisions = 0

        for (let i = 0; i < positions.length; i++) {
          for (let j = i + 1; j < positions.length; j++) {
            const a = positions[i]
            const b = positions[j]

            let dx = b.x - a.x
            let dy = b.y - a.y
            let distance = Math.hypot(dx, dy)

            if (distance >= minimumDistance) continue

            collisions++

            if (distance < 0.001) {
              const angle = Math.random() * Math.PI * 2
              dx = Math.cos(angle)
              dy = Math.sin(angle)
              distance = 1
            }

            const push = (minimumDistance - distance) / 2
            const offsetX = dx / distance * push
            const offsetY = dy / distance * push

            a.x -= offsetX
            a.y -= offsetY
            b.x += offsetX
            b.y += offsetY
          }
        }

        if (collisions === 0) break
      }

      cy.batch(() => {
        positions.forEach(({ node, x, y }) => {
          node.position({ x, y })
        })
      })

      cy.fit(undefined, 40)
    }

    makeLayoutOrganic()

    let overviewZoom = Math.max(cy.zoom(), 0.01)
    let hoveredNode = null
    let hoveredEdge = null
    let animationFrame = null

    function updateGraphAppearance() {
      const zoom = Math.max(cy.zoom(), 0.01)
      const ratio = zoom / overviewZoom
      const detail = Math.max(0, Math.log2(ratio))

      const nodeSize = Math.min(64, 18 + detail * 14)
      const nodeFont = Math.min(22, 8 + detail * 4)
      const edgeFont = Math.min(16, 8 + Math.max(0, Math.log2(ratio / 2)) * 3)

      const showEdgeLabels = ratio >= 2.0

      const occupied = []

      cy.batch(() => {
        cy.nodes().forEach((node) => {
          const type = node.data('entityType')
          const scale = iconScales[type] || 0.60
          const iconSize = nodeSize * scale / zoom

          node.style({
            width: nodeSize / zoom,
            height: nodeSize / zoom,
            'background-image-opacity': 1,
            'background-width': iconSize,
            'background-height': iconSize,
            'background-offset-y':
              type === 'Location' ? nodeSize * 0.15 / zoom : 0,
            'font-size': nodeFont / zoom,
            'text-margin-y': 4 / zoom,
            'text-max-width': 140 / zoom,
            'text-outline-width': 1 / zoom,
            label: 'data(label)'
          })

          node.removeStyle('border-width')
        })

        cy.edges().forEach((edge) => {
          const emphasized =
            edge.hasClass('highlighted') ||
            edge.hasClass('path-edge') ||
            edge.hasClass('community-edge') ||
            edge.hasClass('anomaly-edge')

          const connectedToHover =
            hoveredNode &&
            (
              edge.source().id() === hoveredNode ||
              edge.target().id() === hoveredNode
            )

          const visibleLabel =
            showEdgeLabels &&
            (
              edge.id() === hoveredEdge ||
              connectedToHover ||
              emphasized ||
              !edge.hasClass('dimmed')
            )

          edge.style({
            width: (emphasized ? 2.5 : 0.9) / zoom,
            'font-size': edgeFont / zoom,
            'text-background-padding': 2 / zoom,
            'arrow-scale': 0.85 / Math.pow(zoom, 0.7),
            'text-opacity': visibleLabel ? 1 : 0,
            'text-background-opacity': visibleLabel ? 0.95 : 0
          })
        })

        const nodes = cy.nodes().toArray().sort((a, b) => {
          const priority = (node) =>
            node.id() === hoveredNode ? 5 :
            node.selected() ? 4 :
            node.hasClass('path-node') ||
            node.hasClass('community-node') ||
            node.hasClass('anomaly-node') ? 3 :
            node.hasClass('dimmed') ? 0 : 1

          return priority(b) - priority(a)
        })

        nodes.forEach((node) => {
          const position = node.renderedPosition()
          const label = String(node.data('label') || '')
          const priority =
            node.id() === hoveredNode ||
            node.selected() ||
            node.hasClass('path-node') ||
            node.hasClass('community-node') ||
            node.hasClass('anomaly-node')

          const width = Math.min(
            140,
            label.length * nodeFont * 0.58
          ) + 8

          const bounds = {
            left: position.x - width / 2,
            right: position.x + width / 2,
            top: position.y + nodeSize / 2 + 3,
            bottom: position.y + nodeSize / 2 + nodeFont + 9
          }

          const overlapsLabel = occupied.some((other) =>
            bounds.left < other.right &&
            bounds.right > other.left &&
            bounds.top < other.bottom &&
            bounds.bottom > other.top
          )

          const overlapsNode = nodes.some((other) => {
            if (other.id() === node.id()) return false

            const p = other.renderedPosition()
            const radius = nodeSize / 2 + 2

            return (
              bounds.left < p.x + radius &&
              bounds.right > p.x - radius &&
              bounds.top < p.y + radius &&
              bounds.bottom > p.y - radius
            )
          })

          if (
            !priority &&
            (
              overlapsLabel ||
              overlapsNode ||
              node.hasClass('dimmed')
            )
          ) {
            node.style('label', '')
          } else {
            occupied.push(bounds)
          }

          if (node.id() === hoveredNode) {
            node.style({
              'text-wrap': 'none',
              'z-index': 999
            })
          } else {
            node.removeStyle('text-wrap z-index')
          }
        })
      })
    }

    function scheduleAppearanceUpdate() {
      if (animationFrame !== null) return

      animationFrame = requestAnimationFrame(() => {
        animationFrame = null

        if (!cy.destroyed()) {
          updateGraphAppearance()
        }
      })
    }

    cy.on(
      'zoom pan resize position select unselect',
      scheduleAppearanceUpdate
    )

    cy.on('mouseover', 'node', (event) => {
      hoveredNode = event.target.id()
      scheduleAppearanceUpdate()
    })

    cy.on('mouseout', 'node', () => {
      hoveredNode = null
      scheduleAppearanceUpdate()
    })

    cy.on('mouseover', 'edge', (event) => {
      hoveredEdge = event.target.id()
      scheduleAppearanceUpdate()
    })

    cy.on('mouseout', 'edge', () => {
      hoveredEdge = null
      scheduleAppearanceUpdate()
    })

    cy.on('overviewfit', () => {
      overviewZoom = Math.max(cy.zoom(), 0.01)
      updateGraphAppearance()
    })

    updateGraphAppearance()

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
      if (animationFrame !== null) {
        cancelAnimationFrame(animationFrame)
      }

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
    const cy = cyRef.current

    if (!cy) return

    cy.stop()
    cy.edges().style({
      'text-opacity': 0,
      'text-background-opacity': 0
    })
    cy.fit(undefined, 40)
    cy.emit('overviewfit')
  }

  function resetLayout() {
    const cy = cyRef.current

    if (!cy) return

    cy.nodes().positions((node) =>
      originalPositions.current.get(node.id()) || node.position()
    )

    cy.stop()
    cy.edges().style({
      'text-opacity': 0,
      'text-background-opacity': 0
    })
    cy.fit(undefined, 40)
    cy.emit('overviewfit')
  }

  return (
    <div className="graph-workspace">
      <div className="graph-workspace-header">
        <div>
          <h3>Network Visualization</h3>
          <p>Interactive relationship graph</p>
        </div>
      </div>
      <div className="graph-toolbar">
        <button
          type="button"
          className="graph-control-button"
          onClick={() => zoomGraph(1.25)}
        >
          + Zoom In
        </button>

        <button
          type="button"
          className="graph-control-button"
          onClick={() => zoomGraph(0.8)}
        >
          - Zoom Out
        </button>

        <button
          type="button"
          className="graph-control-button"
          onClick={fitGraph}
        >
          Fit Graph
        </button>

        <button
          type="button"
          className="graph-control-button"
          onClick={resetLayout}
        >
          Reset Layout
        </button>
      </div>
      <div className="graph-legend">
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
              width: '26px',
              height: '26px',
              flexShrink: 0,
              display: 'inline-flex',
              alignItems: 'center',
              justifyContent: 'center',
              backgroundColor: config.color,
              borderRadius:
                config.shape === 'ellipse' ? '50%' :
                config.shape === 'round-rectangle' ? '5px' : '0',
              clipPath:
                config.shape === 'diamond'
                  ? 'polygon(50% 0, 100% 50%, 50% 100%, 0 50%)'
                  : config.shape === 'hexagon'
                  ? 'polygon(25% 0, 75% 0, 100% 50%, 75% 100%, 25% 100%, 0 50%)'
                  : config.shape === 'triangle'
                  ? 'polygon(50% 0, 100% 100%, 0 100%)'
                  : 'none'
            }}>
              <img
                src={getEntityIcon(type)}
                alt=""
                style={{
                  width: `${(iconScales[type] || 0.60) * 100}%`,
                  height: `${(iconScales[type] || 0.60) * 100}%`,
                  transform: type === 'Location'
                    ? 'translateY(4px)' : 'none'
                }}
              />
            </span>
            {type}
          </span>
        ))}
      </div>

      <div
        ref={containerRef}
        className="graph-canvas"
      />
      <div className="graph-footer">
        Scroll to explore. Hover to reveal labels. Drag to pan. Select an entity to inspect its connections.
      </div>
    </div>
  )
}








