from sklearn.datasets import load_breast_cancer
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression

import pandas as pd
import boto3
import joblib

# =========================
# LOAD DATASET
# =========================

data = load_breast_cancer()

X = data.data
y = data.target

# =========================
# TRAIN TEST SPLIT
# =========================

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42
)

# =========================
# TRAIN MODEL
# =========================

model = LogisticRegression(max_iter=5000)

model.fit(X_train, y_train)

# =========================
# SAVE MODEL LOCALLY
# =========================

joblib.dump(model, "model.pkl")

# =========================
# SAVE TEST DATA
# =========================

test_df = pd.DataFrame(X_test)

test_df["target"] = y_test

test_df.to_csv("data/test_data.csv", index=False)

# =========================
# UPLOAD MODEL TO S3
# =========================

s3 = boto3.client("s3")

bucket_name = "async-ai-pipeline-nolan"

s3.upload_file(
    "model.pkl",
    bucket_name,
    "models/model.pkl"
)

print("Model uploaded successfully")