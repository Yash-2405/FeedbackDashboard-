from sklearn.feature_extraction.text import CountVectorizer
from sklearn.decomposition import LatentDirichletAllocation
import numpy as np

def extract_topics(feedback_list, num_topics=3):
    texts = [t for t in feedback_list if isinstance(t, str) and t.strip()!='']
    if len(texts) == 0:
        return []
    vectorizer = CountVectorizer(stop_words='english', max_features=5000)
    X = vectorizer.fit_transform(texts)
    lda = LatentDirichletAllocation(n_components=min(num_topics, max(1, X.shape[1]//5)), random_state=42)
    lda.fit(X)
    feature_names = vectorizer.get_feature_names_out()
    topics = []
    for topic_idx, topic in enumerate(lda.components_):
        top_indices = topic.argsort()[-6:][::-1]
        top_words = [feature_names[i] for i in top_indices if i < len(feature_names)]
        topics.append(', '.join(top_words))
    return topics
