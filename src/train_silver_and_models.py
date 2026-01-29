# train_silver_and_models.py
import pandas as pd
import pickle
import os
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.feature_extraction.text import TfidfVectorizer
from sentence_transformers import SentenceTransformer
from config import DATA_PATH, MODEL_DOMAIN_PATH, MODEL_TIME_PATH, OUTPUT_PARQUET, OUTPUT_DEBUG, TEXT_COLUMN, DEFAULT_TTL_HOURS

# Tạo thư mục models & outputs nếu chưa có
os.makedirs(os.path.dirname(MODEL_DOMAIN_PATH), exist_ok=True)
os.makedirs(os.path.dirname(MODEL_TIME_PATH), exist_ok=True)
os.makedirs(os.path.dirname(OUTPUT_PARQUET), exist_ok=True)
os.makedirs(os.path.dirname(OUTPUT_DEBUG), exist_ok=True)

df = pd.read_csv(DATA_PATH, on_bad_lines="skip")
df = df[df[TEXT_COLUMN].notna()]

SHORT_HINTS = ["hôm nay","đang","tạm thời","cuối tuần","vừa","mới"]
df["time_label"] = df[TEXT_COLUMN].apply(lambda t: "short-term" if any(k in str(t).lower() for k in SHORT_HINTS) else "long-term")

DOMAIN_RULES = {
    "traffic":["kẹt","ùn","tắc","xe cộ"],
    "weather":["mưa","nắng","gió","bão","thời tiết"],
    "crowd":["đông","vắng","chen","xếp hàng"],
    "infra":["sửa","bảo trì","đóng cửa","hỏng"],
    "service":["phục vụ","nhân viên","lễ tân"],
    "price":["đắt","rẻ","khuyến mãi","giá"]
}
def domain_rule(t):
    t = str(t).lower()
    for d,kws in DOMAIN_RULES.items():
        if any(k in t for k in kws):
            return d
    return "other"

df["domain_label"] = df[TEXT_COLUMN].apply(domain_rule)

# train domain classifier
domain_clf = Pipeline([
    ("tfidf", TfidfVectorizer(ngram_range=(1,2), max_features=30000)),
    ("lr", LogisticRegression(max_iter=300))
])
domain_clf.fit(df[TEXT_COLUMN], df["domain_label"])
with open(MODEL_DOMAIN_PATH, "wb") as f:
    pickle.dump(domain_clf, f)

# train time classifier
time_clf = Pipeline([
    ("tfidf", TfidfVectorizer(ngram_range=(1,2), max_features=30000)),
    ("lr", LogisticRegression(max_iter=300))
])
time_clf.fit(df[TEXT_COLUMN], df["time_label"])
with open(MODEL_TIME_PATH, "wb") as f:
    pickle.dump(time_clf, f)

# embeddings
embedder = SentenceTransformer("sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2")
df["embedding"] = embedder.encode(df[TEXT_COLUMN].tolist(), convert_to_numpy=True).tolist()

df.to_parquet(OUTPUT_PARQUET, index=False)
df.head(50).to_csv(OUTPUT_DEBUG, index=False)

print("Training completed.")
