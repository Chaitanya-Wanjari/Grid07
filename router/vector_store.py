import faiss
import numpy as np

class VectorStore:
    def __init__(self, dim: int):
        self.index = faiss.IndexFlatIP(dim)
        self.id_map = []

    def add(self, vectors, ids):
        vectors = np.array(vectors).astype("float32")
        faiss.normalize_L2(vectors)
        self.index.add(vectors)
        self.id_map.extend(ids)

    def search(self, query_vec, k=3):
        query_vec = np.array(query_vec).astype("float32").reshape(1, -1)
        faiss.normalize_L2(query_vec)

        scores, indices = self.index.search(query_vec, k)

        results = []
        for score, idx in zip(scores[0], indices[0]):
            results.append({
                "bot_id": self.id_map[idx],
                "score": float(score)
            })

        return results