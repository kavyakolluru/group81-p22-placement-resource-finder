"""Sentence embeddings and exact cosine-similarity retrieval for P22."""

import os

import faiss
from sentence_transformers import SentenceTransformer


MODEL_ID = "sentence-transformers/all-MiniLM-L6-v2"
MODEL_REVISION = "1110a243fdf4706b3f48f1d95db1a4f5529b4d41"
MIN_SIMILARITY = 0.30


class SemanticRetriever:
    def __init__(self, model_path=None, min_similarity=MIN_SIMILARITY):
        self.model_path = model_path or os.getenv("P22_MODEL_PATH")
        self.min_similarity = min_similarity
        self.model = None
        self.index = None
        self.resources = []

    def build_index(self, resources):
        self.resources = list(resources)
        if not self.resources:
            raise ValueError("There are no resources to index.")
        if self.model is None:
            if self.model_path:
                self.model = SentenceTransformer(self.model_path, device="cpu")
            else:
                self.model = SentenceTransformer(MODEL_ID, revision=MODEL_REVISION, device="cpu")
        texts = [
            f"{title}. {description}. Roles: {role}. Skills: {skills}. {content}"
            for _, title, description, role, skills, content in self.resources
        ]
        vectors = self.model.encode(texts, normalize_embeddings=True, convert_to_numpy=True)
        self.index = faiss.IndexFlatIP(vectors.shape[1])
        self.index.add(vectors)

    def search_resources(self, query, top_k=5):
        if self.index is None:
            raise RuntimeError("Resource index has not been built.")
        vector = self.model.encode([query], normalize_embeddings=True, convert_to_numpy=True)
        scores, positions = self.index.search(vector, min(top_k, len(self.resources)))
        return [
            {
                "title": self.resources[position][1],
                "content": self.resources[position][5],
                "similarity_score": float(score),
            }
            for score, position in zip(scores[0], positions[0])
            if position >= 0 and score >= self.min_similarity
        ]
