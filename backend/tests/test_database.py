from app.models.job import Job, JobEmbedding
from app.models.user import User


def test_seeded_tables_populated(db_session):
    jobs_count = db_session.query(Job).count()
    embeddings_count = db_session.query(JobEmbedding).count()
    users_count = db_session.query(User).count()

    assert jobs_count >= 24
    assert embeddings_count == jobs_count
    assert users_count >= 1


def test_job_embedding_dimensions(db_session):
    record = db_session.query(JobEmbedding).first()
    assert record is not None
    assert record.model_name == "all-MiniLM-L6-v2"
    assert record.dimension == 384
    assert len(record.embedding) == 384
