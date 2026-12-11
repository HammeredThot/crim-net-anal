import { useState } from 'react'
import { getCommunities } from '../services/api'

export default function CommunityPanel({
  caseId,
  communityNodeIds = [],
  onCommunitySelect
}) {
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const selected = result?.communities.find(
    community =>
      communityNodeIds.length > 0 &&
      community.members.length === communityNodeIds.length &&
      community.members.every(
        member => communityNodeIds.includes(member.id)
      )
  )?.community_id ?? null

  async function analyzeCommunities() {
    setLoading(true)
    setError('')
    setResult(null)
    onCommunitySelect?.([])

    try {
      const data = await getCommunities(caseId)
      setResult(data)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  function selectCommunity(community) {
    if (selected === community.community_id) {
      onCommunitySelect?.([])
      return
    }

  onCommunitySelect?.(
      community.members.map(member => member.id)
    )
  }

  return (
    <section className="community-panel">
      <h3>Community Detection</h3>

      <p>
        Discover closely connected groups using
        the Louvain algorithm.
      </p>

      <button
        onClick={analyzeCommunities}
        disabled={loading || !caseId}
      >
        {loading ? 'Analyzing...' : 'Detect Communities'}
      </button>

      {error && <p role="alert">{error}</p>}

      {result && (
        <>
          <p>Communities: {result.total_communities}</p>
          <p>Entities: {result.total_entities}</p>
          <p>
            Modularity: {
              result.modularity === null
                ? 'N/A'
                : result.modularity.toFixed(4)
            }
          </p>

          {result.communities.map(community => (
            <div
              key={community.community_id}
              className={
                selected === community.community_id
                  ? 'community-item selected'
                  : 'community-item'
              }
            >
              <button
                onClick={() => selectCommunity(community)}
                aria-pressed={
                  selected === community.community_id
                }
              >
                Community {community.community_id}
                {' - '}
                {community.size} entities
              </button>

              <p>
                Internal connections:
                {' '}{community.internal_connections}
              </p>

              {Object.entries(community.entity_counts).map(
                ([type, count]) => (
                  <div key={type}>
                    {type}: {count}
                  </div>
                )
              )}

              {selected === community.community_id && (
                <ul>
                  {community.members.map(member => (
                    <li key={member.id}>
                      {member.properties.name || member.id}
                      {' '}({member.entity_type})
                    </li>
                  ))}
                </ul>
              )}
            </div>
          ))}

          <small>
            Community membership reflects network structure,
            not evidence of criminal association.
          </small>
        </>
      )}
    </section>
  )
}



