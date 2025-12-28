import React from 'react'
import { NewsFeed as NewsFeedComponent } from '../components/news'
import './NewsFeed.css'

function NewsFeed() {
  return (
    <div className="news-feed-page">
      <div className="page-header">
        <h2>News Feed</h2>
        <p>Browse and filter news articles</p>
      </div>
      
      <NewsFeedComponent 
        itemsPerPage={20}
        enableInfiniteScroll={true}
      />
    </div>
  )
}

export default NewsFeed
