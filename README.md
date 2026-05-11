# Asynchronous AI Inference Pipeline (MLOps Project)

This project implements a distributed machine learning system using:
- Airflow (orchestration)
- AWS S3 (model + predictions storage)
- AWS SQS (job queue)
- Docker (containerized inference service)
- Kubernetes (scalable consumers)
- scikit-learn (ML model)

The system demonstrates a production-style asynchronous ML inference architecture.

---

# System Overview

The pipeline is split into two flows:

## 1. Training Flow
- Load breast cancer dataset
- Split into train/test
- Train a Logistic Regression model
- Serialize model using joblib
- Upload model to S3

Output:s3://<bucket>/models/model.pkl

---

## 2. Inference Flow
- Load test dataset
- Send each row as a message to SQS
- Kubernetes consumers process messages:
  - Load model from S3
  - Run inference
  - Write predictions to S3

Output:s3://<bucket>/predictions/sample_001.json


---

# Architecture

Airflow DAG
↓
Train Model → S3 (model.pkl)
↓
Populate SQS Queue (one message per record)
↓
SQS Queue
↓
Kubernetes Consumers
↓
Load Model from S3
↓
Run Inference
↓
Write Predictions to S3
