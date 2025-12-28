# Frontend Implementation Plan - News & Media Intelligence Platform

## Executive Summary

This document outlines the complete frontend implementation plan for the News & Media Intelligence Platform. The frontend is built with **Vue 3 + JavaScript** and integrates with the FastAPI backend through REST APIs and WebSocket connections.

---

## Technology Stack

### Frontend Framework
- **Framework**: Vue 3.5+ (Composition API)
- **Language**: JavaScript (ES6+)
- **Build Tool**: Vite 7+
- **UI Library**: shadcn/ui (or similar component library)
- **State Management**: Pinia (Vue 3 state management)
- **HTTP Client**: Axios or Fetch API
- **WebSocket**: Native WebSocket API
- **Real-time Updates**: WebSocket connections
- **Routing**: Vue Router
- **Styling**: CSS/Tailwind CSS (optional)

### Backend Integration
- **Base URL**: `http://localhost:8000` (development)
- **API Version**: `/api/v1`
- **WebSocket**: `ws://localhost:8000/ws/news/stream`

---

## Project Structure

```
fronted/
├── src/
│   ├── main.js                 # Application entry point
│   ├── App.vue                 # Root component
│   ├── router/
│   │   └── index.js            # Vue Router configuration
│   ├── stores/                 # Pinia stores
│   │   ├── news.js            # News feed state
│   │   ├── verification.js    # Verification state
│   │   ├── analytics.js        # Analytics state
│   │   └── websocket.js       # WebSocket state
│   ├── services/              # API service layer
│   │   ├── api.js             # Base API client
│   │   ├── news.js            # News API client
│   │   ├── verification.js    # Verification API client
│   │   ├── analytics.js        # Analytics API client
│   │   └── websocket.js       # WebSocket client
│   ├── constants/             # Data structure documentation
│   │   ├── news.js            # News data structures (JSDoc)
│   │   ├── verification.js    # Verification data structures (JSDoc)
│   │   └── analytics.js       # Analytics data structures (JSDoc)
│   ├── components/            # Vue components
│   │   ├── common/            # Reusable components
│   │   ├── news/              # News-related components
│   │   ├── verification/      # Verification components
│   │   └── analytics/         # Analytics components
│   ├── views/                 # Page components
│   │   ├── Dashboard.vue
│   │   ├── NewsFeed.vue
│   │   ├── Verification.vue
│   │   └── Analytics.vue
│   ├── composables/           # Vue composables
│   │   ├── useNews.js
│   │   ├── useVerification.js
│   │   ├── useAnalytics.js
│   │   └── useWebSocket.js
│   └── utils/                 # Utility functions
│       ├── formatters.js
│       └── validators.js
├── public/
├── package.json
└── vite.config.js
```

---

## Phase 1: Foundation & Setup

### 1.1 Project Setup
**Duration**: 1-2 days

**Tasks**:
- Initialize Vue 3 project with JavaScript
- Install dependencies:
  - Vue 3, Vue Router, Pinia
  - Axios or Fetch API
  - UI component library (shadcn/ui or similar)
- Set up project structure
- Configure Vite build tool
- Create environment configuration (`.env`)

**Dependencies**:
```json
{
  "dependencies": {
    "vue": "^3.5.24",
    "vue-router": "^4.2.5",
    "pinia": "^2.1.7",
    "axios": "^1.6.0",
    "@vueuse/core": "^10.7.0"
  },
  "devDependencies": {
    "@vitejs/plugin-vue": "^6.0.1",
    "vite": "^7.2.4"
  }
}
```

### 1.2 API Client Setup
**Duration**: 1 day

**Tasks**:
- Create base API client with Axios
- Set up request/response interceptors
- Configure base URL from environment
- Add error handling
- Add request timeout configuration
- Set up authentication (if needed)

**Files to Create**:
- `src/services/api.js` - Base API client
- `.env` - Environment variables

**Environment Variables**:
```env
VITE_API_BASE_URL=http://localhost:8000
VITE_WS_URL=ws://localhost:8000
```

### 1.3 Data Structures & Constants
**Duration**: 1 day

**Tasks**:
- Define data structure documentation matching backend schemas
- Create constants files with JSDoc comments for:
  - Article
  - VerificationResult
  - StatsCard
  - TrendingTopic
  - SentimentAnalysis
  - CategoryDistribution
  - BreakingNews
- Export all constants from index file

