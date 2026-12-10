import numpy as np

from app.services.embedding_service import get_embedding_service


def test_embedding_dimension_and_normalization():
    svc = get_embedding_service()
    vec = svc.encode_text("Python developer with machine learning and FastAPI experience")
    assert len(vec) == 384
    norm = float(np.linalg.norm(np.array(vec)))
    assert abs(norm - 1.0) < 1e-3


def test_embedding_batch_and_semantic_similarity():
    svc = get_embedding_service()
    texts = [
        "Machine learning engineer building Python NLP pipelines with PyTorch",
        "Python AI developer with deep learning and natural language processing",
        "Pastry chef specializing in sourdough bread and French desserts",
    ]
    vecs = svc.encode_batch(texts)
    assert len(vecs) == 3
    sim_related = svc.cosine_similarity(vecs[0], vecs[1])
    sim_unrelated = svc.cosine_similarity(vecs[0], vecs[2])
    assert sim_related > sim_unrelated
    assert sim_related > 0.55
