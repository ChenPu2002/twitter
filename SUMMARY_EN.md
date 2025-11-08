# Twitter Data Analysis Detailed Summary Report

## 1. Project Overview

This project conducts comprehensive natural language processing analysis on Twitter training data, combining PostgreSQL database storage with Python data analysis techniques. Utilizing multiple NLP methods including word cloud visualization, LDA topic modeling, and K-means clustering, the analysis deeply explores patterns, topics, and sentiment characteristics within tweet data.

## 2. Data Overview

### 2.1 Dataset Scale
- **Total Tweets**: 74,682 records
- **Valid Analysis Data**: 73,996 records (after filtering empty texts)
- **Data Fields**: ID, Topic, Sentiment, Text

### 2.2 Sentiment Distribution
According to database statistics, tweet sentiment distribution is as follows:
- **Negative Sentiment**: 22,542 tweets (30.5%)
- **Positive Sentiment**: 20,832 tweets (28.2%)
- **Neutral Sentiment**: 18,318 tweets (24.8%)
- **Irrelevant Content**: 12,990 tweets (17.6%)

### 2.3 Topic Distribution
The dataset covers 32 different topics, primarily including:
- Gaming: LeagueOfLegends, CallOfDuty, Dota2, ApexLegends, etc.
- Tech Companies: Microsoft, Facebook, Google, Amazon, etc.
- Others: Verizon, Johnson&Johnson, etc.

Top 10 popular topics include: MaddenNFL, TomClancysRainbowSix, Microsoft, LeagueOfLegends, CallOfDuty, etc., with approximately 2,300-2,400 tweets per topic.

## 3. Analysis Methods

### 3.1 Data Preprocessing
Text preprocessing pipeline includes:
1. **Case Conversion**: Convert to lowercase
2. **URL Cleaning**: Remove all HTTP/HTTPS links
3. **Social Media Tag Cleaning**: Remove @mentions and #hashtags
4. **Punctuation Processing**: Remove all non-alphabetic characters
5. **Tokenization**: Use NLTK for English word tokenization
6. **Lemmatization**: Use WordNetLemmatizer for word normalization
7. **Stop Word Filtering**: Remove English stop words
8. **Length Filtering**: Retain texts longer than 10 characters

### 3.2 Word Cloud Analysis
- **Global Word Cloud**: Generate overall word cloud based on word frequency statistics from all tweets
- **Sentiment Word Clouds**: Generate separate word clouds for four sentiment categories, revealing vocabulary characteristics under different sentiments
- **Visualization Parameters**: Word clouds display maximum 100 high-frequency words with white background

### 3.3 K-means Clustering Analysis
- **Feature Extraction**: Use TF-IDF vectorization to extract 1000 most important feature words
- **Parameter Settings**:
  - min_df=5: Word frequency must appear at least 5 times
  - max_df=0.7: Document frequency not exceeding 70%
- **Number of Clusters**: 5 clusters
- **Algorithm**: K-means clustering with random seed 42, 10 initializations

### 3.4 LDA Topic Modeling
- **Number of Topics**: 5 latent topics
- **Algorithm**: Latent Dirichlet Allocation (LDA)
- **Iterations**: 10 iterations
- **Output**: Top 10 keywords for each topic

## 4. Analysis Results

### 4.1 Overall Analysis Overview

![Analysis Overview](pic/analysis_overview.png)

This figure displays analysis results across three key dimensions:

**Left - Word Cloud**: Shows the most frequently occurring words in the dataset, with word size reflecting frequency. High-frequency words include "game", "like", "get", "play", etc., reflecting the high proportion of gaming-related content in the dataset.

**Middle - Sentiment Distribution Bar Chart**: Clearly displays the quantity distribution of four sentiment categories. Negative sentiment has the highest proportion, followed by positive sentiment, with neutral sentiment and irrelevant content relatively less.

