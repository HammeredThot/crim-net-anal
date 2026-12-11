const API_BASE_URL = 'http://127.0.0.1:8000'

async function request(endpoint, options = {}) {
  let response

  try {
    response = await fetch(
      `${API_BASE_URL}${endpoint}`,
      options
    )
  } catch {
    throw new Error(
      'Unable to connect to the backend server. Please check whether it is running.'
    )
  }

  const data = await response.json().catch(() => null)

  if (!response.ok) {
    throw new Error(
      typeof data?.detail === 'string' && response.status < 500
        ? data.detail
        : `Request failed: HTTP ${response.status}`
    )
  }

  if (data === null) {
    throw new Error('Invalid response received from the server.')
  }

  return data
}

export function getCases() {
  return request('/cases')
}

export function getCaseDetails(caseId) {
  return request(`/cases/${encodeURIComponent(caseId)}`)
}

export function getEntities(caseId, search = '', entityType = '') {
  const params = new URLSearchParams()

  params.set('case_id', caseId)

  if (search.trim()) {
    params.set('search', search.trim())
  }

  if (entityType) {
    params.set('entity_type', entityType)
  }

  return request(`/entities?${params.toString()}`)
}

export function getEntityDetails(caseId, entityId) {
  const params = new URLSearchParams({ case_id: caseId })

  return request(
    `/entities/${encodeURIComponent(entityId)}?${params.toString()}`
  )
}

export function getEntityConnections(caseId, entityId) {
  const params = new URLSearchParams({ case_id: caseId })

  return request(
    `/entities/${encodeURIComponent(entityId)}/connections?${params.toString()}`
  )
}

export async function uploadDataset(caseId, file) {
  const formData = new FormData()

  formData.append('case_id', caseId)
  formData.append('file', file)

  return request('/upload', {
    method: 'POST',
    body: formData
  })
}

export function getGraph(caseId, relationshipType = '') {
  const params = new URLSearchParams({ case_id: caseId })

  if (relationshipType) {
    params.set('relationship_type', relationshipType)
  }

  return request(`/graph?${params.toString()}`)
}


export function getShortestPath(
  caseId,
  source,
  target,
  directed = false
) {
  const params = new URLSearchParams({
    case_id: caseId,
    source,
    target,
    directed: String(directed)
  })

  return request(`/path?${params.toString()}`)
}

export function getCentrality(caseId, metric = 'degree', limit = 10) {
  const params = new URLSearchParams({
    case_id: caseId,
    metric,
    limit: String(limit),
  })

  return request(`/analytics/centrality?${params.toString()}`)
}


export function getFinancialTransactions(caseId, filters = {}) {
  const params = new URLSearchParams({
    case_id: caseId
  })

  for (const [key, value] of Object.entries(filters)) {
    if (value !== '' && value !== null && value !== undefined) {
      params.set(key, String(value))
    }
  }

  return request(`/analytics/transactions?${params.toString()}`)
}


export function getFinancialChains(
  caseId,
  source,
  target,
  options = {}
) {
  const params = new URLSearchParams({
    case_id: caseId,
    source,
    target
  })

  for (const [key, value] of Object.entries(options)) {
    if (value !== '' && value !== null && value !== undefined) {
      params.set(key, String(value))
    }
  }

  return request(`/analytics/financial-chains?${params.toString()}`)
}


export function getTimeline(caseId, filters = {}) {
  const params = new URLSearchParams({
    case_id: caseId
  })

  for (const [key, value] of Object.entries(filters)) {
    if (value !== '' && value !== null && value !== undefined) {
      params.set(key, String(value))
    }
  }

  return request(`/timeline?${params.toString()}`)
}


export function getCommunities(caseId) {
  const params = new URLSearchParams({
    case_id: caseId
  })

  return request(`/analytics/communities?${params.toString()}`)
}


export function getAnomalies(caseId, threshold = 2.5) {
  const params = new URLSearchParams({
    case_id: caseId,
    threshold: String(threshold)
  })

  return request(`/analytics/anomalies?${params.toString()}`)
}


export async function extractInformation(text) {
  return request('/nlp/extract', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json'
    },
    body: JSON.stringify({ text })
  })
}
