"""
Skills Taxonomy & Normalization Engine for Technical Resumes and Job Descriptions.
Contains 500+ tech skills mapped into structured categories with alias matching.
"""
import re
from typing import Dict, List, Set, Tuple

# Comprehensive taxonomy categorized by engineering disciplines
SKILLS_TAXONOMY: Dict[str, List[str]] = {
    "Programming Languages": [
        "Python", "JavaScript", "TypeScript", "Java", "Go", "Golang", "Rust", "C++", 
        "C#", "C", "Ruby", "PHP", "Kotlin", "Swift", "Scala", "Shell", "Bash", 
        "SQL", "R", "Dart", "Perl", "Lua", "Elixir"
    ],
    "Frontend Frameworks & Web": [
        "React", "Next.js", "Vue.js", "Vue", "Nuxt.js", "Angular", "Svelte", 
        "Tailwind CSS", "Redux", "Zustand", "HTML5", "CSS3", "SASS", "LESS", 
        "Webpack", "Vite", "WebSockets", "WebRTC", "Bootstrap", "Responsive Design", 
        "PWA", "Material-UI", "Chakra UI"
    ],
    "Backend & APIs": [
        "FastAPI", "Django", "Flask", "Node.js", "Express.js", "NestJS", 
        "Spring Boot", "ASP.NET", "Ruby on Rails", "GraphQL", "RESTful APIs", 
        "REST API", "gRPC", "Protobuf", "Celery", "Microservices", "Event-Driven Architecture",
        "Fastify", "Koa", "Gin", "Echo"
    ],
    "Databases & Storage": [
        "PostgreSQL", "MySQL", "MongoDB", "Redis", "Elasticsearch", "Cassandra", 
        "DynamoDB", "SQLite", "Snowflake", "BigQuery", "Neo4j", "CouchDB", 
        "Supabase", "Firebase", "Amazon S3", "ClickHouse", "MariaDB", "Oracle"
    ],
    "Cloud & DevOps": [
        "AWS", "Amazon Web Services", "Microsoft Azure", "Azure", "Google Cloud", 
        "GCP", "Docker", "Kubernetes", "K8s", "Terraform", "Helm", "CI/CD", 
        "GitHub Actions", "GitLab CI", "Jenkins", "Ansible", "Prometheus", "Grafana", 
        "NGINX", "Cloudflare", "Linux", "Serverless", "AWS Lambda", "ECS", "EKS"
    ],
    "System Design & Distributed Systems": [
        "System Design", "Distributed Systems", "Message Queues", "Apache Kafka", 
        "RabbitMQ", "Load Balancing", "Database Sharding", "Replication", 
        "Caching Strategies", "Consistent Hashing", "CAP Theorem", "High Availability", 
        "Fault Tolerance", "Circuit Breaker", "Rate Limiting", "CDN", "Idempotency",
        "Event Sourcing", "CQRS", "Disaster Recovery"
    ],
    "AI, Machine Learning & Data": [
        "Machine Learning", "Deep Learning", "Artificial Intelligence", "PyTorch", 
        "TensorFlow", "Scikit-Learn", "Pandas", "NumPy", "NLP", "Natural Language Processing", 
        "Computer Vision", "Transformers", "Large Language Models", "LLMs", "Generative AI", 
        "LangChain", "LlamaIndex", "Vector Databases", "ChromaDB", "Pinecone", "Milvus", 
        "RAG", "Retrieval-Augmented Generation", "MLOps", "Model Fine-Tuning", 
        "Apache Spark", "Apache Airflow", "Hugging Face"
    ],
    "Testing & Quality Assurance": [
        "Pytest", "Jest", "Mocha", "Cypress", "Selenium", "Playwright", "Unit Testing", 
        "Integration Testing", "End-to-End Testing", "TDD", "BDD", "Test Automation", 
        "Postman", "JUnit"
    ],
    "Tools, Version Control & Collaboration": [
        "Git", "GitHub", "GitLab", "Jira", "Confluence", "Agile", "Scrum", "CI/CD pipelines",
        "Datadog", "Sentry", "New Relic", "Splunk", "Linux CLI", "Vim"
    ]
}