**Right - Top Topics Horizontal Bar Chart**: Shows the tweet count distribution of top 10 topics, revealing that gaming topics (such as LeagueOfLegends, CallOfDuty) dominate.

### 4.2 Clustering Analysis Results

Through K-means clustering, we divided 73,996 tweets into 5 clusters:

**Cluster 0** (7,431 tweets, 10.0%)
- **Feature Words**: game, play, like, get, year, one, time, love, really, played
- **Characteristics**: General gaming content discussing game experiences and gameplay

**Cluster 1** (1,428 tweets, 1.9%)
- **Feature Words**: johnson, powder, baby, vaccine, covid, stop, trial, selling, canada, company
- **Characteristics**: Johnson & Johnson related content involving vaccines, COVID-19, etc.

**Cluster 2** (2,234 tweets, 3.0%)
- **Feature Words**: cant, wait, game, get, play, see, like, even, shit, one
- **Characteristics**: Expressing anticipation and urgency, containing more colloquial expressions

**Cluster 3** (2,802 tweets, 3.8%)
- **Feature Words**: good, game, like, really, time, one, get, look, feel, got
- **Characteristics**: Positive gaming experience sharing, expressing satisfaction and positive feelings

**Cluster 4** (53,586 tweets, 72.4%)
- **Feature Words**: like, get, one, time, love, new, really, people, play, see
- **Characteristics**: Largest cluster containing general social media content with relatively generic vocabulary

### 4.3 LDA Topic Modeling Results

Through LDA topic modeling, 5 latent topics were identified:

**Topic 0**: Gaming platforms
- **Keywords**: game, xbox, player, battlefield, look, series, fuck, like, new, see
- **Interpretation**: Mainly discussing gaming platforms and hardware, such as Xbox, Battlefield series

**Topic 1**: Streaming and entertainment
- **Keywords**: home, depot, cant, live, good, borderland, stream, fun, wait, miss
- **Interpretation**: Involving live streaming, entertainment, and daily life content

**Topic 2**: Company/product mentions
- **Keywords**: johnson, happy, best, gta, really, thank, dota, stop, time, would
- **Interpretation**: Company brand and product mentions, including Johnson & Johnson, GTA, Dota, etc.

**Topic 3**: Tech companies
- **Keywords**: dead, red, rhandlerr, amazon, redemption, google, facebook, verizon, microsoft, thanks
- **Interpretation**: Tech company related content, such as Amazon, Google, Facebook, Microsoft, etc.

**Topic 4**: Multiplayer games
- **Keywords**: game, pubg, legend, league, get, black, team, war, play, people
- **Interpretation**: Multiplayer online games, such as PUBG, League of Legends, etc.

### 4.4 Sentiment Word Cloud Analysis

![Sentiment Word Clouds](pic/sentiment_wordclouds.png)

This figure displays word clouds for four sentiment categories:

**Positive Sentiment Word Cloud**: High-frequency words include "love", "good", "great", "thank", "fun", etc., reflecting users' positive evaluations of games and products.

**Negative Sentiment Word Cloud**: Contains negative words such as "fuck", "suck", "bad", "disappointment", showing user dissatisfaction and criticism.

**Neutral Sentiment Word Cloud**: Words are relatively neutral, mostly descriptive words such as "game", "play", "time", etc.

**Irrelevant Content Word Cloud**: Words are more scattered, possibly containing content with low relevance to topics.

### 4.5 Cluster and Topic Sentiment Association Analysis

![Cluster Topic Analysis](pic/cluster_topic_analysis.png)

This figure displays the relationship between clusters/topics and sentiments through two stacked bar charts:

**Left - Cluster-Sentiment Distribution**:
- Cluster 4 (largest cluster) has relatively high proportions across all sentiment categories
- Cluster 1 (Johnson & Johnson related) is mainly concentrated in neutral and negative sentiments
- Cluster 3 (positive gaming experiences) has relatively higher proportion in positive sentiment
- Cluster 2 (anticipation emotions) has distributions in both negative and positive sentiments

