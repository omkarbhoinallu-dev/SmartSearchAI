import re
from dataclasses import dataclass
from typing import Dict, List, Optional

# Canonical skill name -> list of aliases/synonyms (lowercase)
SKILL_TAXONOMY: Dict[str, List[str]] = {
    "Python": ["python", "python3", "py"],
    "FastAPI": ["fastapi", "fast api"],
    "Django": ["django", "django rest framework", "drf"],
    "Flask": ["flask"],
    "JavaScript": ["javascript", "js", "ecmascript"],
    "TypeScript": ["typescript", "ts"],
    "React": ["react", "reactjs", "react.js"],
    "Next.js": ["next.js", "nextjs", "next"],
    "Node.js": ["node.js", "nodejs", "node"],
    "Express": ["express", "expressjs", "express.js"],
    "Vue.js": ["vue", "vuejs", "vue.js"],
    "Angular": ["angular", "angularjs"],
    "Tailwind CSS": ["tailwind", "tailwindcss", "tailwind css"],
    "HTML/CSS": ["html", "css", "html5", "css3"],
    "PostgreSQL": ["postgresql", "postgres", "psql"],
    "pgvector": ["pgvector", "pg_vector"],
    "MySQL": ["mysql"],
    "MongoDB": ["mongodb", "mongo"],
    "Redis": ["redis"],
    "SQL": ["sql", "tsql", "plsql"],
    "SQLAlchemy": ["sqlalchemy"],
    "Machine Learning": ["machine learning", "ml"],
    "Deep Learning": ["deep learning", "dl", "neural networks"],
    "Natural Language Processing": ["natural language processing", "nlp", "text mining"],
    "Computer Vision": ["computer vision", "opencv"],
    "LLMs": ["llm", "llms", "large language models", "large language model"],
    "Generative AI": ["generative ai", "genai", "gen ai"],
    "RAG": ["rag", "retrieval augmented generation", "retrieval-augmented generation"],
    "Sentence Transformers": ["sentence transformers", "sentence-transformers", "sbert"],
    "Hugging Face": ["hugging face", "huggingface", "transformers"],
    "PyTorch": ["pytorch", "torch"],
    "TensorFlow": ["tensorflow", "tf", "keras"],
    "Scikit-learn": ["scikit-learn", "sklearn", "scikit learn"],
    "Pandas": ["pandas"],
    "NumPy": ["numpy"],
    "LangChain": ["langchain"],
    "LangGraph": ["langgraph"],
    "Vector Databases": ["vector database", "vector databases", "pinecone", "qdrant", "weaviate", "milvus", "faiss", "chroma"],
    "Data Engineering": ["data engineering", "etl", "elt", "data pipelines"],
    "Apache Spark": ["spark", "apache spark", "pyspark"],
    "Apache Kafka": ["kafka", "apache kafka"],
    "Airflow": ["airflow", "apache airflow"],
    "Docker": ["docker", "containers", "containerization"],
    "Kubernetes": ["kubernetes", "k8s"],
    "AWS": ["aws", "amazon web services", "ec2", "s3", "lambda", "sagemaker"],
    "GCP": ["gcp", "google cloud", "vertex ai", "bigquery"],
    "Azure": ["azure", "microsoft azure"],
    "CI/CD": ["ci/cd", "github actions", "gitlab ci", "jenkins"],
    "Git": ["git", "github", "gitlab"],
    "Linux": ["linux", "bash", "shell scripting"],
    "REST APIs": ["rest", "rest api", "rest apis", "restful"],
    "GraphQL": ["graphql"],
    "Microservices": ["microservices", "distributed systems"],
    "Java": ["java", "spring boot", "spring"],
    "Go": ["golang", "go lang"],
    "Rust": ["rust", "rustlang"],
    "C++": ["c++", "cpp"],
    "Data Visualization": ["data visualization", "tableau", "power bi", "recharts", "matplotlib"],
    "MLOps": ["mlops", "mlflow", "model deployment", "kubeflow"],
    "Testing": ["pytest", "unit testing", "jest", "playwright", "cypress"],
    "Alembic": ["alembic", "database migrations"],
}

# Build reverse lookup for fast normalization
_ALIAS_TO_CANONICAL: Dict[str, str] = {}
for canonical, aliases in SKILL_TAXONOMY.items():
    _ALIAS_TO_CANONICAL[canonical.lower()] = canonical
    for alias in aliases:
        _ALIAS_TO_CANONICAL[alias.lower()] = canonical

