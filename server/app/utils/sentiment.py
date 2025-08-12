from textblob import TextBlob
import nltk
try:
    nltk.data.find('tokenizers/punkt')
except:
    nltk.download('punkt')

def analyze_sentiment(text):
    if not isinstance(text, str) or text.strip()=='':
        return 'Neutral'
    blob = TextBlob(text)
    polarity = blob.sentiment.polarity
    if polarity > 0.05:
        return 'Positive'
    elif polarity < -0.05:
        return 'Negative'
    else:
        return 'Neutral'
