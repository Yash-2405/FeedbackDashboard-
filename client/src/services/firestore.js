import { db } from './firebase'
import { collection, addDoc, serverTimestamp } from 'firebase/firestore'

export const saveInsightToFirestore = async (userId, filename, insight) => {
  try{
    await addDoc(collection(db, 'insights'), {
      userId, filename, insight, createdAt: serverTimestamp()
    })
  }catch(e){ console.warn('Firestore save failed', e) }
}
