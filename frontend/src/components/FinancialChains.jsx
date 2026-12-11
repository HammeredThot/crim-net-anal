import { useState } from 'react'
import { getFinancialChains } from '../services/api.js'

export default function FinancialChains({
  caseId,
  nodes,
  onChainSelect
}) {
  const [source, setSource] = useState('')
  const [target, setTarget] = useState('')
  const [maxHops, setMaxHops] = useState(4)
  const [currency, setCurrency] = useState('')
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const accounts = nodes.filter(
    (node) => node.entity_type === 'BankAccount'
  )

  async function handleFindChains() {
    setError('')
    setResult(null)
    onChainSelect(null)

    if (!source || !target) {
      setError('Select both bank accounts.')
      return
    }

    if (source === target) {
      setError('Source and target must be different.')
      return
    }

    setLoading(true)

    try {
      const data = await getFinancialChains(
        caseId,
        source,
        target,
        {
          max_hops: maxHops,
          limit: 20,
          currency: currency.trim().toUpperCase()
        }
      )

      setResult(data)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  function handleClear() {
    setResult(null)
    setError('')
    onChainSelect(null)
  }

  return (
    <section className="financial-chains">
      <h3>Financial Chain Detection</h3>

      <p>
        Explore chronological transaction paths between bank accounts.
      </p>

      <fieldset disabled={loading}>
        <label>
          Source account:
          <select
            value={source}
            onChange={(e) => {
              setSource(e.target.value)
              handleClear()
            }}
          >
            <option value="">Select source</option>

            {accounts.map((account) => (
              <option key={account.id} value={account.id}>
                {account.id} - {account.properties.account_number}
              </option>
            ))}
          </select>
        </label>

        <label>
          Target account:
          <select
            value={target}
            onChange={(e) => {
              setTarget(e.target.value)
              handleClear()
            }}
          >
            <option value="">Select target</option>

            {accounts.map((account) => (
              <option key={account.id} value={account.id}>
                {account.id} - {account.properties.account_number}
              </option>
            ))}
          </select>
        </label>

        <label>
          Maximum hops:
          <select
            value={maxHops}
            onChange={(e) => {
              setMaxHops(Number(e.target.value))
              handleClear()
            }}
          >
            {[1, 2, 3, 4, 5, 6].map((hops) => (
              <option key={hops} value={hops}>
                {hops}
              </option>
            ))}
          </select>
        </label>

        <label>
          Currency:
          <input
            type="text"
            maxLength={3}
            placeholder="All currencies"
            value={currency}
            onChange={(e) => {
              setCurrency(e.target.value)
              handleClear()
            }}
          />
        </label>

        <button type="button" onClick={handleFindChains}>
          {loading ? 'Searching...' : 'Find Chains'}
        </button>

        <button type="button" onClick={handleClear}>
          Clear
        </button>
      </fieldset>

      {error && <p role="alert">{error}</p>}

      {result && (
        <>
          <h4>Chains returned: {result.total_chains}</h4>

          {result.chains.length === 0 && (
            <p>No matching financial chains found.</p>
          )}

          {result.chains.map((chain, index) => (
            <div
              key={chain.edges.map((edge) => edge.id).join('-')}
              style={{
                border: '1px solid #888',
                padding: '12px',
                marginBottom: '10px'
              }}
            >
              <h4>Chain {index + 1}</h4>

              <p>{chain.nodes.join(' → ')}</p>
              <p>Transfers: {chain.path_length}</p>
              <p>Currency: {chain.currency}</p>

              <ol>
                {chain.edges.map((edge) => (
                  <li key={edge.id}>
                    {edge.source} → {edge.target}
                    {' | '}
                    {edge.properties.amount_minor} minor units
                    {' | '}
                    {edge.properties.timestamp}
                  </li>
                ))}
              </ol>

              <button
                type="button"
                onClick={() => onChainSelect({
                  found: true,
                  nodes: chain.nodes,
                  edges: chain.edges
                })}
              >
                Highlight Chain
              </button>
            </div>
          ))}
        </>
      )}

      <p>
        Transaction chains indicate possible financial connections.
        They do not establish that the same funds were transferred
        or prove criminal activity.
      </p>
    </section>
  )
}
