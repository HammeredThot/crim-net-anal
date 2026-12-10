import { useState, useRef } from 'react'
import { uploadDataset } from '../services/api.js'

function Upload({ onUploadSuccess, onExploreNetwork }) {
  const [caseId, setCaseId] = useState('')
  const [file, setFile] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [result, setResult] = useState(null)

  const fileInputRef = useRef(null)

  async function handleUpload(event) {
    event.preventDefault()

    setError(null)
    setResult(null)

    if (!/^case_[0-9]{3,9}$/.test(caseId)) {
      setError('Case ID must follow the format case_001.')
      return
    }

    if (!file) {
      setError('Please select a dataset file.')
      return
    }

    if (!file.name.toLowerCase().endsWith('.zip')) {
      setError('Only ZIP files are accepted.')
      return
    }

    setLoading(true)

    try {
      const data = await uploadDataset(caseId, file)

      setResult(data)
      setCaseId('')
      setFile(null)

      if (fileInputRef.current) {
        fileInputRef.current.value = ''
      }
    } catch (error) {
      setError(error.message)
      return
    } finally {
      setLoading(false)
    }

    onUploadSuccess()
  }

  return (
    <div>
      <h2 className="page-title">Upload Dataset</h2>

      <p className="page-description">
        Import a new synthetic investigation dataset.
      </p>

      <form className="upload-form" onSubmit={handleUpload}>
        <div className="form-group">
          <label htmlFor="upload-case-id">
            Investigation Case ID
          </label>

          <input
            id="upload-case-id"
            type="text"
            placeholder="case_004"
            value={caseId}
            onChange={(event) => setCaseId(event.target.value)}
            disabled={loading}
            required
          />

          <small>Format: case_ followed by 3 to 9 digits.</small>
        </div>

        <div className="form-group">
          <label htmlFor="dataset-file">Dataset ZIP File</label>

          <input
            id="dataset-file"
            type="file"
            accept=".zip"
            ref={fileInputRef}
            onChange={(event) =>
              setFile(event.target.files[0] || null)
            }
            disabled={loading}
            required
          />

          {file && (
            <p className="file-info">
              Selected: {file.name}
              {' | '}
              {(file.size / 1024).toFixed(2)} KB
            </p>
          )}
        </div>

        <button
          className="primary-button"
          type="submit"
          disabled={loading}
        >
          {loading ? 'Uploading and processing...' : 'Upload Dataset'}
        </button>
      </form>

      {loading && (
        <p>Validating and importing dataset. Please wait...</p>
      )}

      {error && (
        <div className="upload-error" role="alert">
          <h3>Upload Failed</h3>
          <p>{error}</p>
        </div>
      )}

      {result && (
        <div className="upload-success" role="status">
          <h3>Upload Successful</h3>
          <p>Case {result.case_id} has been imported.</p>
          <p>The dataset is now available for investigation.</p>

          <button
            className="primary-button"
            type="button"
            onClick={() => onExploreNetwork(result.case_id)}
            style={{ marginTop: '12px' }}
          >
            Explore Uploaded Network
          </button>
        </div>
      )}

      <div className="upload-requirements">
        <h3>Dataset Requirements</h3>

        <ul>
          <li>Synthetic or anonymized data only.</li>
          <li>Unique investigation case ID.</li>
          <li>Valid ZIP archive.</li>
          <li>Six node CSV files.</li>
          <li>Eight relationship CSV files.</li>
          <li>Correct dataset folder structure.</li>
        </ul>
      </div>
    </div>
  )
}

export default Upload

