from .embeddings import EmbeddingEngine
from .vector_store import VectorStore

class PersonaRouter:
    def __init__(self):
        self.embedder = EmbeddingEngine()

        self.personas = {
            "A": "AI optimism, crypto future, Elon Musk, space tech, pro innovation",
            "B": "tech skepticism, capitalism criticism, privacy concerns, anti big tech",
            "C": "financial markets, trading, ROI, interest rates, profit mindset"
        }

        self._init_store()

    def _init_store(self):
        vectors = []
        ids = []

        for bot_id, text in self.personas.items():
            vec = self.embedder.encode(text)
            vectors.append(vec)
            ids.append(bot_id)

        dim = len(vectors[0])
        self.store = VectorStore(dim)
        self.store.add(vectors, ids)

    def route_post_to_bots(self, post: str, threshold=0.85):
        query_vec = self.embedder.encode(post)
        results = self.store.search(query_vec)

        print("\n[Routing Debug]")

        max_score = max(r["score"] for r in results) if results else 1.0

        normalized_results = []

        for r in results:
            normalized_score = r["score"] / max_score if max_score > 0 else 0

            print(f"Bot {r['bot_id']} → raw: {r['score']:.3f}, normalized: {normalized_score:.3f}")

            normalized_results.append({
                "bot_id": r["bot_id"],
                "score": r["score"],
                "normalized_score": normalized_score
            })

        selected = [r for r in normalized_results if r["normalized_score"] >= threshold]

        if not selected:
            print("\n[Routing Fallback] No bot met threshold, selecting best match.")
            selected = [normalized_results[0]]

        return selected