**Files to Create**:
- `src/constants/news.js` - News data structures (with JSDoc)
- `src/constants/verification.js` - Verification data structures (with JSDoc)
- `src/constants/analytics.js` - Analytics data structures (with JSDoc)
- `src/constants/index.js` - Export all constants

---

## Phase 2: Core Components Development

### 2.1 News Feed Components
**Duration**: 3-4 days
**Backend API**: Phase 3.2 - News Feed Endpoints

#### API Endpoints:
- `GET /api/v1/news/feed` - Get paginated news feed
- `GET /api/v1/news/{id}` - Get single article
- `GET /api/v1/news/search` - Semantic search
- `GET /api/v1/news/breaking` - Get breaking news
- `GET /api/v1/news/breaking/latest` - Get latest breaking news

#### Components to Build:

**1. NewsCard Component**
- Display article information
- Show credibility score with visual indicator
- Display sentiment badge
- Show breaking news and trending badges
- Handle image loading and fallbacks
- Link to full article

**Props Structure** (JavaScript):
```javascript
// NewsCard component props
{
  id: string,                    // Article ID
  title: string,                 // Article title
  source: string,                // News source
  category: string,              // Article category
  timestamp: string,             // Relative time (e.g., "2 min ago")
  credibilityScore: number,      // 0-100 credibility score
  sentiment: string,            // "positive" | "neutral" | "negative"
  isBreaking: boolean,         // Optional: breaking news flag
  isTrending: boolean,          // Optional: trending flag
  summary: string,              // Article summary
  imageUrl: string,             // Optional: article image URL
  articleUrl: string            // Optional: full article URL
}
```

**2. NewsFeed Component**
- Display list of NewsCard components
- Implement infinite scroll or pagination
- Add filtering by category, sentiment, credibility
- Add sorting options
- Loading states
- Error handling
- Empty states

**3. ArticleDetail Component**
- Full article view
- Display all article metadata
- Show analysis results (credibility, sentiment, category)
- Related articles section
- Share functionality

**4. BreakingNewsBanner Component**
- Display breaking news alerts
- Priority-based styling (critical/high/medium)
- Auto-dismiss or manual close
- Click to view full article

**5. SearchBar Component**
- Search input field
- Search suggestions
- Recent searches
- Search results display

#### Implementation Steps:

1. **Create News Service** (`src/services/news.js`):
```javascript
import api from './api.js'

export const newsService = {
  /**
   * Get paginated news feed
   * @param {Object} params - Query parameters (category, limit, offset, sort, etc.)
   * @returns {Promise} API response with articles array
   */
  getFeed: (params = {}) => 
    api.get('/api/v1/news/feed', { params }),
  
  /**
   * Get single article by ID
   * @param {string} id - Article ID
   * @returns {Promise} API response with article object
   */
  getArticle: (id) => 
    api.get(`/api/v1/news/${id}`),
  
  /**
   * Search articles by query
   * @param {string} query - Search query string
   * @param {Object} params - Additional search parameters
   * @returns {Promise} API response with search results
   */
  search: (query, params = {}) => 
    api.get('/api/v1/news/search', { params: { q: query, ...params } }),
  
  /**
   * Get breaking news articles
   * @param {string} priority - Optional priority filter (critical/high/medium)
   * @returns {Promise} API response with breaking news array
   */
  getBreakingNews: (priority) => 
    api.get('/api/v1/news/breaking', { params: { priority } }),
  
  /**
   * Get latest breaking news (last 1 hour)
   * @returns {Promise} API response with latest breaking news
   */
  getLatestBreaking: () => 
    api.get('/api/v1/news/breaking/latest')
}
```

2. **Create News Store** (`src/stores/news.js`):
```javascript
import { defineStore } from 'pinia'
import { newsService } from '@/services/news.js'

export const useNewsStore = defineStore('news', {
  state: () => ({
    articles: [],
    currentArticle: null,
    breakingNews: [],
    loading: false,
    error: null,
    filters: {
      category: null,
      sentiment: null,
      credibilityMin: null
    },
    pagination: {
      limit: 20,
      offset: 0,
      hasMore: true
    }
  }),
  
  actions: {
    /**
     * Fetch news feed with optional parameters
     * @param {Object} params - Query parameters
     */
    async fetchFeed(params = {}) {
      // Implementation
    },
    
    /**
     * Fetch single article by ID
     * @param {string} id - Article ID
     */
    async fetchArticle(id) {
      // Implementation
    },
    
    /**
     * Search articles
     * @param {string} query - Search query
     */
    async search(query) {
      // Implementation
    },
    
    /**
     * Fetch breaking news
     */
    async fetchBreakingNews() {
      // Implementation
    }
  }
})
```