KNOWN_LOCATIONS = [
    "Pune",
    "Bengaluru",
    "Bangalore",
    "Mumbai",
    "Hyderabad",
    "Delhi",
    "NCR",
    "Chennai",
    "San Francisco",
    "New York",
    "Seattle",
    "Austin",
    "Boston",
    "London",
    "Berlin",
    "Toronto",
    "Singapore",
]


@dataclass
class QueryIntent:
    skills: List[str]
    experience_level: Optional[str] = None
    work_mode: Optional[str] = None
    employment_type: Optional[str] = None
    location: Optional[str] = None


def normalize_skill(skill: str) -> str:
    """Normalize a skill string to its canonical form if known, otherwise title-clean it."""
    cleaned = skill.strip()
    if not cleaned:
        return ""
    return _ALIAS_TO_CANONICAL.get(cleaned.lower(), cleaned)


def normalize_skill_list(skills: List[str]) -> List[str]:
    """Normalize and deduplicate a list of skills preserving order."""
    seen: set[str] = set()
    result: List[str] = []
    for skill in skills:
        norm = normalize_skill(skill)
        if norm and norm.lower() not in seen:
            seen.add(norm.lower())
            result.append(norm)
    return result


def extract_skills_from_text(text: str) -> List[str]:
    """Extract canonical technical skills mentioned in natural language text."""
    if not text:
        return []
    lowered = text.lower()
    found: List[str] = []
    seen: set[str] = set()

    # Check longer aliases first so 'machine learning' matches before 'ml' etc.
    sorted_aliases = sorted(_ALIAS_TO_CANONICAL.keys(), key=len, reverse=True)
    for alias in sorted_aliases:
        # Word-boundary aware match allowing symbols like c++, next.js, ci/cd
        escaped = re.escape(alias)
        pattern = rf"(?<![a-z0-9]){escaped}(?![a-z0-9])"
        if re.search(pattern, lowered):
            canonical = _ALIAS_TO_CANONICAL[alias]
            if canonical.lower() not in seen:
                seen.add(canonical.lower())
                found.append(canonical)
    return found


def extract_query_intent(query: str) -> QueryIntent:
    """Infer structured search signals (skills, level, work mode, type, location) from natural language."""
    lowered = query.lower()
    skills = extract_skills_from_text(query)

    # Experience level intent
    experience_level: Optional[str] = None
    if any(
        kw in lowered
        for kw in ["intern", "internship", "fresher", "fresh graduate", "fresh graduates", "entry-level", "entry level", "new grad", "graduate"]
    ):
        experience_level = "Entry"
    elif any(kw in lowered for kw in ["junior", "jr.", "jr "]):
        experience_level = "Junior"
    elif any(kw in lowered for kw in ["senior", "sr.", "sr ", "staff", "principal", "lead"]):
        experience_level = "Senior"
    elif any(kw in lowered for kw in ["mid-level", "mid level", "intermediate"]):
        experience_level = "Mid"

    # Work mode intent
    work_mode: Optional[str] = None
    if any(kw in lowered for kw in ["remote", "work from home", "wfh", "anywhere"]):
        work_mode = "Remote"
    elif "hybrid" in lowered:
        work_mode = "Hybrid"
    elif any(kw in lowered for kw in ["on-site", "onsite", "in-office", "in office"]):
        work_mode = "On-site"

    # Employment type intent
    employment_type: Optional[str] = None
    if any(kw in lowered for kw in ["internship", "intern "]) or lowered.endswith("intern"):
        employment_type = "Internship"
    elif any(kw in lowered for kw in ["part-time", "part time"]):
        employment_type = "Part-time"
    elif any(kw in lowered for kw in ["contract", "freelance", "contractor"]):
        employment_type = "Contract"
    elif any(kw in lowered for kw in ["full-time", "full time"]):
        employment_type = "Full-time"

    # Location intent
    location: Optional[str] = None
    for loc in KNOWN_LOCATIONS:
        if re.search(rf"(?<![a-z]){re.escape(loc.lower())}(?![a-z])", lowered):
            location = "Bengaluru" if loc.lower() == "bangalore" else loc
            break

    return QueryIntent(
        skills=skills,
        experience_level=experience_level,
        work_mode=work_mode,
        employment_type=employment_type,
        location=location,
    )
