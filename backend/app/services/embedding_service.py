import hashlib
import logging
import threading
from typing import List, Optional

import numpy as np

from app.core.config import get_settings

logger = logging.getLogger(__name__)


class EmbeddingService:
    """Thread-safe wrapper around SentenceTransformers (all-MiniLM-L6-v2) with L2-normalized vectors."""

    def __init__(self) -> None:
        self._model = None
        self._lock = threading.Lock()
        self._settings = get_settings()

    @property
    def model_name(self) -> str:
        return self._settings.embedding_model_name

    @property
    def dimension(self) -> int:
        return self._settings.embedding_dimension

    def _get_model(self):
        if self._settings.embedding_backend == "mock":
            return None
        if self._model is None:
            with self._lock:
                if self._model is None:
                    from sentence_transformers import SentenceTransformer

                    logger.info("Loading SentenceTransformer model: %s", self.model_name)
                    self._model = SentenceTransformer(self.model_name)
        return self._model

    def _mock_embed(self, text: str) -> List[float]:
        """Deterministic normalized vector for isolated offline testing when EMBEDDING_BACKEND=mock."""
        dim = self.dimension
        vec = np.zeros(dim, dtype=np.float32)
        tokens = [tok for tok in text.lower().replace(",", " ").replace(".", " ").split() if tok]
        if not tokens:
            vec[0] = 1.0
            return vec.tolist()
        for tok in tokens:
            digest = hashlib.sha256(tok.encode("utf-8")).digest()
            idx = int.from_bytes(digest[:4], "little") % dim
            sign = 1.0 if digest[4] % 2 == 0 else -1.0
            vec[idx] += sign
        norm = float(np.linalg.norm(vec))
        if norm > 0:
            vec = vec / norm
        return vec.astype(float).tolist()

    def encode_text(self, text: str) -> List[float]:
        """Generate an L2-normalized 384-dim embedding vector for a single string."""
        cleaned = (text or "").strip()
        if not cleaned:
            return [0.0] * self.dimension

        if self._settings.embedding_backend == "mock":
            return self._mock_embed(cleaned)

        model = self._get_model()
        vector = model.encode(cleaned, normalize_embeddings=True, show_progress_bar=False)
        return [float(x) for x in vector.tolist()]

    def encode_batch(self, texts: List[str]) -> List[List[float]]:
        """Generate L2-normalized embeddings for a batch of strings."""
        if not texts:
            return []
        if self._settings.embedding_backend == "mock":
            return [self._mock_embed(t or "") for t in texts]

        model = self._get_model()
        vectors = model.encode(
            [t or "" for t in texts],
            normalize_embeddings=True,
            batch_size=32,
            show_progress_bar=False,
        )
        return [[float(x) for x in row] for row in vectors.tolist()]

    @staticmethod
    def build_job_text(
        title: str,
        company: str,
        description: str,
        required_skills: List[str],
        experience_level: str,
        location: str,
        work_mode: str,
        employment_type: str,
    ) -> str:
        """Construct rich semantic representation of a job posting for embedding."""
        skills_str = ", ".join(required_skills) if required_skills else "General software engineering"
        return (
            f"Job Title: {title}. "
            f"Company: {company}. "
            f"Experience Level: {experience_level}. "
            f"Employment Type: {employment_type}. "
            f"Work Mode: {work_mode}. "
            f"Location: {location}. "
            f"Required Skills: {skills_str}. "
            f"Description: {description}"
        )

    @staticmethod
    def cosine_similarity(vec_a: List[float], vec_b: List[float]) -> float:
        """Compute cosine similarity in [-1, 1] between two vectors."""
        a = np.asarray(vec_a, dtype=np.float32)
        b = np.asarray(vec_b, dtype=np.float32)
        denom = float(np.linalg.norm(a) * np.linalg.norm(b))
        if denom == 0.0:
            return 0.0
        return float(np.dot(a, b) / denom)


_embedding_service: Optional[EmbeddingService] = None


def get_embedding_service() -> EmbeddingService:
    global _embedding_service
    if _embedding_service is None:
        _embedding_service = EmbeddingService()
    return _embedding_service