**Right - Topic-Sentiment Distribution**:
- Topic 0 (gaming platforms) has relatively balanced distribution across sentiments
- Topic 1 (streaming entertainment) has higher proportion in positive sentiment
- Topic 2 (company products) has more in positive and neutral sentiments
- Topic 3 (tech companies) has relatively balanced sentiment distribution
- Topic 4 (multiplayer games) has relatively higher proportion in negative sentiment

## 5. Key Findings

### 5.1 Data Characteristics
1. **Gaming Content Dominance**: Dataset is primarily gaming-related content, reflecting the activity of gaming communities on Twitter
2. **Relatively Balanced Sentiment Distribution**: Negative, positive, and neutral sentiments are relatively evenly distributed, but negative sentiment is slightly more
3. **Topic Diversity**: 32 different topics cover multiple fields including gaming, technology, consumer products, etc.

### 5.2 Clustering Characteristics
1. **Cluster Imbalance**: Cluster 4 contains 72.4% of data, indicating most tweets share similar generic characteristics
2. **Specialized Clusters**: Cluster 1 (Johnson & Johnson related) and Cluster 2 (anticipation emotions) have fewer numbers but distinct characteristics
3. **Gaming Experience Clusters**: Both Cluster 0 and Cluster 3 focus on gaming experiences but with different sentiment tendencies

### 5.3 Topic Characteristics
1. **Prominent Gaming Topics**: Multiple topics are gaming-related, including gaming platforms, multiplayer games, etc.
2. **High Tech Company Attention**: Topic 3 specifically involves tech companies, showing user attention to these companies
3. **Brand Mentions**: Topic 2 shows users frequently mention specific brands and products

### 5.4 Sentiment Patterns
1. **Positive Sentiment**: Mostly related to gaming experiences and product satisfaction
2. **Negative Sentiment**: Contains criticism and disappointment, possibly related to product issues and service experiences
3. **Sentiment-Topic Association**: Different topics have different sentiment tendencies, such as streaming entertainment topics leaning more positive

## 6. Technical Implementation

### 6.1 Database Design
- **Database**: PostgreSQL (twitter_db)
- **Table Structure**: tweets table contains four fields: id, topic, sentiment, text
- **Index Optimization**: Created indexes on sentiment and topic fields to improve query performance

### 6.2 Technology Stack
- **Database**: PostgreSQL + psycopg2
- **Data Processing**: pandas, numpy
- **NLP Processing**: nltk (tokenization, stop words, lemmatization)
- **Feature Extraction**: scikit-learn (TF-IDF vectorization)
- **Machine Learning**: scikit-learn (K-means clustering, LDA topic modeling)
- **Visualization**: matplotlib, wordcloud

### 6.3 Performance Optimization
- Used SQL indexes to accelerate data queries
- Limited feature count (1000) during TF-IDF vectorization
- Filtered low-frequency words (min_df=5) and high-frequency words (max_df=0.7)

## 7. Conclusions

This analysis comprehensively explored Twitter tweet data through multiple NLP techniques, with main conclusions including:

1. **Content Characteristics**: Dataset is primarily gaming-related content while also covering multiple topics including tech companies and consumer products
2. **Sentiment Distribution**: Sentiment distribution is relatively balanced with slightly more negative sentiment, possibly related to user feedback and complaints
3. **Clustering Effectiveness**: 5 clusters successfully identified different types of content, including generic content, specialized topics, emotional expressions, etc.
4. **Topic Discovery**: LDA topic modeling revealed 5 latent topics covering dimensions such as gaming platforms, tech companies, multiplayer games, etc.
5. **Association Analysis**: Clear association patterns exist between clusters/topics and sentiments, with different content types having different sentiment tendencies

These findings have important value for understanding social media content characteristics, user sentiment patterns, and brand attention, and can provide references for subsequent sentiment analysis, content recommendation, brand monitoring, and other applications.

