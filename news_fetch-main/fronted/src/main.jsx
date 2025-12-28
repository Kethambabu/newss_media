import React from 'react'
import ReactDOM from 'react-dom/client'
import { RouterProvider } from 'react-router-dom'
import { NewsProvider } from './contexts/NewsContext'
import { VerificationProvider } from './contexts/VerificationContext'
import { AnalyticsProvider } from './contexts/AnalyticsContext'
import router from './router/index.jsx'
import './style.css'

ReactDOM.createRoot(document.getElementById('root')).render(
  <React.StrictMode>
    <NewsProvider>
      <VerificationProvider>
        <AnalyticsProvider>
          <RouterProvider router={router} />
        </AnalyticsProvider>
      </VerificationProvider>
    </NewsProvider>
  </React.StrictMode>,
)
