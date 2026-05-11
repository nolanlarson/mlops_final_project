from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime
import boto3
import joblib
import pandas as pd
from sklearn.datasets import load_breast_cancer
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression

import os

BUCKET = "async-ai-pipeline-nolan"

def train_model():

    data = load_breast_cancer()

    X_train, X_test, y_train, y_test = train_test_split(
        data.data,
        data.target,
        test_size=0.2,
        random_state=42
    )

    model = LogisticRegression(max_iter=5000)
    model.fit(X_train, y_train)

    joblib.dump(model, "/tmp/model.pkl")

    # save test data for next DAG
    df = pd.DataFrame(X_test)
    df["target"] = y_test
    df.to_csv("/tmp/test_data.csv", index=False)

    print("Model trained")


def upload_to_s3():

    s3 = boto3.client("s3", region_name="us-east-1")

    s3.upload_file("/tmp/model.pkl", BUCKET, "models/model.pkl")

    s3.upload_file("/tmp/test_data.csv", BUCKET, "data/test_data.csv")

    print("Uploaded to S3")


default_args = {
    "start_date": datetime(2024, 1, 1),
}

with DAG(
    dag_id="training_pipeline",
    schedule=None,
    catchup=False
) as dag:

    train = PythonOperator(
        task_id="train_model",
        python_callable=train_model
    )

    upload = PythonOperator(
        task_id="upload_to_s3",
        python_callable=upload_to_s3
    )

    train >> upload