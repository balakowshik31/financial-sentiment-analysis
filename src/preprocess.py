"""
Text Preprocessing Pipeline for Financial News Sentiment Analysis.

This module handles:
- Text cleaning and normalization
- Tokenization
- Stop-word removal
- TF-IDF Vectorization
"""

import re
import string
import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import train_test_split
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from nltk.stem import WordNetLemmatizer
import joblib
import os

# Download required NLTK resources
nltk.download("punkt", quiet=True)
nltk.download("punkt_tab", quiet=True)
nltk.download("stopwords", quiet=True)
nltk.download("wordnet", quiet=True)

# Initialize components
lemmatizer = WordNetLemmatizer()
STOP_WORDS = set(stopwords.words("english"))

# Financial domain-specific stop words to remove
FINANCIAL_STOP_WORDS = {"reuters", "ap", "bloomberg", "cnbc", "source", "report", "said"}
ALL_STOP_WORDS = STOP_WORDS.union(FINANCIAL_STOP_WORDS)

# Financial sentiment-relevant words to keep even if they are stop words
KEEP_WORDS = {"up", "down", "above", "below", "over", "under", "no", "not", "more", "less"}
FILTERED_STOP_WORDS = ALL_STOP_WORDS - KEEP_WORDS


def clean_text(text):
    """Clean and normalize text data."""
    if not isinstance(text, str):
        return ""

    # Convert to lowercase
    text = text.lower()

    # Remove URLs
    text = re.sub(r"http\S+|www\S+|https\S+", "", text)

    # Remove email addresses
    text = re.sub(r"\S+@\S+", "", text)

    # Remove special characters and digits (keep $ for financial context)
    text = re.sub(r"[^a-zA-Z\s$%]", " ", text)

    # Remove extra whitespace
    text = re.sub(r"\s+", " ", text).strip()

    return text


def tokenize_and_process(text):
    """Tokenize, remove stop words, and lemmatize text."""
    # Tokenize
    tokens = word_tokenize(text)

    # Remove stop words & lemmatize
    processed_tokens = [
        lemmatizer.lemmatize(token)
        for token in tokens
        if token not in FILTERED_STOP_WORDS
        and len(token) > 1
        and token not in string.punctuation
    ]

    return " ".join(processed_tokens)


def preprocess_pipeline(text):
    """Full preprocessing pipeline: clean → tokenize → process."""
    cleaned = clean_text(text)
    processed = tokenize_and_process(cleaned)
    return processed


def load_and_preprocess_data(data_path, test_size=0.2, random_state=42):
    """
    Load dataset and apply full preprocessing pipeline.

    Returns:
        X_train, X_test: TF-IDF vectorized features
        y_train, y_test: Sentiment labels
        vectorizer: Fitted TF-IDF vectorizer
        df: Preprocessed DataFrame
    """
    print("📂 Loading dataset...")
    df = pd.read_csv(data_path)
    print(f"   Dataset shape: {df.shape}")
    print(f"   Sentiment distribution:\n{df['sentiment'].value_counts().to_string()}\n")

    # Apply preprocessing
    print("🔧 Preprocessing text data...")
    df["processed_text"] = df["text"].apply(preprocess_pipeline)

    # Remove empty rows after preprocessing
    df = df[df["processed_text"].str.len() > 0].reset_index(drop=True)

    # Split data
    X_train_text, X_test_text, y_train, y_test = train_test_split(
        df["processed_text"],
        df["sentiment"],
        test_size=test_size,
        random_state=random_state,
        stratify=df["sentiment"],
    )

    print(f"   Training samples: {len(X_train_text)}")
    print(f"   Testing samples: {len(X_test_text)}")

    # TF-IDF Vectorization
    print("\n📊 Applying TF-IDF Vectorization...")
    vectorizer = TfidfVectorizer(
        max_features=10000,
        ngram_range=(1, 2),  # Unigrams and bigrams
        min_df=2,
        max_df=0.95,
        sublinear_tf=True,
    )

    X_train = vectorizer.fit_transform(X_train_text)
    X_test = vectorizer.transform(X_test_text)

    print(f"   Vocabulary size: {len(vectorizer.vocabulary_)}")
    print(f"   Feature matrix shape: {X_train.shape}")

    # Save vectorizer
    models_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "models")
    os.makedirs(models_dir, exist_ok=True)
    vectorizer_path = os.path.join(models_dir, "tfidf_vectorizer.pkl")
    joblib.dump(vectorizer, vectorizer_path)
    print(f"   💾 Vectorizer saved → {vectorizer_path}")

    return X_train, X_test, y_train, y_test, vectorizer, df


if __name__ == "__main__":
    data_path = os.path.join(
        os.path.dirname(os.path.dirname(__file__)), "data", "financial_news.csv"
    )
    X_train, X_test, y_train, y_test, vectorizer, df = load_and_preprocess_data(data_path)
    print("\n✅ Preprocessing complete!")
    print(f"\nSample processed texts:")
    for i in range(3):
        print(f"  [{df.iloc[i]['sentiment']}] {df.iloc[i]['processed_text'][:100]}...")