3. **Create News Composable** (`src/composables/useNews.js`):
```javascript
import { computed } from 'vue'
import { useNewsStore } from '@/stores/news.js'

export function useNews() {
  const store = useNewsStore()
  
  const articles = computed(() => store.articles)
  const loading = computed(() => store.loading)
  const error = computed(() => store.error)
  
  /**
   * Load more articles (pagination)
   */

  const loadMore = async () => {
    // Implementation
  }
  
  /**
   * Apply filters to news feed
   * @param {Object} filters - Filter object (category, sentiment, credibilityMin)
   */
  const applyFilters = (filters) => {
    // Implementation
  }
  
  /**
   * Clear all filters
   */
  const clearFilters = () => {
    // Implementation
  }
  
  return {
    articles,
    loading,
    error,
    loadMore,
    applyFilters,
    clearFilters,
    fetchFeed: () => store.fetchFeed(),
    fetchArticle: (id) => store.fetchArticle(id),
    search: (query) => store.search(query)
  }
}
```

### 2.2 Verification Components
**Duration**: 3-4 days
**Backend API**: Phase 3.3 - Verification Endpoints

#### API Endpoints:
- `POST /api/v1/news/verify` - Verify news article
- `GET /api/v1/news/verify/{id}` - Get verification result

#### Components to Build:

**1. VerificationForm Component**
- Input field for URL or text
- Toggle between URL and text input
- Submit button with loading state
- Input validation
- Error messages

**2. VerificationResult Component**
- Display verification score (0-100)
- Show verdict badge (credible/suspicious/fake)
- Display confidence level
- List verification factors with status indicators
- Show cross-reference sources
- Display verification summary
- Loading state
- Error state

**3. VerificationFactor Component**
- Display single factor with status
- Status indicators (pass/warning/fail)
- Factor details/explanation

**4. VerificationSource Component**
- Display cross-reference source
- Show match score
- Link to source URL

#### Implementation Steps:

1. **Create Verification Service** (`src/services/verification.js`):
```javascript
import api from './api.js'

export const verificationService = {
  /**
   * Verify news article from URL or text
   * @param {Object} request - Verification request { type: "url"|"text", content: string }
   * @returns {Promise} API response with verification result
   */
  verify: (request) => 
    api.post('/api/v1/news/verify', request),
  
  /**
   * Get verification result by ID
   * @param {string} id - Verification ID
   * @returns {Promise} API response with verification result
   */
  getVerification: (id) => 
    api.get(`/api/v1/news/verify/${id}`)
}
```

2. **Create Verification Store** (`src/stores/verification.js`):
```javascript
import { defineStore } from 'pinia'
import { verificationService } from '@/services/verification.js'

export const useVerificationStore = defineStore('verification', {
  state: () => ({
    currentResult: null,
    history: [],
    loading: false,
    error: null
  }),
  
  actions: {
    /**
     * Verify news article
     * @param {Object} input - { type: "url"|"text", content: string }
     */
    async verify(input) {
      // Implementation
    },
    
    /**
     * Fetch verification result by ID
     * @param {string} id - Verification ID
     */
    async fetchVerification(id) {
      // Implementation
    }
  }
})
```

### 2.3 Analytics Components
**Duration**: 4-5 days
**Backend API**: Phase 3.5 - Analytics Endpoints

#### API Endpoints:
- `GET /api/v1/analytics/stats` - Dashboard statistics
- `GET /api/v1/analytics/trends` - Trending topics
- `GET /api/v1/analytics/sentiment` - Sentiment analysis
- `GET /api/v1/analytics/categories` - Category distribution
- `GET /api/v1/analytics/trend-chart` - Trend chart data

#### Components to Build:

**1. StatsCards Component**
- Display 4 stat cards:
  - Total Articles Analyzed
  - High Credibility Articles
  - Fake News Detected
  - Trending Topics
- Show percentage change with trend indicator
- Animated number counting
- Color-coded trends (green for up, red for down)

**2. TrendChart Component**
- Line chart showing trends over time
- Display credible, fake, and neutral counts
- Time-based x-axis
- Interactive tooltips
- Responsive design

