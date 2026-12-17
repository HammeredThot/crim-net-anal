function NavIcon({ name }) {
  const paths = {
    dashboard: <><rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/></>,
    cases: <path d="M3 7V5a2 2 0 0 1 2-2h5l3 3h6a2 2 0 0 1 2 2v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2Z"/>,
    search: <><circle cx="10.5" cy="10.5" r="6.5"/><path d="m16 16 5 5"/></>,
    network: <><circle cx="12" cy="4" r="2.5"/><circle cx="5" cy="19" r="2.5"/><circle cx="19" cy="19" r="2.5"/><path d="m11 6-5 11m7-11 5 11M8 19h8"/></>,
    upload: <><path d="M12 16V3m-5 5 5-5 5 5M4 16v5h16v-5"/></>,
    nlp: <><rect x="4" y="3" width="16" height="18" rx="2"/><path d="M8 8h8M8 12h8M8 16h5"/></>
  }

  return (
    <svg width="18" height="18" viewBox="0 0 24 24"
      fill="none" stroke="currentColor" strokeWidth="1.6"
      strokeLinecap="round" strokeLinejoin="round"
      aria-hidden="true">
      {paths[name]}
    </svg>
  )
}

function Sidebar({ activePage, onNavigate }) {
  const groups = [
    {
      title: 'Investigation',
      pages: [
        { id: 'dashboard', label: 'Dashboard' },
        { id: 'cases', label: 'Cases' },
        { id: 'search', label: 'Search Entities' },
        { id: 'network', label: 'Network Graph' }
      ]
    },
    {
      title: 'Data Management',
      pages: [
        { id: 'upload', label: 'Upload Dataset' },
        { id: 'nlp', label: 'NLP Extraction' }
      ]
    }
  ]

  const currentPage = activePage === 'case-details'
    ? 'cases' : activePage

  return (
    <aside className="sidebar">
      <div className="workspace-brand">
        <div className="brand-symbol">
          <NavIcon name="network" />
        </div>
        <div>
          <strong>Criminal Intelligence</strong>
          <span>Network Analysis System</span>
        </div>
      </div>

      <nav className="sidebar-nav" aria-label="Main navigation">
        {groups.map(group => (
          <div className="nav-group" key={group.title}>
            <h2 className="sidebar-title">{group.title}</h2>
            {group.pages.map(page => (
              <button
                key={page.id}
                type="button"
                className={`nav-item ${currentPage === page.id ? 'active' : ''}`}
                aria-current={currentPage === page.id ? 'page' : undefined}
                onClick={() => onNavigate(page.id)}
              >
                <NavIcon name={page.id} />
                <span>{page.label}</span>
              </button>
            ))}
          </div>
        ))}
      </nav>

      <div className="sidebar-footer">
        <span>Investigation Workspace</span>
        <small>Decision Support System</small>
      </div>
    </aside>
  )
}

export default Sidebar
