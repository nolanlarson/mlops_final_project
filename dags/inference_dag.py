from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime
import boto3
import pandas as pd
import json

BUCKET = "async-ai-pipeline-nolan"
QUEUE_URL = "https://sqs.us-east-1.amazonaws.com/273411164476/inference-queue"

def send_to_sqs():

    s3 = boto3.client("s3", region_name="us-east-1")
    sqs = boto3.client("sqs", region_name="us-east-1")

    s3.download_file(
        BUCKET,
        "data/test_data.csv",
        "/tmp/test_data.csv"
    )

    df = pd.read_csv("/tmp/test_data.csv")

    for i, row in df.iterrows():

        payload = {
            "record_id": f"sample_{i}",
            "features": row.drop("target").tolist()
        }

        sqs.send_message(
            QueueUrl=QUEUE_URL,
            MessageBody=json.dumps(payload)
        )

        print(f"Sent sample_{i}")


default_args = {
    "start_date": datetime(2024, 1, 1),
}

with DAG(
    dag_id="inference_queue_pipeline",
    schedule=None,
    catchup=False
) as dag:

    push = PythonOperator(
        task_id="send_to_sqs",
        python_callable=send_to_sqs
    )