**3. CategoryDistribution Component**
- Pie chart or donut chart
- Show category percentages
- Color-coded categories
- Interactive legend
- Hover effects

**4. SentimentAnalysis Component**
- Overall sentiment breakdown (positive/neutral/negative)
- Sentiment by topic breakdown
- Bar chart or stacked bar chart
- Percentage indicators
- Trend indicators

**5. TrendingTopics Component**
- List of trending topics
- Show mention counts
- Display change percentage
- Show sentiment per topic
- Hot topic indicators
- Click to filter news by topic

#### Implementation Steps:

1. **Create Analytics Service** (`src/services/analytics.js`):
```javascript
import api from './api.js'

export const analyticsService = {
  /**
   * Get dashboard statistics
   * @returns {Promise} API response with stats cards array
   */
  getStats: () => api.get('/api/v1/analytics/stats'),
  
  /**
   * Get trending topics
   * @returns {Promise} API response with trending topics array
   */
  getTrends: () => api.get('/api/v1/analytics/trends'),
  
  /**
   * Get sentiment analysis
   * @returns {Promise} API response with sentiment data
   */
  getSentiment: () => api.get('/api/v1/analytics/sentiment'),
  
  /**
   * Get category distribution
   * @returns {Promise} API response with category data array
   */
  getCategories: () => api.get('/api/v1/analytics/categories'),
  
  /**
   * Get trend chart data
   * @returns {Promise} API response with trend data points array
   */
  getTrendChart: () => api.get('/api/v1/analytics/trend-chart')
}
```

2. **Create Analytics Store** (`src/stores/analytics.js`):
```javascript
import { defineStore } from 'pinia'
import { analyticsService } from '@/services/analytics.js'

export const useAnalyticsStore = defineStore('analytics', {
  state: () => ({
    stats: [],
    trends: [],
    sentiment: null,
    categories: [],
    trendChart: [],
    loading: false,
    lastUpdated: null
  }),
  
  actions: {
    /**
     * Fetch dashboard statistics
     */
    async fetchStats() {
      // Implementation
    },
    
    /**
     * Fetch trending topics
     */
    async fetchTrends() {
      // Implementation
    },
    
    /**
     * Fetch sentiment analysis
     */
    async fetchSentiment() {
      // Implementation
    },
    
    /**
     * Fetch category distribution
     */
    async fetchCategories() {
      // Implementation
    },
    
    /**
     * Fetch trend chart data
     */
    async fetchTrendChart() {
      // Implementation
    },
    
    /**
     * Fetch all analytics data
     */
    async fetchAll() {
      // Implementation
    }
  }
})
```

3. **Chart Library Integration**:
- Install chart library (Chart.js, Recharts, or similar)
- Create chart wrapper components
- Implement responsive charts

### 2.4 Breaking News Components
**Duration**: 2 days
**Backend API**: Phase 3.4 - Breaking News Endpoints

#### Components to Build:

**1. BreakingNewsList Component**
- Display breaking news articles
- Priority-based sorting (critical → high → medium)
- Real-time updates
- Click to view full article

**2. BreakingNewsAlert Component**
- Toast/notification for new breaking news
- Priority-based styling
- Auto-dismiss after timeout
- Sound notification (optional)

---

## Phase 3: Real-time Features

### 3.1 WebSocket Integration
**Duration**: 2-3 days
**Backend API**: Phase 3.6 - WebSocket Implementation

#### WebSocket Endpoint:
- `WS /ws/news/stream` - Real-time news updates

#### WebSocket Events:
- `connection` - Welcome message
- `new_article` - New article processed
- `breaking_news` - Breaking news alert
- `stats_update` - Statistics update
- `ping` - Keep-alive ping

#### Implementation Steps:

