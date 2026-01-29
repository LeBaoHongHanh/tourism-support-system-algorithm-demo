
# review_ai_helpers.py
import numpy as np
import pandas as pd
from sentence_transformers import SentenceTransformer, util
from transformers import AutoTokenizer, AutoModelForSequenceClassification
import torch
import pickle

class DomainClassifier:
    def __init__(self, model_path=None):
        if model_path:
            with open(model_path, "rb") as f:
                self.model = pickle.load(f)
            self.trained = True
        else:
            self.trained = False

    def predict(self, text):
        if not self.trained:
            return "other"
        return self.model.predict([text])[0]


class SentimentAnalyzer:
    def __init__(self):
        self.model_name = "wonrax/phobert-base-vietnamese-sentiment"
        self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
        self.model = AutoModelForSequenceClassification.from_pretrained(self.model_name)
        self.labels = ["negative", "neutral", "positive"]

    def predict(self, text):
        inputs = self.tokenizer(text, return_tensors="pt", padding=True, truncation=True)
        with torch.no_grad():
            logits = self.model(**inputs).logits
            probs = torch.softmax(logits, dim=1).numpy()[0]
        return self.labels[np.argmax(probs)]


class NLIModel:
    def __init__(self):
        self.model_name = "joeddav/xlm-roberta-large-xnli"
        self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
        self.model = AutoModelForSequenceClassification.from_pretrained(self.model_name)

    def predict(self, text1, text2):
        inputs = self.tokenizer(text1, text2, return_tensors="pt", padding=True, truncation=True)
        with torch.no_grad():
            logits = self.model(**inputs).logits
            probs = torch.softmax(logits, dim=1).numpy()[0]
        return float(probs[2])  # P(contradiction)


class ReviewConflictDetector:
    def __init__(self):
        self.embedder = SentenceTransformer("sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2")
        self.nli = NLIModel()
        self.sentiment = SentimentAnalyzer()

    def similarity(self, t1, t2):
        e1 = self.embedder.encode(t1, convert_to_tensor=True)
        e2 = self.embedder.encode(t2, convert_to_tensor=True)
        return float(util.cos_sim(e1, e2).item())

    def conflict_score(self, sim, p_contra, sdiff):
        return 0.4 * sim + 0.4 * p_contra + 0.2 * sdiff

    def detect(self, new_review, old_reviews):
        out = []
        s_new = self.sentiment.predict(new_review["text"])

        for r in old_reviews:
            sim = self.similarity(new_review["text"], r["text"])
            if sim < 0.5:
                continue

            p_contra = self.nli.predict(r["text"], new_review["text"])
            s_old = self.sentiment.predict(r["text"])
            sdiff = 1.0 if (s_old == "positive" and s_new == "negative") or (s_old == "negative" and s_new == "positive") else 0.0

            score = self.conflict_score(sim, p_contra, sdiff)

            if score >= 0.8:
                status = "conflict"
            elif score >= 0.5:
                status = "suspected"
            else:
                status = "no_conflict"

            out.append({
                "old_id": r.get("id"),
                "new_id": new_review.get("id"),
                "similarity": sim,
                "p_contradiction": p_contra,
                "sentiment_diff": sdiff,
                "score": score,
                "status": status
            })
        return pd.DataFrame(out)
