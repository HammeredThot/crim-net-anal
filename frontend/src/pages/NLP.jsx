import { useState } from 'react'
import { extractInformation } from '../services/api'

export default function NLP() {
  const [text, setText] = useState('')
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  async function handleExtract() {
    if (!text.trim()) {
      setError('Please enter some text.')
      return
    }

    setLoading(true)
    setError('')
    setResult(null)

    try {
      const data = await extractInformation(text)
      setResult(data)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="nlp-page">
      <h1>NLP Information Extraction</h1>

      <p>
        Extract entities and possible relationships from
        synthetic investigation notes.
      </p>

      <textarea
        value={text}
        onChange={(event) => {
          setText(event.target.value)
          setResult(null)
          setError('')
        }}
        placeholder="Enter synthetic investigation notes..."
        maxLength={20000}
        rows={10}
        disabled={loading}
      />

      <p>{text.length} / 20000 characters</p>

      <button
        onClick={handleExtract}
        disabled={loading || !text.trim()}
      >
        {loading ? 'Extracting...' : 'Extract Information'}
      </button>

      {error && <p className="nlp-error">{error}</p>}

      {result && (
        <div className="nlp-results">
          <h2>Extraction Summary</h2>

          <p>Model: {result.model}</p>
          <p>Entity mentions: {result.total_entities}</p>
          <p>Relationships: {result.total_relationships}</p>

          <h2>Extracted Entities</h2>

          {result.entities.length === 0 && (
            <p>No entities detected.</p>
          )}

          <div className="nlp-entities">
            {result.entities.map((entity) => (
              <div
                className="nlp-entity"
                key={entity.start_char}
              >
                <strong>{entity.text}</strong>
                <span>{entity.entity_type}</span>
              </div>
            ))}
          </div>

          <h2>Extracted Relationships</h2>

          {result.relationships.length === 0 && (
            <p>No relationships detected.</p>
          )}

          {result.relationships.map((relationship, index) => (
            <div className="nlp-relationship" key={index}>
              <h3>
                {relationship.source}
                {' — '}
                {relationship.relationship_type}
                {' → '}
                {relationship.target}
              </h3>

              <p>Source type: {relationship.source_type}</p>
              <p>Target type: {relationship.target_type}</p>
              <p>Evidence: {relationship.evidence}</p>
              <p>Method: {relationship.extraction_method}</p>

              <span className="nlp-unverified">
                Unverified
              </span>
            </div>
          ))}

          <p className="nlp-disclaimer">
            {result.disclaimer}
          </p>
        </div>
      )}
    </div>
  )
}