1. **Create WebSocket Service** (`src/services/websocket.js`):
```javascript
export class WebSocketService {
  constructor() {
    this.ws = null
    this.reconnectAttempts = 0
    this.maxReconnectAttempts = 5
  }
  
  connect(clientId) {
    const url = `ws://localhost:8000/ws/news/stream${clientId ? `?client_id=${clientId}` : ''}`
    this.ws = new WebSocket(url)
    
    this.ws.onopen = () => {
      console.log('WebSocket connected')
      this.reconnectAttempts = 0
    }
    
    this.ws.onmessage = (event) => {
      const data = JSON.parse(event.data)
      this.handleMessage(data)
    }
    
    this.ws.onerror = (error) => {
      console.error('WebSocket error:', error)
    }
    
    this.ws.onclose = () => {
      this.handleReconnect()
    }
  }
  
  handleMessage(data) {
    switch (data.type) {
      case 'ping':
        this.send({ type: 'pong' })
        break
      case 'new_article':
        // Emit event or update store
        break
      case 'breaking_news':
        // Show breaking news alert
        break
      case 'stats_update':
        // Refresh analytics
        break
    }
  }
  
  send(data) {
    if (this.ws && this.ws.readyState === WebSocket.OPEN) {
      this.ws.send(JSON.stringify(data))
    }
  }
  
  disconnect() {
    if (this.ws) {
      this.ws.close()
    }
  }
  
  handleReconnect() {
    // Implementation for reconnection logic
  }
}
```

2. **Create WebSocket Composable** (`src/composables/useWebSocket.js`):
```javascript
import { ref, onMounted, onUnmounted } from 'vue'
import { WebSocketService } from '@/services/websocket.js'

