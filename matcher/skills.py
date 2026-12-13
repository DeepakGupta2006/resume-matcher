"""Skill taxonomy: canonical skill -> (category, aliases).

Matching is alias based with word boundaries, so "java" does not match
"javascript" and "c++" / "c#" / ".net" / "node.js" are handled correctly.
"""
from __future__ import annotations

import re
from functools import lru_cache

# canonical name: (category, [aliases...])
SKILLS: dict[str, tuple[str, list[str]]] = {
    # --- languages
    "Python": ("Language", ["python", "python3"]),
    "Java": ("Language", ["java", "core java", "java 8", "java 11", "java 17"]),
    "JavaScript": ("Language", ["javascript", "es6", "ecmascript"]),
    "TypeScript": ("Language", ["typescript"]),
    "C++": ("Language", ["c++", "cpp"]),
    "C#": ("Language", ["c#", "csharp"]),
    "C": ("Language", ["c language", "embedded c"]),
    "Go": ("Language", ["golang", "go lang"]),
    "Rust": ("Language", ["rust"]),
    "Kotlin": ("Language", ["kotlin"]),
    "Swift": ("Language", ["swift", "swiftui"]),
    "PHP": ("Language", ["php", "laravel"]),
    "Ruby": ("Language", ["ruby", "ruby on rails", "rails"]),
    "R": ("Language", ["r programming", "rstudio", "r language"]),
    "Scala": ("Language", ["scala"]),
    "SQL": ("Language", ["sql", "mysql", "postgresql", "postgres", "sql server", "t-sql", "pl/sql", "sqlite", "oracle db"]),
    "Bash": ("Language", ["bash", "shell scripting", "shell script", "unix shell"]),
    # --- web / frontend
    "HTML": ("Frontend", ["html", "html5"]),
    "CSS": ("Frontend", ["css", "css3", "sass", "scss", "tailwind", "tailwind css", "bootstrap"]),
    "React": ("Frontend", ["react", "reactjs", "react.js", "redux", "next.js", "nextjs"]),
    "Angular": ("Frontend", ["angular", "angularjs", "rxjs"]),
    "Vue": ("Frontend", ["vue", "vue.js", "vuejs", "nuxt"]),
    "Responsive Design": ("Frontend", ["responsive design", "responsive ui", "mobile first"]),
    "Accessibility": ("Frontend", ["accessibility", "wcag", "a11y"]),
    # --- backend
    "Node.js": ("Backend", ["node.js", "nodejs", "node js", "express.js", "expressjs", "nestjs"]),
    "Django": ("Backend", ["django", "django rest framework", "drf"]),
    "Flask": ("Backend", ["flask"]),
    "FastAPI": ("Backend", ["fastapi"]),
    "Spring Boot": ("Backend", ["spring boot", "spring mvc", "spring framework", "hibernate"]),
    ".NET": ("Backend", [".net", "dotnet", "asp.net", ".net core"]),
    "REST APIs": ("Backend", ["restful", "rest api", "rest apis", "api development", "web services"]),
    "GraphQL": ("Backend", ["graphql"]),
    "Microservices": ("Backend", ["microservices", "microservice", "service oriented architecture", "soa"]),
    "System Design": ("Backend", ["system design", "distributed systems", "scalability", "high availability", "low level design", "high level design"]),
    "Data Structures & Algorithms": ("Backend", ["data structures", "algorithms", "dsa", "problem solving", "competitive programming"]),
    "OOP": ("Backend", ["oop", "oops", "object oriented", "object-oriented", "design patterns"]),
    # --- data
    "MongoDB": ("Database", ["mongodb", "mongo"]),
    "Redis": ("Database", ["redis", "memcached"]),
    "NoSQL": ("Database", ["nosql", "dynamodb", "cassandra", "couchdb"]),
    "Elasticsearch": ("Database", ["elasticsearch", "elastic search", "opensearch", "solr"]),
    "Kafka": ("Data", ["kafka", "rabbitmq", "message queue", "pub/sub", "event driven"]),
    "Spark": ("Data", ["spark", "pyspark", "apache spark", "databricks"]),
    "Hadoop": ("Data", ["hadoop", "hive", "hdfs", "mapreduce"]),
    "Airflow": ("Data", ["airflow", "dagster", "prefect"]),
    "ETL": ("Data", ["etl", "elt", "data pipeline", "data pipelines", "data ingestion", "data warehouse", "data warehousing", "dbt"]),
    "Snowflake": ("Data", ["snowflake", "bigquery", "redshift", "synapse"]),
    "Pandas": ("Data", ["pandas", "numpy", "scipy"]),
    "Excel": ("Data", ["excel", "advanced excel", "vlookup", "pivot table", "pivot tables", "spreadsheets"]),
    "Data Analysis": ("Data", ["data analysis", "data analytics", "exploratory data analysis", "eda", "statistics", "statistical analysis", "hypothesis testing", "a/b testing", "ab testing"]),
    "Power BI": ("Data", ["power bi", "powerbi", "dax"]),
    "Tableau": ("Data", ["tableau", "looker", "qlik", "data visualization", "data visualisation", "matplotlib", "seaborn", "plotly"]),
    # --- ML / AI
    "Machine Learning": ("AI/ML", ["machine learning", "ml", "scikit-learn", "sklearn", "xgboost", "lightgbm", "random forest", "supervised learning", "feature engineering", "model deployment"]),
    "Deep Learning": ("AI/ML", ["deep learning", "neural networks", "cnn", "rnn", "lstm", "transformers", "computer vision", "opencv"]),
    "TensorFlow": ("AI/ML", ["tensorflow", "keras"]),
    "PyTorch": ("AI/ML", ["pytorch", "torch"]),
    "NLP": ("AI/ML", ["nlp", "natural language processing", "spacy", "nltk", "text mining", "hugging face", "huggingface", "bert"]),
    "LLMs & GenAI": ("AI/ML", ["llm", "llms", "large language model", "large language models", "generative ai", "genai", "gpt", "openai", "langchain", "rag", "retrieval augmented generation", "prompt engineering", "vector database", "embeddings"]),
    "MLOps": ("AI/ML", ["mlops", "mlflow", "kubeflow", "model monitoring", "sagemaker", "vertex ai"]),
    # --- cloud / devops
    "AWS": ("Cloud", ["aws", "amazon web services", "ec2", "s3", "lambda", "cloudformation"]),
    "Azure": ("Cloud", ["azure", "microsoft azure", "azure devops"]),
    "GCP": ("Cloud", ["gcp", "google cloud", "google cloud platform"]),
    "Docker": ("DevOps", ["docker", "containers", "containerization", "docker compose"]),
    "Kubernetes": ("DevOps", ["kubernetes", "k8s", "helm", "eks", "aks", "gke"]),
    "CI/CD": ("DevOps", ["ci/cd", "cicd", "jenkins", "github actions", "gitlab ci", "continuous integration", "continuous delivery", "continuous deployment", "circleci"]),
    "Terraform": ("DevOps", ["terraform", "infrastructure as code", "iac", "ansible", "pulumi"]),
    "Linux": ("DevOps", ["linux", "unix", "ubuntu", "centos"]),
    "Monitoring": ("DevOps", ["monitoring", "observability", "prometheus", "grafana", "datadog", "splunk", "new relic", "elk"]),
    "Networking": ("DevOps", ["networking", "tcp/ip", "dns", "load balancing", "load balancer", "nginx", "http"]),
    "Git": ("Tools", ["git", "github", "gitlab", "bitbucket", "version control"]),
    # --- testing / quality
    "Testing": ("Quality", ["unit testing", "unit tests", "pytest", "junit", "jest", "tdd", "test driven development", "integration testing", "test automation", "mocha", "cypress"]),
    "Selenium": ("Quality", ["selenium", "playwright", "automation testing", "qa automation", "manual testing", "test cases"]),
    # --- mobile
    "Android": ("Mobile", ["android", "android studio", "jetpack compose"]),
    "iOS": ("Mobile", ["ios", "xcode", "objective-c"]),
    "React Native": ("Mobile", ["react native", "flutter", "dart"]),
    # --- security
    "Cybersecurity": ("Security", ["cybersecurity", "cyber security", "information security", "infosec", "penetration testing", "pentest", "vulnerability assessment", "siem", "owasp", "soc analyst"]),
    # --- product / business / soft
    "Agile": ("Process", ["agile", "scrum", "kanban", "sprint planning", "sprints"]),
    "Jira": ("Process", ["jira", "confluence", "trello", "asana"]),
    "Project Management": ("Process", ["project management", "program management", "stakeholder management", "pmp", "roadmap", "product roadmap", "delivery management"]),
    "Product Management": ("Process", ["product management", "product manager", "user stories", "prd", "go to market", "gtm", "product strategy"]),
    "UI/UX Design": ("Design", ["ui/ux", "ux", "ui design", "user research", "wireframing", "wireframes", "prototyping", "figma", "adobe xd", "sketch", "user experience"]),
    "Communication": ("Soft skill", ["communication", "presentation skills", "written communication", "client communication", "collaboration", "cross functional", "cross-functional"]),
    "Leadership": ("Soft skill", ["leadership", "team lead", "mentoring", "mentorship", "led a team", "managed a team", "ownership"]),
    "Problem Solving": ("Soft skill", ["analytical skills", "critical thinking", "troubleshooting", "debugging"]),
    "SEO & Marketing": ("Business", ["seo", "sem", "digital marketing", "google analytics", "content marketing", "social media marketing", "email marketing", "campaign management"]),
    "Sales & CRM": ("Business", ["salesforce", "crm", "hubspot", "lead generation", "b2b sales", "account management", "business development"]),
    "Finance & Accounting": ("Business", ["financial analysis", "financial modeling", "financial modelling", "accounting", "tally", "gst", "budgeting", "forecasting", "valuation", "audit"]),
    "SAP": ("Business", ["sap", "sap fico", "sap abap", "erp", "oracle erp"]),
}

