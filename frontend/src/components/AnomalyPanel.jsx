import { useState } from 'react'
import { getAnomalies } from '../services/api.js'

const categoryLabels = {
  degree: 'Degree',
  communication_frequency: 'Communication Frequency',
  transaction_frequency: 'Transaction Frequency',
  transaction_amount: 'Transaction Amount'
}

export default function AnomalyPanel({
  caseId,
  selectedAnomaly = null,
  onAnomalySelect
}) {
  const [threshold, setThreshold] = useState('2.5')
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const validThreshold =
    Number.isFinite(Number(threshold)) &&
    Number(threshold) > 0

  async function analyzeAnomalies() {
    setLoading(true)
    setError('')
    setResult(null)
    onAnomalySelect?.(null)

    try {
      const data = await getAnomalies(
        caseId,
        Number(threshold)
      )

      setResult(data)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  function selectAnomaly(anomaly) {
    const alreadySelected =
      selectedAnomaly?.id === anomaly.id &&
      selectedAnomaly?.anomaly_type === anomaly.anomaly_type

    onAnomalySelect?.(
      alreadySelected ? null : anomaly
    )
  }

  return (
    <section className="anomaly-panel">
      <h3>Anomaly Detection</h3>

      <p>
        Identify statistically unusual network activity
        using Z-score analysis.
      </p>

      <div className="form-group">
        <label htmlFor="anomaly-threshold">
          Z-score threshold
        </label>

        <input
          id="anomaly-threshold"
          type="number"
          min="0.1"
          step="0.1"
          value={threshold}
          disabled={loading}
          onChange={event => setThreshold(event.target.value)}
        />

        <small>
          Lower thresholds identify more deviations
          but may increase false positives.
        </small>
      </div>

      <button
        className="primary-button"
        onClick={analyzeAnomalies}
        disabled={loading || !caseId || !validThreshold}
      >
        {loading ? 'Analyzing...' : 'Detect Anomalies'}
      </button>

      {error && (
        <p className="error-message" role="alert">
          {error}
        </p>
      )}

      {result && (
        <>
          <p>Threshold used: {result.threshold}</p>
          <p>Total findings: {result.total_anomalies}</p>

          <div className="anomaly-stats">
            {Object.entries(result.anomaly_counts).map(
              ([category, count]) => (
                <div key={category} className="stat-card">
                  <p>{categoryLabels[category]}</p>
                  <h2>{count}</h2>
                </div>
              )
            )}
          </div>

          {result.total_anomalies === 0 && (
            <p>No anomalies detected at this threshold.</p>
          )}

          {result.anomalies.map(anomaly => {
            const selected =
              selectedAnomaly?.id === anomaly.id &&
              selectedAnomaly?.anomaly_type ===
                anomaly.anomaly_type

            return (
              <div
                key={`${anomaly.anomaly_type}-${anomaly.id}`}
                className={
                  selected
                    ? 'anomaly-item selected'
                    : 'anomaly-item'
                }
              >
                <button
                  onClick={() => selectAnomaly(anomaly)}
                  aria-pressed={selected}
                >
                  {anomaly.id}
                  {' - '}
                  {categoryLabels[anomaly.anomaly_type]}
                </button>

                <p>{anomaly.description}</p>

                <p>Observed value: {anomaly.value}</p>
                <p>Peer group mean: {anomaly.mean}</p>
                <p>
                  Standard deviation:
                  {' '}{anomaly.standard_deviation}
                </p>
                <p>Z-score: {anomaly.z_score}</p>
                <p>Sample size: {anomaly.sample_size}</p>

                {anomaly.currency && (
                  <p>
                    Currency: {anomaly.currency}
                    {' (amounts in minor units)'}
                  </p>
                )}

                {anomaly.source && (
                  <p>
                    From: {anomaly.source}
                    {' to '}
                    {anomaly.target}
                  </p>
                )}
              </div>
            )
          })}

          <small>{result.disclaimer}</small>
        </>
      )}
    </section>
  )
}