export function useWebSocket() {
  const ws = new WebSocketService()
  const connected = ref(false)
  
  onMounted(() => {
    ws.connect()
    // Handle connection event
    connected.value = true
  })
  
  onUnmounted(() => {
    ws.disconnect()
  })
  
  return {
    connected,
    ws
  }
}
```

3. **Integrate with Stores**:
- Update news store on `new_article` events
- Update analytics store on `stats_update` events
- Show breaking news alerts on `breaking_news` events

---

## Phase 4: Pages & Routing

### 4.1 Dashboard Page
**Duration**: 2-3 days

**Route**: `/` or `/dashboard`

**Components Used**:
- StatsCards
- TrendChart
- CategoryDistribution
- SentimentAnalysis
- TrendingTopics
- BreakingNewsBanner

**Features**:
- Real-time statistics updates
- Auto-refresh every 30 seconds
- Responsive grid layout
- Loading states
- Error handling

### 4.2 News Feed Page
**Duration**: 2 days

**Route**: `/news` or `/feed`

**Components Used**:
- NewsFeed
- NewsCard
- SearchBar
- FilterPanel

**Features**:
- Infinite scroll or pagination
- Category filtering
- Sentiment filtering
- Credibility score filtering
- Sorting options
- Search functionality

### 4.3 Verification Page
**Duration**: 2 days

**Route**: `/verify`

**Components Used**:
- VerificationForm
- VerificationResult
- VerificationFactor
- VerificationSource

**Features**:
- URL or text input
- Real-time verification
- Progress indicator
- Result display
- Verification history

### 4.4 Article Detail Page
**Duration**: 1-2 days

**Route**: `/article/:id`

**Components Used**:
- ArticleDetail
- RelatedArticles

**Features**:
- Full article display
- All metadata
- Analysis results
- Related articles
- Share functionality

### 4.5 Router Configuration
**Duration**: 1 day

**Routes** (`src/router/index.js`):
```javascript
const routes = [
  {
    path: '/',
    name: 'Dashboard',
    component: () => import('@/views/Dashboard.vue')
  },
  {
    path: '/news',
    name: 'NewsFeed',
    component: () => import('@/views/NewsFeed.vue')
  },
  {
    path: '/article/:id',
    name: 'ArticleDetail',
    component: () => import('@/views/ArticleDetail.vue')
  },
  {
    path: '/verify',
    name: 'Verification',
    component: () => import('@/views/Verification.vue')
  },
  {
    path: '/analytics',
    name: 'Analytics',
    component: () => import('@/views/Analytics.vue')
  }
]
```

---

## Phase 5: Advanced Features

### 5.1 Search Functionality
**Duration**: 2 days

**Features**:
- Semantic search using backend search endpoint
- Search suggestions
- Recent searches
- Search history
- Search filters

### 5.2 Filtering & Sorting
**Duration**: 2 days

**Features**:
- Category filter dropdown
- Sentiment filter
- Credibility score slider
- Sort options (date, credibility, relevance)
- Active filters display
- Clear filters button

### 5.3 Responsive Design
**Duration**: 2-3 days

**Features**:
- Mobile-first approach
- Responsive breakpoints
- Touch-friendly interactions
- Mobile navigation menu
- Optimized images
- Lazy loading

### 5.4 Performance Optimization
**Duration**: 2 days

**Optimizations**:
- Code splitting
- Lazy loading components
- Image optimization
- Virtual scrolling for long lists
- Debounced search
- Caching API responses
- Service worker (optional)

---

## Phase 6: Testing & Polish

### 6.1 Component Testing
**Duration**: 2-3 days

**Tasks**:
- Unit tests for components
- Integration tests for stores
- API service tests
- E2E tests for critical flows

### 6.2 Error Handling
**Duration**: 1-2 days

**Features**:
- Global error handler
- API error messages
- Network error handling
- Retry mechanisms
- User-friendly error messages

### 6.3 Loading States
**Duration**: 1 day

**Features**:
- Skeleton loaders
- Progress indicators
- Loading spinners
- Optimistic updates

### 6.4 Accessibility
**Duration**: 2 days

**Features**:
- ARIA labels
- Keyboard navigation
- Screen reader support
- Focus management
- Color contrast

---

## API Endpoints Summary

### News Endpoints
| Method | Endpoint | Description | Phase |
|--------|----------|-------------|-------|
| GET | `/api/v1/news/feed` | Get paginated news feed | 3.2 |
| GET | `/api/v1/news/{id}` | Get single article | 3.2 |
| GET | `/api/v1/news/search` | Semantic search | 3.2 |
| GET | `/api/v1/news/breaking` | Get breaking news | 3.4 |
| GET | `/api/v1/news/breaking/latest` | Get latest breaking news | 3.4 |

### Verification Endpoints
| Method | Endpoint | Description | Phase |
|--------|----------|-------------|-------|
| POST | `/api/v1/news/verify` | Verify news article | 3.3 |
| GET | `/api/v1/news/verify/{id}` | Get verification result | 3.3 |

### Analytics Endpoints
| Method | Endpoint | Description | Phase |
|--------|----------|-------------|-------|
| GET | `/api/v1/analytics/stats` | Dashboard statistics | 3.5 |
| GET | `/api/v1/analytics/trends` | Trending topics | 3.5 |
| GET | `/api/v1/analytics/sentiment` | Sentiment analysis | 3.5 |
| GET | `/api/v1/analytics/categories` | Category distribution | 3.5 |
| GET | `/api/v1/analytics/trend-chart` | Trend chart data | 3.5 |

### WebSocket
| Type | Endpoint | Description | Phase |
|------|----------|-------------|-------|
| WS | `/ws/news/stream` | Real-time updates | 3.6 |

### System Endpoints (Optional for Admin)
| Method | Endpoint | Description | Phase |
|--------|----------|-------------|-------|
| GET | `/api/v1/system/scheduler/status` | Scheduler status | 4.1 |
| POST | `/api/v1/system/scheduler/trigger-fetch` | Trigger manual fetch | 4.1 |
| GET | `/api/v1/system/processing/status/{id}` | Article processing status | 4.2 |

---

## JavaScript Data Structures

**Note**: In JavaScript, use JSDoc comments for type documentation. Define data structures in `src/constants/` files with JSDoc comments.

### Article Structure
```javascript
/**
 * @typedef {Object} Article
 * @property {string} id - Article ID
 * @property {string} title - Article title
 * @property {string} source - News source
 * @property {string} category - Article category
 * @property {string} timestamp - Relative time (e.g., "2 min ago")
 * @property {number} credibilityScore - Credibility score (0-100)
 * @property {"positive"|"neutral"|"negative"} sentiment - Article sentiment
 * @property {boolean} [isBreaking] - Whether article is breaking news
 * @property {boolean} [isTrending] - Whether article is trending
 * @property {string} summary - Article summary
 * @property {string} [imageUrl] - Article image URL
 * @property {string} [articleUrl] - Full article URL
 */
```

### VerificationResult Structure
```javascript
/**
 * @typedef {Object} VerificationResult
 * @property {number} score - Verification score (0-100)
 * @property {"credible"|"suspicious"|"fake"} verdict - Verification verdict
 * @property {number} confidence - Confidence level (0-100)
 * @property {VerificationFactor[]} factors - Verification factors
 * @property {VerificationSource[]} sources - Cross-reference sources
 * @property {string} summary - Verification summary
 */

/**
 * @typedef {Object} VerificationFactor
 * @property {string} name - Factor name
 * @property {"pass"|"warning"|"fail"} status - Factor status
 * @property {string} detail - Factor details
 */

