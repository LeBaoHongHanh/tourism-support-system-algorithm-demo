
# run_filter_pipeline.py
import pandas as pd
from datetime import timedelta
from review_ai_helpers import SentimentAnalyzer, DomainClassifier
from sentence_transformers import SentenceTransformer
from config import OUTPUT_PARQUET, TEXT_COLUMN, MODEL_DOMAIN_PATH, DEFAULT_TTL_HOURS

df = pd.read_parquet(OUTPUT_PARQUET)
sent_model = SentimentAnalyzer()
domain_clf = DomainClassifier(MODEL_DOMAIN_PATH)

df["sentiment"] = df[TEXT_COLUMN].apply(sent_model.predict)

def compute_expiry(row):
    ttl = DEFAULT_TTL_HOURS.get(row["domain_label"],72)
    if "publishedDate" in row and pd.notna(row["publishedDate"]):
        return row["publishedDate"] + timedelta(hours=ttl)
    return pd.Timestamp.utcnow() + timedelta(hours=ttl)

# Convert publishedDate sang datetime
if "publishedDate" in df.columns:
    df["publishedDate"] = pd.to_datetime(df["publishedDate"], errors="coerce")

def compute_expiry(row):
    ttl = DEFAULT_TTL_HOURS.get(row["domain_label"],72)

    # Trường hợp có ngày đăng hợp lệ
    if "publishedDate" in row and pd.notna(row["publishedDate"]):
        return row["publishedDate"] + timedelta(hours=ttl)

    # Nếu không → fallback về hiện tại
    return pd.Timestamp.utcnow() + timedelta(hours=ttl)

df["expiry"] = df.apply(compute_expiry, axis=1)
df.to_parquet(OUTPUT_PARQUET.replace(".parquet","_final.parquet"))

print("Pipeline completed.")
