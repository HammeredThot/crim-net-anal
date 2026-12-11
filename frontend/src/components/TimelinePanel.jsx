import { useState } from 'react'
import { getTimeline } from '../services/api.js'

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

export default function TimelinePanel({
  caseId,
  onTimelineApply
}) {
  const [startDate, setStartDate] = useState('')
  const [endDate, setEndDate] = useState('')
  const [relationshipType, setRelationshipType] = useState('')
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [selectedEvent, setSelectedEvent] = useState(null)

  async function handleLoadTimeline() {
    setError('')
    setResult(null)
    setSelectedEvent(null)

    if (startDate && endDate && startDate > endDate) {
      setError('Start date cannot exceed end date.')
      return
    }

    setLoading(true)

    try {
      const data = await getTimeline(caseId, {
        start_date: startDate,
        end_date: endDate,
        relationship_type: relationshipType
      })

      setResult(data)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  function handleClear() {
    onTimelineApply(null)
    setStartDate('')
    setEndDate('')
    setRelationshipType('')
    setResult(null)
    setSelectedEvent(null)
    setError('')
  }

  return (
    <section className="timeline-panel">
      <h3>Timeline Analysis</h3>

      <p>
        Explore chronological events and relationships active
        during a selected period.
      </p>

      <fieldset disabled={loading}>
        <label>
          Start date:
          <input
            type="date"
            value={startDate}
            onChange={(e) => setStartDate(e.target.value)}
          />
        </label>

        <label>
          End date:
          <input
            type="date"
            value={endDate}
            onChange={(e) => setEndDate(e.target.value)}
          />
        </label>

        <label>
          Relationship type:
          <select
            value={relationshipType}
            onChange={(e) => setRelationshipType(e.target.value)}
          >
            <option value="">All relationships</option>

            {relationshipTypes.map((type) => (
              <option key={type} value={type}>
                {type}
              </option>
            ))}
          </select>
        </label>

        <button type="button" onClick={handleLoadTimeline}>
          {loading ? 'Loading...' : 'Load Timeline'}
        </button>

        <button type="button" onClick={handleClear}>
          Clear
        </button>
      </fieldset>

      {error && <p role="alert">{error}</p>}

      {result && (
        <>
          <h4>
            Showing {result.returned_events} of {result.total_events} events
          </h4>

          <button
            type="button"
            onClick={() => onTimelineApply(result.events)}
          >
            Apply to Graph
          </button>

          <button
            type="button"
            onClick={() => onTimelineApply(null)}
          >
            Reset Graph
          </button>

          {result.events.length === 0 ? (
            <p>No matching events found.</p>
          ) : (
            <div style={{ overflow: 'auto', maxHeight: '400px' }}>
              <table>
                <thead>
                  <tr>
                    <th>ID</th>
                    <th>Relationship</th>
                    <th>Source</th>
                    <th>Target</th>
                    <th>Event type</th>
                    <th>Start</th>
                    <th>End</th>
                  </tr>
                </thead>

                <tbody>
                  {result.events.map((event) => (
                    <tr key={event.id}>
                      <td>
                        <button
                          type="button"
                          onClick={() => setSelectedEvent(event)}
                        >
                          {event.id}
                        </button>
                      </td>
                      <td>{event.relationship_type}</td>
                      <td>{event.source}</td>
                      <td>{event.target}</td>
                      <td>{event.event_type}</td>
                      <td>{event.start}</td>
                      <td>
                        {event.event_type === 'point'
                          ? '-'
                          : event.end || 'Open-ended'}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </>
      )}

      {selectedEvent && (
        <div className="timeline-event-details">
          <h4>Event Details: {selectedEvent.id}</h4>

          <p>
            {selectedEvent.source}
            {' - '}
            {selectedEvent.relationship_type}
            {' - '}
            {selectedEvent.target}
          </p>

          <dl>
            {Object.entries(selectedEvent.properties).map(
              ([key, value]) => (
                <div key={key}>
                  <dt>{key}</dt>
                  <dd>
                    {value === null
                      ? '-'
                      : typeof value === 'object'
                        ? JSON.stringify(value)
                        : String(value)}
                  </dd>
                </div>
              )
            )}
          </dl>

          <button
            type="button"
            onClick={() => setSelectedEvent(null)}
          >
            Close Details
          </button>
        </div>
      )}
    </section>
  )
}