/**
 * @typedef {Object} VerificationSource
 * @property {string} name - Source name
 * @property {string} url - Source URL
 * @property {number} match - Match score (0-100)
 */
```

### Analytics Structures
```javascript
/**
 * @typedef {Object} StatsCard
 * @property {string} label - Stat label
 * @property {string} value - Formatted value
 * @property {string} change - Percentage change
 * @property {"up"|"down"} trend - Trend direction
 */

/**
 * @typedef {Object} TrendingTopic
 * @property {number} id - Topic ID
 * @property {string} name - Topic name
 * @property {number} mentions - Mention count
 * @property {string} change - Percentage change
 * @property {"positive"|"neutral"|"negative"} sentiment - Topic sentiment
 * @property {boolean} isHot - Whether topic is hot
 */

/**
 * @typedef {Object} SentimentAnalysis
 * @property {Object} overall - Overall sentiment breakdown
 * @property {number} overall.positive - Positive count
 * @property {number} overall.neutral - Neutral count
 * @property {number} overall.negative - Negative count
 * @property {"up"|"down"} overall.trend - Trend direction
 * @property {string} overall.change - Percentage change
 * @property {Array} topics - Sentiment by topic
 */

/**
 * @typedef {Object} CategoryData
 * @property {string} name - Category name
 * @property {number} value - Category value
 * @property {string} [color] - Category color
 */

/**
 * @typedef {Object} TrendDataPoint
 * @property {string} time - Time string
 * @property {number} credible - Credible count
 * @property {number} fake - Fake count
 * @property {number} neutral - Neutral count
 */

/**
 * @typedef {Object} BreakingNews
 * @property {number} id - Breaking news ID
 * @property {string} title - News title
 * @property {"critical"|"high"|"medium"} priority - Priority level
 * @property {string} time - Time string
 * @property {string} source - News source
 * @property {number} credibility - Credibility score
 */
```

---

## Implementation Timeline

### Phase 1: Foundation (Week 1)
- ✅ Project setup
- ✅ API client setup
- ✅ Data structures & constants (JSDoc)

### Phase 2: Core Components (Weeks 2-4)
- ✅ News Feed Components (Week 2)
- ✅ Verification Components (Week 3)
- ✅ Analytics Components (Week 4)

### Phase 3: Real-time Features (Week 5)
- ✅ WebSocket integration
- ✅ Real-time updates

### Phase 4: Pages & Routing (Week 6)
- ✅ Dashboard page
- ✅ News Feed page
- ✅ Verification page
- ✅ Article Detail page

### Phase 5: Advanced Features (Week 7)
- ✅ Search functionality
- ✅ Filtering & sorting
- ✅ Responsive design
- ✅ Performance optimization

### Phase 6: Testing & Polish (Week 8)
- ✅ Component testing
- ✅ Error handling
- ✅ Loading states
- ✅ Accessibility

**Total Duration**: 8 weeks

---

## Dependencies to Install

```bash
npm install vue@^3.5.24 vue-router@^4.2.5 pinia@^2.1.7 axios@^1.6.0
npm install -D @vitejs/plugin-vue vite@^7.2.4
npm install chart.js vue-chartjs  # For charts (optional)
npm install @vueuse/core  # For composables
```

---

## Environment Configuration

Create `.env` file:
```env
VITE_API_BASE_URL=http://localhost:8000
VITE_WS_URL=ws://localhost:8000
VITE_APP_TITLE=News & Media Intelligence Platform
```

---

## Next Steps

1. **Start with Phase 1**: Set up project structure and dependencies
2. **Implement API clients**: Create service layer for all endpoints
3. **Build components incrementally**: Start with NewsCard, then build up
4. **Integrate WebSocket**: Add real-time features after core components
5. **Test thoroughly**: Test each component and integration
6. **Optimize**: Add performance optimizations and polish

---

## Notes

- All API endpoints match backend Phase 3 implementation
- JavaScript data structures (with JSDoc) match backend Pydantic schemas
- Use JSDoc comments for type documentation in JavaScript files
- WebSocket integration provides real-time updates
- Responsive design ensures mobile compatibility
- Error handling is critical for production use
- Performance optimization is important for large datasets
- Consider using JSDoc for better IDE support and type checking

---

**Status**: Ready for implementation
**Last Updated**: 2025-01-XX

