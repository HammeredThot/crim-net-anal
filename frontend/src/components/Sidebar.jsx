function Sidebar({ activePage, onNavigate }) {
  const pages = [
    { id: 'dashboard', label: 'Dashboard' },
    { id: 'cases', label: 'Cases' },
    { id: 'search', label: 'Search Entities' },
    { id: 'network', label: 'Network Graph' },
    { id: 'upload', label: 'Upload Dataset' },
    { id: 'nlp', label: 'NLP Extraction' }
  ]

  return (
    <aside className="sidebar">
      <h2 className="sidebar-title">Workspace</h2>

      <nav className="sidebar-nav">
        {pages.map((page) => (
          <button
            key={page.id}
            className={`nav-item ${
              activePage === page.id ? 'active' : ''
            }`}
            type="button"
            aria-current={activePage === page.id ? 'page' : undefined}
            onClick={() => onNavigate(page.id)}
          >
            {page.label}
          </button>
        ))}
      </nav>
    </aside>
  )
}

export default Sidebar
