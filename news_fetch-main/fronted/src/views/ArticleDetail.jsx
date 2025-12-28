import React from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { ArticleDetail as ArticleDetailComponent } from '../components/news'
import './ArticleDetail.css'

function ArticleDetail() {
  const { id } = useParams()
  const navigate = useNavigate()

  const handleClose = () => {
    navigate('/news')
  }

  if (!id) {
    return (
      <div className="article-detail-page-error">
        <p>Article ID is required</p>
        <button onClick={() => navigate('/news')}>Go to News Feed</button>
      </div>
    )
  }

  return (
    <div className="article-detail-page">
      <ArticleDetailComponent 
        articleId={id}
        onClose={handleClose}
      />
    </div>
  )
}

export default ArticleDetail