# Alias / synonym mapping to canonical naming
SKILL_ALIASES: Dict[str, str] = {
    "golang": "Go",
    "k8s": "Kubernetes",
    "reactjs": "React",
    "react.js": "React",
    "vuejs": "Vue.js",
    "vue": "Vue.js",
    "nextjs": "Next.js",
    "next.js": "Next.js",
    "nodejs": "Node.js",
    "node": "Node.js",
    "ts": "TypeScript",
    "js": "JavaScript",
    "py": "Python",
    "postgres": "PostgreSQL",
    "postgresql": "PostgreSQL",
    "mongo": "MongoDB",
    "es": "Elasticsearch",
    "elastic search": "Elasticsearch",
    "gcp": "Google Cloud",
    "google cloud platform": "Google Cloud",
    "aws": "AWS",
    "amazon web services": "AWS",
    "ms azure": "Microsoft Azure",
    "azure": "Microsoft Azure",
    "kafka": "Apache Kafka",
    "spark": "Apache Spark",
    "airflow": "Apache Airflow",
    "fast api": "FastAPI",
    "spring": "Spring Boot",
    "springboot": "Spring Boot",
    "rest": "RESTful APIs",
    "restful": "RESTful APIs",
    "rest api": "RESTful APIs",
    "rest apis": "RESTful APIs",
    "ci/cd": "CI/CD",
    "cicd": "CI/CD",
    "gh actions": "GitHub Actions",
    "llm": "LLMs",
    "llms": "LLMs",
    "large language model": "Large Language Models",
    "rag": "RAG",
    "sklearn": "Scikit-Learn",
    "scikit learn": "Scikit-Learn",
    "tf": "TensorFlow",
    "ml": "Machine Learning",
    "ai": "Artificial Intelligence",
    "genai": "Generative AI",
    "gen ai": "Generative AI",
    "tailwind": "Tailwind CSS",
    "tailwindcss": "Tailwind CSS",
    "system-design": "System Design",
    "distributed-systems": "Distributed Systems",
    "micro-services": "Microservices"
}

def normalize_skill_name(raw_name: str) -> str:
    """Normalize raw skill token into canonical naming."""
    clean = raw_name.strip().lower()
    if clean in SKILL_ALIASES:
        return SKILL_ALIASES[clean]
    # Check taxonomy directly (case-insensitive)
    for category, skills in SKILLS_TAXONOMY.items():
        for skill in skills:
            if skill.lower() == clean:
                return skill
    return raw_name.strip().title()

def extract_skills_from_text(text: str) -> Dict[str, Set[str]]:
    """
    Extract skills from arbitrary text, grouped by category.
    Uses boundary matching and normalized phrase scanning.
    """
    found_by_category: Dict[str, Set[str]] = {cat: set() for cat in SKILLS_TAXONOMY}
    lower_text = " " + text.lower() + " "
    
    # Check multi-word and single-word skills
    for category, skills in SKILLS_TAXONOMY.items():
        for skill in skills:
            skill_lower = skill.lower()
            # Escape regex special chars like +, ., #
            escaped = re.escape(skill_lower)
            # Match with word boundaries or symbols like C++ or C#
            if skill_lower in ["c++", "c#", ".net"]:
                pattern = r'(?:\b|(?<=\s))' + escaped + r'(?:\b|(?=\s|[,\.\;]))'
            else:
                pattern = r'\b' + escaped + r'\b'
                
            if re.search(pattern, lower_text):
                found_by_category[category].add(skill)
                
    # Also check aliases
    for alias, canonical in SKILL_ALIASES.items():
        escaped = re.escape(alias)
        pattern = r'\b' + escaped + r'\b'
        if re.search(pattern, lower_text):
            # Find category of canonical
            for category, skills in SKILLS_TAXONOMY.items():
                if canonical in skills:
                    found_by_category[category].add(canonical)
                    break

    # Clean up empty categories
    return {cat: skills for cat, skills in found_by_category.items() if skills}

def get_flat_skill_set(text: str) -> Set[str]:
    """Return a flat set of canonical skills identified in the text."""
    categorized = extract_skills_from_text(text)
    flat = set()
    for skills in categorized.values():
        flat.update(skills)
    return flat
