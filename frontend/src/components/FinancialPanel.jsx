import { useState } from 'react'
import { getFinancialTransactions } from '../services/api.js'

export default function FinancialPanel({ caseId }) {
  const [currency, setCurrency] = useState('')
  const [minAmount, setMinAmount] = useState('')
  const [maxAmount, setMaxAmount] = useState('')
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  async function handleAnalyze() {
    setError('')
    setResult(null)

    if ((minAmount !== '' || maxAmount !== '') && !currency.trim()) {
      setError('Currency is required for amount filtering.')
      return
    }

    if (
      minAmount !== '' &&
      maxAmount !== '' &&
      Number(minAmount) > Number(maxAmount)
    ) {
      setError('Minimum amount cannot exceed maximum amount.')
      return
    }

    setLoading(true)

    try {
      const data = await getFinancialTransactions(caseId, {
        currency: currency.trim().toUpperCase(),
        min_amount_minor: minAmount,
        max_amount_minor: maxAmount
      })

      setResult(data)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <section className="financial-panel">
      <h3>Financial Analysis</h3>

      <p>Explore financial transfers between bank accounts.</p>

      <fieldset disabled={loading}>
        <label>
          Currency:
          <input
            type="text"
            maxLength={3}
            placeholder="INR"
            value={currency}
            onChange={(e) => setCurrency(e.target.value)}
          />
        </label>

        <label>
          Minimum amount (minor units):
          <input
            type="number"
            min="0"
            step="1"
            value={minAmount}
            onChange={(e) => setMinAmount(e.target.value)}
          />
        </label>

        <label>
          Maximum amount (minor units):
          <input
            type="number"
            min="0"
            step="1"
            value={maxAmount}
            onChange={(e) => setMaxAmount(e.target.value)}
          />
        </label>

        <button type="button" onClick={handleAnalyze}>
          {loading ? 'Analyzing...' : 'Analyze Transactions'}
        </button>
      </fieldset>

      <p>For INR, 100 minor units equal 1 rupee.</p>

      {error && <p role="alert">{error}</p>}

      {result && (
        <>
          <h4>Transaction Summary</h4>

          <p>
            Total transactions: {result.summary.total_transactions}
          </p>

          <p>
            Unique accounts: {result.summary.unique_accounts}
          </p>

          {Object.entries(result.summary.currency_totals).map(
            ([code, summary]) => (
              <div key={code}>
                <h4>{code}</h4>
                <p>Transactions: {summary.transaction_count}</p>
                <p>Total: {summary.total_amount_minor} minor units</p>
                <p>Minimum: {summary.min_amount_minor} minor units</p>
                <p>Maximum: {summary.max_amount_minor} minor units</p>
              </div>
            )
          )}

          <h4>Matching Transactions</h4>

          {result.transactions.length === 0 ? (
            <p>No matching transactions found.</p>
          ) : (
            <div style={{ overflowX: 'auto', maxHeight: '350px' }}>
              <table>
                <thead>
                  <tr>
                    <th>ID</th>
                    <th>Sender</th>
                    <th>Receiver</th>
                    <th>Amount (minor units)</th>
                    <th>Currency</th>
                    <th>Timestamp</th>
                  </tr>
                </thead>

                <tbody>
                  {result.transactions.map((transaction) => (
                    <tr key={transaction.id}>
                      <td>{transaction.id}</td>
                      <td>{transaction.source}</td>
                      <td>{transaction.target}</td>
                      <td>{transaction.properties.amount_minor}</td>
                      <td>{transaction.properties.currency}</td>
                      <td>{transaction.properties.timestamp}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </>
      )}
    </section>
  )
}
