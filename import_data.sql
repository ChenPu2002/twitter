CREATE DATABASE twitter_db;

\c twitter_db;

CREATE TABLE tweets (
    id INTEGER,
    topic VARCHAR(100),
    sentiment VARCHAR(20),
    text TEXT
);

\copy tweets(id, topic, sentiment, text) FROM 'twitter_training.csv' WITH (FORMAT csv, HEADER false, QUOTE '"');

CREATE INDEX idx_sentiment ON tweets(sentiment);
CREATE INDEX idx_topic ON tweets(topic);

