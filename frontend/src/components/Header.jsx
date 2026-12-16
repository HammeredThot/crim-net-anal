function Header({ activePage }) {
  const pageNames = {
    dashboard: 'Dashboard',
    cases: 'Cases',
    'case-details': 'Case Details',
    search: 'Search Entities',
    network: 'Network Graph',
    upload: 'Upload Dataset',
    nlp: 'NLP Extraction'
  }

  return (
    <header className="workspace-header">
      <div className="workspace-breadcrumb">
        <span>Workspace</span>
        <span className="breadcrumb-divider">/</span>
        <strong>{pageNames[activePage] || 'Overview'}</strong>
      </div>

      <div className="workspace-header-label">
        Criminal Network Intelligence
      </div>
    </header>
  )
}

export default Header