CATEGORY_WEIGHT = {
    "Soft skill": 0.5,
    "Process": 0.7,
    "Tools": 0.8,
}

_BOUNDARY_L = r"(?<![A-Za-z0-9+#])"
_BOUNDARY_R = r"(?![A-Za-z0-9+#])"


def _alias_pattern(alias: str) -> str:
    esc = re.escape(alias.lower())
    # tolerate hyphens/spaces/dots variation inside aliases ("node js" == "node.js")
    esc = esc.replace(r"\ ", r"[\s\-]+")
    return _BOUNDARY_L + esc + _BOUNDARY_R


# Names that are ordinary English words / single letters. Matching the bare name case-insensitively
# would count "go to market" as Go. They only match as a capitalised, standalone list item
# (e.g. "Python, Go, SQL"), or through their explicit aliases ("golang").
AMBIGUOUS_NAMES = {"Go", "R", "C"}
_LIST_ITEM = r"(?-i:(?<![A-Za-z0-9+#.\-]){name}(?=\s*(?:[,;|•/)\n]|$)))"


@lru_cache(maxsize=1)
def _compiled() -> dict[str, re.Pattern]:
    out: dict[str, re.Pattern] = {}
    for name, (_cat, aliases) in SKILLS.items():
        names = {a.lower() for a in aliases}
        if name not in AMBIGUOUS_NAMES:
            names.add(name.lower())
        parts = [_alias_pattern(a) for a in sorted(names, key=len, reverse=True)]
        if name in AMBIGUOUS_NAMES:
            parts.append(_LIST_ITEM.format(name=re.escape(name)))
        out[name] = re.compile("|".join(parts), re.IGNORECASE | re.MULTILINE)
    return out


def skill_counts(text: str) -> dict[str, int]:
    """Return {canonical skill: number of mentions} for skills present in text."""
    text = text or ""
    counts: dict[str, int] = {}
    for name, pat in _compiled().items():
        n = len(pat.findall(text))
        if n:
            counts[name] = n
    return counts


def category_of(skill: str) -> str:
    return SKILLS.get(skill, ("Other", []))[0]


def weight_of(skill: str) -> float:
    return CATEGORY_WEIGHT.get(category_of(skill), 1.0)
