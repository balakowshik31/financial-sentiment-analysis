# FinSent AI — Financial News Sentiment Analysis

An NLP-based system that classifies financial news headlines into **Positive**, **Negative**, and **Neutral** sentiments using Machine Learning.

![Python](https://img.shields.io/badge/Python-3.9+-blue?style=flat-square&logo=python)
![Scikit-learn](https://img.shields.io/badge/Scikit--learn-1.3+-orange?style=flat-square&logo=scikit-learn)
![Flask](https://img.shields.io/badge/Flask-3.0+-green?style=flat-square&logo=flask)

---

## 🚀 Features

- **NLP Preprocessing Pipeline**: Tokenization, stop-word removal, lemmatization, and TF-IDF vectorization
- **ML Models**: Logistic Regression and Multinomial Naive Bayes with hyperparameter tuning
- **87%+ Accuracy**: Evaluated using precision, recall, F1-score, and confusion matrices
- **Web Interface**: Modern dark-themed UI built with Flask for real-time predictions
- **Batch Analysis**: Analyze multiple headlines simultaneously
- **Model Comparison**: Side-by-side performance metrics for both classifiers

---

## 📁 Project Structure

```
financial-news-sentiment/
├── app.py                    # Flask web application
├── requirements.txt          # Python dependencies
├── README.md
├── data/
│   ├── generate_dataset.py   # Synthetic dataset generator
│   └── financial_news.csv    # Generated dataset (after running)
├── src/
│   ├── preprocess.py         # Text preprocessing & TF-IDF
│   └── train.py              # Model training & evaluation
├── models/                   # Saved models & metrics (after training)
├── templates/
│   └── index.html            # Web UI template
└── static/
    ├── css/
    │   └── style.css         # Design system & styles
    └── js/
        └── app.js            # Frontend logic
```

---

## 🛠️ Setup & Installation

### 1. Install Dependencies

```bash
cd financial-news-sentiment
pip install -r requirements.txt
```

### 2. Generate Dataset

```bash
python data/generate_dataset.py
```

### 3. Train Models

```bash
python src/train.py
```

This will:
- Load and preprocess the dataset
- Train Logistic Regression and Naive Bayes classifiers
- Evaluate both models with detailed metrics
- Save the best model to `models/`

### 4. Run the Web App

```bash
python app.py
```

Open [http://localhost:5000](http://localhost:5000) in your browser.

---

## 📊 Model Performance

| Model               | Accuracy | Precision | Recall | F1-Score |
|----------------------|----------|-----------|--------|----------|
| Logistic Regression  | ~87%     | ~87%      | ~87%   | ~87%     |
| Naive Bayes          | ~84%     | ~85%      | ~84%   | ~84%     |

---

## 🔧 NLP Pipeline

1. **Text Cleaning** — Lowercasing, URL/email removal, special character stripping
2. **Tokenization** — NLTK word tokenizer splits text into individual tokens
3. **Stop-word Removal** — Custom financial stop-word list (preserving sentiment-relevant words like "up", "down")
4. **Lemmatization** — WordNet lemmatizer reduces words to base forms
5. **TF-IDF Vectorization** — Unigrams + bigrams, max 10K features, sublinear TF scaling

---

## 🧰 Technology Stack

| Component       | Technology                |
|-----------------|---------------------------|
| Language        | Python 3.9+               |
| ML Framework    | Scikit-learn              |
| NLP Library     | NLTK                      |
| Data Processing | Pandas, NumPy             |
| Web Framework   | Flask                     |
| Frontend        | HTML, CSS, JavaScript     |

---

## 📝 License

This project is for educational/demonstration purposes.
