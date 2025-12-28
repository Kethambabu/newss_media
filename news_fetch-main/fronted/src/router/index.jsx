import { createBrowserRouter } from 'react-router-dom'
import App from '../App'
import Dashboard from '../views/Dashboard'
import NewsFeed from '../views/NewsFeed'
import Verification from '../views/Verification'
import ArticleDetail from '../views/ArticleDetail'
import Analytics from '../views/Analytics'

const router = createBrowserRouter([
  {
    path: '/',
    element: <App />,
    children: [
      {
        index: true,
        element: <Dashboard />,
      },
      {
        path: 'news',
        element: <NewsFeed />,
      },
      {
        path: 'article/:id',
        element: <ArticleDetail />,
      },
      {
        path: 'verify',
        element: <Verification />,
      },
      {
        path: 'analytics',
        element: <Analytics />,
      },
    ],
  },
])

export default router