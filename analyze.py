import psycopg2
import pandas as pd
import numpy as np
from collections import Counter
import re
import matplotlib.pyplot as plt
from wordcloud import WordCloud
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.cluster import KMeans
from sklearn.decomposition import LatentDirichletAllocation
from sklearn.preprocessing import StandardScaler
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from nltk.stem import WordNetLemmatizer
import warnings
warnings.filterwarnings('ignore')

nltk.download('punkt', quiet=True)
nltk.download('punkt_tab', quiet=True)
nltk.download('stopwords', quiet=True)
nltk.download('wordnet', quiet=True)

conn = psycopg2.connect(
    host="localhost",
    database="twitter_db"
)

query = """
SELECT id, topic, sentiment, text 
FROM tweets 
WHERE text IS NOT NULL AND text != ''
"""
df = pd.read_sql_query(query, conn)
conn.close()

print(f"Total tweets: {len(df)}")
print(f"Sentiment distribution:\n{df['sentiment'].value_counts()}")
print(f"Topic distribution:\n{df['topic'].value_counts()}")

stop_words = set(stopwords.words('english'))
lemmatizer = WordNetLemmatizer()

def preprocess_text(text):
    text = str(text).lower()
    text = re.sub(r'http\S+|www\S+|https\S+', '', text, flags=re.MULTILINE)
    text = re.sub(r'@\w+|#\w+', '', text)
    text = re.sub(r'[^a-z\s]', '', text)
    tokens = word_tokenize(text)
    tokens = [lemmatizer.lemmatize(token) for token in tokens if token not in stop_words and len(token) > 2]
    return ' '.join(tokens)

df['processed_text'] = df['text'].apply(preprocess_text)
df = df[df['processed_text'].str.len() > 10]

all_text = ' '.join(df['processed_text'].tolist())
word_freq = Counter(all_text.split())

plt.figure(figsize=(15, 5))

plt.subplot(1, 3, 1)
wordcloud = WordCloud(width=800, height=400, background_color='white', max_words=100).generate_from_frequencies(word_freq)
plt.imshow(wordcloud, interpolation='bilinear')
plt.axis('off')
plt.title('Word Cloud')

plt.subplot(1, 3, 2)
sentiment_counts = df['sentiment'].value_counts()
plt.bar(sentiment_counts.index, sentiment_counts.values, color=['green', 'red', 'gray'])
plt.title('Sentiment Distribution')
plt.ylabel('Count')

plt.subplot(1, 3, 3)
top_topics = df['topic'].value_counts().head(10)
plt.barh(range(len(top_topics)), top_topics.values)
plt.yticks(range(len(top_topics)), top_topics.index)
plt.title('Top 10 Topics')
plt.xlabel('Count')

plt.tight_layout()
plt.savefig('analysis_overview.png', dpi=300, bbox_inches='tight')
print("Saved: analysis_overview.png")

vectorizer = TfidfVectorizer(max_features=1000, min_df=5, max_df=0.7)
tfidf_matrix = vectorizer.fit_transform(df['processed_text'])

n_clusters = 5
kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
clusters = kmeans.fit_predict(tfidf_matrix)
df['cluster'] = clusters

print(f"\nCluster distribution:")
print(df['cluster'].value_counts().sort_index())

for i in range(n_clusters):
    cluster_texts = df[df['cluster'] == i]['processed_text']
    cluster_words = ' '.join(cluster_texts.tolist())
    cluster_freq = Counter(cluster_words.split())
    top_words = [word for word, _ in cluster_freq.most_common(10)]
    print(f"\nCluster {i} top words: {', '.join(top_words)}")

n_topics = 5
lda = LatentDirichletAllocation(n_components=n_topics, random_state=42, max_iter=10)
lda.fit(tfidf_matrix)

feature_names = vectorizer.get_feature_names_out()
print(f"\nLDA Topics:")
for topic_idx, topic in enumerate(lda.components_):
    top_words_idx = topic.argsort()[-10:][::-1]
    top_words = [feature_names[i] for i in top_words_idx]
    print(f"Topic {topic_idx}: {', '.join(top_words)}")

topic_distributions = lda.transform(tfidf_matrix)
df['dominant_topic'] = topic_distributions.argmax(axis=1)

plt.figure(figsize=(15, 10))

for sentiment in df['sentiment'].unique():
    sentiment_texts = df[df['sentiment'] == sentiment]['processed_text']
    if len(sentiment_texts) > 0:
        sentiment_words = ' '.join(sentiment_texts.tolist())
        wordcloud = WordCloud(width=400, height=300, background_color='white', max_words=50).generate(sentiment_words)
        plt.subplot(2, 3, list(df['sentiment'].unique()).index(sentiment) + 1)
        plt.imshow(wordcloud, interpolation='bilinear')
        plt.axis('off')
        plt.title(f'{sentiment} Sentiment Word Cloud')

plt.tight_layout()
plt.savefig('sentiment_wordclouds.png', dpi=300, bbox_inches='tight')
print("Saved: sentiment_wordclouds.png")

cluster_sentiment = pd.crosstab(df['cluster'], df['sentiment'])
print(f"\nCluster-Sentiment Cross-tabulation:")
print(cluster_sentiment)

topic_sentiment = pd.crosstab(df['dominant_topic'], df['sentiment'])
print(f"\nTopic-Sentiment Cross-tabulation:")
print(topic_sentiment)

plt.figure(figsize=(12, 5))

plt.subplot(1, 2, 1)
cluster_sentiment.plot(kind='bar', stacked=True, ax=plt.gca())
plt.title('Cluster-Sentiment Distribution')
plt.xlabel('Cluster')
plt.ylabel('Count')
plt.legend(title='Sentiment')
plt.xticks(rotation=0)

plt.subplot(1, 2, 2)
topic_sentiment.plot(kind='bar', stacked=True, ax=plt.gca())
plt.title('Topic-Sentiment Distribution')
plt.xlabel('Topic')
plt.ylabel('Count')
plt.legend(title='Sentiment')
plt.xticks(rotation=0)

plt.tight_layout()
plt.savefig('cluster_topic_analysis.png', dpi=300, bbox_inches='tight')
print("Saved: cluster_topic_analysis.png")

print("\nAnalysis complete!")

