import React from 'react'
import Upload from './components/Upload'

export default function App(){
  return (
    <div style={{maxWidth:900, margin:'2rem auto', fontFamily:'Arial, sans-serif'}}>
      <h1>Customer Feedback Sentiment Dashboard</h1>
      <Upload />
    </div>
  )
}
