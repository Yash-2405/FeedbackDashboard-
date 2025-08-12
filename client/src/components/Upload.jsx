import React, {useState} from 'react'
import { uploadFile, getAnalysis } from '../services/api'
import { saveInsightToFirestore } from '../services/firestore'
import { getAuth } from 'firebase/auth'

export default function Upload(){
  const [file, setFile] = useState(null)
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)

  const handleUpload = async () => {
    if(!file) return alert('Choose a CSV file')
    setLoading(true)
    const form = new FormData()
    form.append('file', file)
    try{
      const up = await uploadFile(form)
      const filename = up.data.filename
      const res = await getAnalysis(filename)
      setResult(res.data)
      // save to firestore (optional)
      const auth = getAuth()
      const user = auth.currentUser
      await saveInsightToFirestore(user?.uid || 'anon', filename, res.data)
    }catch(e){
      alert('Upload failed: '+e.message)
    }finally{
      setLoading(false)
    }
  }

  return (
    <div style={{background:'#fff', padding:20, borderRadius:8}}>
      <input type="file" accept='.csv' onChange={e=>setFile(e.target.files[0])} />
      <button onClick={handleUpload} disabled={loading} style={{marginLeft:10}}> {loading ? 'Processing...' : 'Upload & Analyze'}</button>

      {result && (
        <div style={{marginTop:20}}>
          <h3>Summary</h3>
          <p>Rows processed: {result.rows}</p>
          <p>Positive: {result.sentiment_counts.Positive} | Neutral: {result.sentiment_counts.Neutral} | Negative: {result.sentiment_counts.Negative}</p>
          <h4>Top Topics</h4>
          <ul>
            {result.topics.map((t,i)=>(<li key={i}>{t}</li>))}
          </ul>
          <h4>Sample processed rows</h4>
          <pre style={{maxHeight:200, overflow:'auto'}}>{JSON.stringify(result.sample_rows, null, 2)}</pre>
        </div>
      )}
    </div>
  )
}
