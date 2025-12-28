import React from 'react'
import { Outlet, useLocation, Link } from 'react-router-dom'
import { BreakingNewsBanner, BreakingNewsAlertManager, SearchBar } from './components/news'
import './App.css'

function App() {
  const location = useLocation()

  const handleBreakingNewsClick = (news) => {
    // The BreakingNewsBanner component now handles navigation internally
    // This callback is optional and can be used for custom behavior
    console.log('Breaking news clicked:', news)
  }

  return (
    <div className="App">
      <div className="App-top-bar">
        <SearchBar />
      </div>
      <BreakingNewsBanner onArticleClick={handleBreakingNewsClick} />
      <BreakingNewsAlertManager />
      
      <div className="App-layout">
        <aside className="App-sidebar">
          <div className="sidebar-header">
            <h1>News & Media Intelligence</h1>
          </div>
          <nav className="App-nav">
            <Link 
              to="/" 
              className={`nav-link ${location.pathname === '/' ? 'active' : ''}`}
            >
              <span className="nav-icon">📊</span>
              <span className="nav-text">Dashboard</span>
            </Link>
            <Link 
              to="/news" 
              className={`nav-link ${location.pathname === '/news' ? 'active' : ''}`}
            >
              <span className="nav-icon">📰</span>
              <span className="nav-text">News Feed</span>
            </Link>
            <Link 
              to="/analytics" 
              className={`nav-link ${location.pathname === '/analytics' ? 'active' : ''}`}
            >
              <span className="nav-icon">📈</span>
              <span className="nav-text">Analytics</span>
            </Link>
            <Link 
              to="/verify" 
              className={`nav-link ${location.pathname === '/verify' ? 'active' : ''}`}
            >
              <span className="nav-icon">✓</span>
              <span className="nav-text">Verify News</span>
            </Link>
          </nav>
        </aside>

        <div className="App-content">
          <main className="App-main">
            <Outlet />
          </main>
        </div>
      </div>
    </div>
  )
}

export default App