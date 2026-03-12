# SIEVE — AI-Driven Bot Detection Engine

```
 ███████╗██╗███████╗██╗   ██╗███████╗
 ██╔════╝██║██╔════╝██║   ██║██╔════╝
 ███████╗██║█████╗  ██║   ██║█████╗
 ╚════██║██║██╔══╝  ╚██╗ ██╔╝██╔══╝
 ███████║██║███████╗ ╚████╔╝ ███████╗
 ╚══════╝╚═╝╚══════╝  ╚═══╝  ╚══════╝
```

A multi-layered ML pipeline that detects automated (bot) accounts on social platforms with **~97% ROC-AUC** on benchmark datasets.

---

## Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                        SIEVE PIPELINE                               │
│                                                                     │
│  Platform API                                                       │
│      │                                                              │
│      ▼                                                              │
│  ┌──────────────────────┐                                           │
│  │   Feature Extractor  │  ← RawProfile → 27-dim FeatureVector      │
│  │  (extractor.py)      │                                           │
│  └──────────┬───────────┘                                           │
│             │                                                       │
│             ▼                                                       │
│  ┌──────────────────────┐                                           │
│  │   RobustScaler       │  ← Handles outliers better than MinMax    │
│  └──────────┬───────────┘                                           │
│             │                                                       │
│             ▼                                                       │
│  ┌──────────────────────┐                                           │
│  │      SMOTE           │  ← Synthetic minority oversampling        │
│  │  (train time only)   │     for class imbalance                   │
│  └──────────┬───────────┘                                           │
│             │                                                       │
│             ▼                                                       │
│  ┌──────────────────────┐     ┌───────────────────────┐             │
│  │   XGBoost Classifier │────▶│  SHAP Explainer        │            │
│  │   (400 estimators)   │     │  (TreeExplainer)       │            │
│  └──────────┬───────────┘     └───────────────────────┘             │
│             │                                                       │
│             ▼                                                       │
│  ┌──────────────────────┐                                           │
│  │  PredictionResult    │                                           │
│  │  - bot_probability   │                                           │
│  │  - verdict           │                                           │
│  │  - risk_tier         │                                           │
│  │  - top_signals       │                                           │
│  └──────────┬───────────┘                                           │
│             │                                                       │
│    ┌────────┴────────┐                                              │
│    ▼                 ▼                                              │
│  FastAPI          Streamlit                                         │
│  REST API         Dashboard                                         │
└─────────────────────────────────────────────────────────────────────┘
```

---

## Features (27 dimensions)

| Category   | Features |
|------------|----------|
| Metadata   | account_age_days, ff_ratio, bio_length, name_digit_ratio, has_profile_image, is_verified |
| Activity   | posts_per_day, retweet_ratio, url_ratio, hashtag_ratio, mention_ratio, reply_ratio |
| Behavioral | inter_arrival_mean/std/cv, post_hour_entropy, night_post_ratio |
| Content    | avg_text_len, unique_word_ratio, avg_hashtags, avg_urls, duplicate_text_ratio |

---

## Quickstart

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Train (generates synthetic data automatically if no CSV provided)
python src/models/train.py

# 3. Start the API
uvicorn src.api.main:app --port 8000 --reload

# 4. Launch analyst dashboard
streamlit run src/monitoring/dashboard.py
```

### API Example

```bash
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{
    "profile_id": "user_99999",
    "features": {
      "account_age_days": 12,
      "followers_count": 3,
      "following_count": 6200,
      "ff_ratio": 0.0005,
      "posts_per_day": 80,
      "url_ratio": 0.95,
      "inter_arrival_std": 10,
      "bio_length": 0,
      "has_profile_image": 0,
      "duplicate_text_ratio": 0.7
    }
  }'
```

Response:
```json
{
  "profile_id": "user_99999",
  "bot_probability": 0.9871,
  "verdict": "BOT",
  "risk_tier": "CRITICAL",
  "top_signals": [
    { "feature": "url_ratio",          "value": 0.95,  "shap": 0.8213, "direction": "increases_bot_risk" },
    { "feature": "ff_ratio",           "value": 0.0005,"shap": 0.7891, "direction": "increases_bot_risk" },
    { "feature": "inter_arrival_std",  "value": 10.0,  "shap": 0.6120, "direction": "increases_bot_risk" },
    { "feature": "has_profile_image",  "value": 0.0,   "shap": 0.4390, "direction": "increases_bot_risk" },
    { "feature": "duplicate_text_ratio","value":0.7,   "shap": 0.3810, "direction": "increases_bot_risk" }
  ],
  "latency_ms": 4.2
}
```

---

## Docker

```bash
docker build -t sieve-bot-detector .
docker run -p 8000:8000 -v $(pwd)/models:/app/models sieve-bot-detector
```

---

## Monitoring

The drift monitor watches for:
- **Feature drift** (KS test per feature, p < 0.05 threshold)
- **Score drift** (mean bot probability spikes → coordinated campaign)
- **Data quality** (null spikes, volume drops)

```bash
python src/monitoring/drift.py
```

---

## Using a Real Dataset

Replace synthetic generation with the [Cresci-2017 Twitter Bot Dataset](https://botometer.osome.iu.edu/bot-repository/):

```python
from features.extractor import FeatureExtractor
import pandas as pd

# Load cresci CSV → map columns → extract features
extractor = FeatureExtractor()
df = extractor.extract_dataframe(profiles, labels)
df.to_csv("data/processed/features.csv", index=False)

# Then train
python src/models/train.py --data data/processed/features.csv
```

---

## File Structure

```
bot-detector/
├── src/
│   ├── features/
│   │   ├── extractor.py         ← Feature engineering (27 features)
│   │   └── synthetic_data.py    ← Synthetic bot/human generators
│   ├── models/
│   │   ├── train.py             ← Full ML training pipeline
│   │   └── predict.py           ← Inference + SHAP explanations
│   ├── api/
│   │   └── main.py              ← FastAPI REST service
│   └── monitoring/
│       ├── drift.py             ← Evidently drift detection
│       └── dashboard.py         ← Streamlit analyst UI
├── models/
│   └── xgb_bot_detector.pkl     ← Serialized model (after training)
├── data/
│   └── processed/features.csv   ← Feature matrix
├── reports/
│   ├── figures/                 ← SHAP plots, confusion matrix, ROC
│   └── drift/                   ← Evidently HTML reports
├── Dockerfile
└── requirements.txt
```
