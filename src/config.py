
import os
BASE_DIR = os.path.dirname(os.path.dirname(__file__))

DATA_PATH = os.path.join(BASE_DIR, "data", "tripadvisor_reviews.csv")
MODEL_DOMAIN_PATH = os.path.join(BASE_DIR, "models", "domain_classifier.pkl")
MODEL_TIME_PATH = os.path.join(BASE_DIR, "models", "time_classifier.pkl")
OUTPUT_PARQUET = os.path.join(BASE_DIR, "outputs", "reviews_labeled_silver.parquet")
OUTPUT_DEBUG = os.path.join(BASE_DIR, "outputs", "debug_preview.csv")

DEFAULT_TTL_HOURS = {
    "traffic": 24,
    "weather": 24,
    "crowd": 48,
    "infra": 24*7,
    "service": 72,
    "price": 72,
    "other": 72
}

TEXT_COLUMN = "text"
