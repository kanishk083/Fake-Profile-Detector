"""
Retrain with a lightweight RandomForest and save with pickle.
Avoids MemoryError by using smaller model and simpler serialization.
"""
import sys, pickle
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent / "src"))

import numpy as np
import pandas as pd
from sklearn.preprocessing import RobustScaler
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, roc_auc_score

from features.extractor import FEATURE_COLS

# Load or generate data
csv_path = "data/processed/features.csv"
if not Path(csv_path).exists():
    print("Generating synthetic data...")
    from features.synthetic_data import generate_dataset
    from features.extractor import FeatureExtractor
    profiles, labels = generate_dataset(n_bots=1000, n_humans=1000)
    extractor = FeatureExtractor()
    df = extractor.extract_dataframe(profiles, labels)
    Path("data/processed").mkdir(parents=True, exist_ok=True)
    df.to_csv(csv_path, index=False)
else:
    df = pd.read_csv(csv_path)

X = df[FEATURE_COLS].values.astype(np.float32)
y = df["label"].values.astype(np.int32)
print(f"Data: {X.shape} | Bots: {y.sum()} | Humans: {(y==0).sum()}")

# Split
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, stratify=y, random_state=42
)

# Scale
scaler = RobustScaler()
X_train_s = scaler.fit_transform(X_train)
X_test_s = scaler.transform(X_test)

# Train a light RandomForest
clf = RandomForestClassifier(
    n_estimators=100, max_depth=10,
    random_state=42, n_jobs=1
)
clf.fit(X_train_s, y_train)

# Evaluate
y_pred = clf.predict(X_test_s)
y_proba = clf.predict_proba(X_test_s)[:, 1]
auc = roc_auc_score(y_test, y_proba)
print(f"\nROC AUC: {auc:.4f}")
print(classification_report(y_test, y_pred, target_names=["Human", "Bot"]))

# Save with pickle (lighter than joblib for small models)
Path("models").mkdir(exist_ok=True)
model_data = {"scaler": scaler, "clf": clf, "feature_cols": FEATURE_COLS}
with open("models/bot_model.pkl", "wb") as f:
    pickle.dump(model_data, f, protocol=4)

size_kb = Path("models/bot_model.pkl").stat().st_size / 1024
print(f"Saved models/bot_model.pkl ({size_kb:.0f} KB)")
