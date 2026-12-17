import { useState, useEffect, useCallback, lazy, Suspense } from 'react'
import Header from './components/Header.jsx'
import Sidebar from './components/Sidebar.jsx'
import LoadingSpinner from './components/LoadingSpinner.jsx'
import ErrorMessage from './components/ErrorMessage.jsx'
import Dashboard from './pages/Dashboard.jsx'
import Cases from './pages/Cases.jsx'
import CaseDetails from './pages/CaseDetails.jsx'
import EntitySearch from './pages/EntitySearch.jsx'
import Upload from './pages/Upload.jsx'

import NLP from './pages/NLP.jsx'
import { getCases } from './services/api.js'
import './App.css'

const Network = lazy(() => import('./pages/Network.jsx'))

function App() {
  const [activePage, setActivePage] = useState('dashboard')
  const [selectedCase, setSelectedCase] = useState(null)
  const [cases, setCases] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  const loadCases = useCallback(async () => {
    setLoading(true)
    setError(null)

    try {
      const data = await getCases()
      setCases(data.cases)
    } catch (error) {
      setError(error.message)
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    let ignore = false

    getCases()
      .then((data) => {
        if (!ignore) {
          setCases(data.cases)
        }
      })
      .catch((error) => {
        if (!ignore) {
          setError(error.message)
        }
      })
      .finally(() => {
        if (!ignore) {
          setLoading(false)
        }
      })

    return () => {
      ignore = true
    }
  }, [])

  function handleSelectCase(caseId) {
    setSelectedCase(caseId)
    setActivePage('case-details')
  }

  function handleExploreNetwork(caseId) {
    setSelectedCase(caseId)
    setActivePage('network')
  }

  function renderPage() {
    const requiresCases = [
      'dashboard',
      'cases',
      'search',
      'network'
    ].includes(activePage)

    if (requiresCases && loading) {
      return (
        <LoadingSpinner message="Loading investigation cases..." />
      )
    }

    if (requiresCases && error) {
      return (
        <ErrorMessage
          message={error}
          onRetry={loadCases}
        />
      )
    }

    switch (activePage) {
      case 'dashboard':
        return (
          <Dashboard
            cases={cases}
            loading={loading}
            error={error}
            onSelectCase={handleSelectCase}
          />
        )

      case 'cases':
        return (
          <Cases
            cases={cases}
            loading={loading}
            error={error}
            onSelectCase={handleSelectCase}
          />
        )

      case 'case-details':
        return (
          <CaseDetails
            key={selectedCase}
            caseId={selectedCase}
            onBack={() => setActivePage('cases')}
            onExploreNetwork={handleExploreNetwork}
          />
        )

      case 'search':
        return <EntitySearch cases={cases} />

      case 'network':
        return <Network
          key={selectedCase || 'default'}
          cases={cases}
          initialCaseId={selectedCase}
        />

      case 'nlp':
        return <NLP />

      case 'upload':
        return <Upload
          onUploadSuccess={loadCases}
          onExploreNetwork={handleExploreNetwork}
        />

      default:
        return <h2>Page not found</h2>
    }
  }

  return (
    <div className="app-layout">
      <Sidebar
        activePage={activePage}
        onNavigate={setActivePage}
      />

      <div className="main-area">
        <Header activePage={activePage} />

        <main className="page-content">
          <Suspense fallback={<LoadingSpinner message="Loading page..." />}>
            {renderPage()}
          </Suspense>
        </main>
      </div>
    </div>
  )
}

export default App





