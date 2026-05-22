"""
Train Sentiment Analysis and Category Classification Models for Complaints
This script trains ML models to analyze mess complaints for sentiment and category.
Models are saved in the models/ directory for use in Flask app.
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import MultinomialNB
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
import joblib
import os
from pathlib import Path
import warnings
warnings.filterwarnings('ignore')

# Create models directory if it doesn't exist
models_dir = Path(__file__).parent / 'models'
models_dir.mkdir(exist_ok=True)

print("=" * 60)
print("COMPLAINT ANALYSIS MODEL TRAINING")
print("=" * 60)

# Load dataset
print("\n[1/6] Loading dataset...")
try:
    df = pd.read_csv('datasets/complaints_dataset.csv')
    print(f"✓ Loaded {len(df)} complaints")
    print(f"   Sentiment distribution:\n{df['sentiment'].value_counts()}")
    print(f"   Category distribution:\n{df['category'].value_counts()}")
except FileNotFoundError:
    print("✗ Error: datasets/complaints_dataset.csv not found!")
    exit(1)

# ============================================
# SENTIMENT ANALYSIS MODEL
# ============================================

print("\n" + "=" * 60)
print("TRAINING SENTIMENT ANALYSIS MODEL")
print("=" * 60)

# Prepare sentiment data
print("\n[2/6] Preparing sentiment data...")
X_sentiment = df['complaint_text'].values.tolist()
y_sentiment = df['sentiment'].values.tolist()

# Split data
X_train_sent, X_test_sent, y_train_sent, y_test_sent = train_test_split(
    X_sentiment, y_sentiment, test_size=0.2, random_state=42
)

# Vectorize text - TF-IDF
print("[3/6] Vectorizing text with TF-IDF...")
sentiment_vectorizer = TfidfVectorizer(
    max_features=500,
    min_df=2,
    max_df=0.8,
    ngram_range=(1, 2),
    lowercase=True,
    stop_words='english'
)

X_train_sent_vec = sentiment_vectorizer.fit_transform(X_train_sent)
X_test_sent_vec = sentiment_vectorizer.transform(X_test_sent)
print(f"✓ Vectorizer created with {X_train_sent_vec.shape[1]} features")

# Train Logistic Regression for Sentiment
print("[4/6] Training Logistic Regression for Sentiment...")
sentiment_model = LogisticRegression(
    max_iter=200,
    random_state=42,
    solver='lbfgs'
)
sentiment_model.fit(X_train_sent_vec, y_train_sent)

# Evaluate sentiment model
y_pred_sent = sentiment_model.predict(X_test_sent_vec)
sent_accuracy = accuracy_score(y_test_sent, y_pred_sent)

print(f"\n✓ Sentiment Model Trained!")
print(f"   Accuracy: {sent_accuracy:.2%}")
print(f"\n   Classification Report:")
print(classification_report(y_test_sent, y_pred_sent))

# Save sentiment models
print("\n[5/6] Saving sentiment models...")
joblib.dump(sentiment_model, str(models_dir / 'sentiment_model.pkl'))
joblib.dump(sentiment_vectorizer, str(models_dir / 'sentiment_vectorizer.pkl'))
print(f"✓ Sentiment model saved to {models_dir / 'sentiment_model.pkl'}")
print(f"✓ Sentiment vectorizer saved to {models_dir / 'sentiment_vectorizer.pkl'}")

# ============================================
# CATEGORY CLASSIFICATION MODEL
# ============================================

print("\n" + "=" * 60)
print("TRAINING CATEGORY CLASSIFICATION MODEL")
print("=" * 60)

# Prepare category data
print("\nPreparing category data...")
X_category = df['complaint_text'].values.tolist()
y_category = df['category'].values.tolist()

# Split data
X_train_cat, X_test_cat, y_train_cat, y_test_cat = train_test_split(
    X_category, y_category, test_size=0.2, random_state=42
)

# Vectorize text for category - TF-IDF
print("Vectorizing text with TF-IDF for categories...")
category_vectorizer = TfidfVectorizer(
    max_features=500,
    min_df=2,
    max_df=0.8,
    ngram_range=(1, 2),
    lowercase=True,
    stop_words='english'
)

X_train_cat_vec = category_vectorizer.fit_transform(X_train_cat)
X_test_cat_vec = category_vectorizer.transform(X_test_cat)
print(f"✓ Vectorizer created with {X_train_cat_vec.shape[1]} features")

# Train Multinomial Naive Bayes for Category
print("Training Multinomial Naive Bayes for Category...")
category_model = MultinomialNB(alpha=1.0)
category_model.fit(X_train_cat_vec, y_train_cat)

# Evaluate category model
y_pred_cat = category_model.predict(X_test_cat_vec)
cat_accuracy = accuracy_score(y_test_cat, y_pred_cat)

print(f"\n✓ Category Model Trained!")
print(f"   Accuracy: {cat_accuracy:.2%}")
print(f"\n   Classification Report:")
print(classification_report(y_test_cat, y_pred_cat))

# Save category models
print("\n[6/6] Saving category models...")
joblib.dump(category_model, str(models_dir / 'category_model.pkl'))
joblib.dump(category_vectorizer, str(models_dir / 'category_vectorizer.pkl'))
print(f"✓ Category model saved to {models_dir / 'category_model.pkl'}")
print(f"✓ Category vectorizer saved to {models_dir / 'category_vectorizer.pkl'}")

# ============================================
# SUMMARY
# ============================================

print("\n" + "=" * 60)
print("TRAINING COMPLETE - SUMMARY")
print("=" * 60)
print(f"\n✓ Sentiment Model Accuracy:   {sent_accuracy:.2%}")
print(f"✓ Category Model Accuracy:    {cat_accuracy:.2%}")
print(f"\n✓ All models saved to: {models_dir}")
print("\nModels ready for Flask integration!")
print("=" * 60)
