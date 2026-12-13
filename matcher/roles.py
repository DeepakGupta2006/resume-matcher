"""Role catalogue used for 'which role do I fit' suggestions."""
from __future__ import annotations

# role -> dict(core=[skills that define the role], bonus=[nice to have], titles=[title keywords], level_note)
ROLES: dict[str, dict] = {
    "Backend Developer": {
        "core": ["SQL", "REST APIs", "Git", "Data Structures & Algorithms"],
        "any_of": ["Python", "Java", "Node.js", "Go", "C#", ".NET"],
        "bonus": ["Django", "Flask", "FastAPI", "Spring Boot", "Microservices", "Docker", "Redis", "System Design", "Testing"],
        "titles": ["backend", "back end", "back-end", "software engineer", "software developer", "api developer"],
    },
    "Frontend Developer": {
        "core": ["JavaScript", "HTML", "CSS", "React", "Git"],
        "bonus": ["TypeScript", "Angular", "Vue", "Responsive Design", "Accessibility", "Testing", "REST APIs", "UI/UX Design"],
        "titles": ["frontend", "front end", "front-end", "ui developer", "web developer"],
    },
    "Full Stack Developer": {
        "core": ["JavaScript", "React", "Node.js", "SQL", "REST APIs", "Git"],
        "bonus": ["TypeScript", "MongoDB", "Docker", "AWS", "CI/CD", "Testing", "Python", "Django"],
        "titles": ["full stack", "full-stack", "fullstack", "web developer", "software engineer"],
    },
    "Data Analyst": {
        "core": ["SQL", "Excel", "Data Analysis", "Tableau", "Power BI"],
        "bonus": ["Python", "Pandas", "Communication", "ETL", "Snowflake", "R"],
        "titles": ["data analyst", "business analyst", "analytics", "bi analyst", "reporting analyst"],
    },
    "Data Scientist": {
        "core": ["Python", "Machine Learning", "SQL", "Pandas", "Data Analysis"],
        "bonus": ["Deep Learning", "TensorFlow", "PyTorch", "NLP", "Spark", "Tableau", "MLOps", "R", "Communication"],
        "titles": ["data scientist", "ml engineer", "machine learning", "research scientist"],
    },
    "Machine Learning Engineer": {
        "core": ["Python", "Machine Learning", "Deep Learning", "PyTorch", "Docker"],
        "bonus": ["TensorFlow", "MLOps", "AWS", "Kubernetes", "NLP", "LLMs & GenAI", "CI/CD", "Spark", "SQL"],
        "titles": ["machine learning engineer", "ml engineer", "ai engineer", "applied scientist"],
    },
    "GenAI / LLM Engineer": {
        "core": ["Python", "LLMs & GenAI", "NLP", "REST APIs"],
        "bonus": ["FastAPI", "Docker", "AWS", "Deep Learning", "PyTorch", "MLOps", "Elasticsearch", "Redis"],
        "titles": ["genai", "llm", "ai engineer", "prompt engineer", "nlp engineer"],
    },
    "Data Engineer": {
        "core": ["Python", "SQL", "ETL", "Spark", "Airflow"],
        "bonus": ["Kafka", "Snowflake", "AWS", "Hadoop", "Docker", "Linux", "Git", "NoSQL"],
        "titles": ["data engineer", "etl developer", "big data", "analytics engineer"],
    },
    "DevOps / Cloud Engineer": {
        "core": ["Linux", "Docker", "Kubernetes", "CI/CD", "AWS", "Terraform"],
        "bonus": ["Azure", "GCP", "Monitoring", "Bash", "Python", "Networking", "Git"],
        "titles": ["devops", "sre", "site reliability", "cloud engineer", "platform engineer", "infrastructure"],
    },
    "QA / Test Automation Engineer": {
        "core": ["Testing", "Selenium", "Agile", "Jira"],
        "bonus": ["Python", "Java", "CI/CD", "REST APIs", "SQL", "Git", "Linux"],
        "titles": ["qa", "quality assurance", "sdet", "test engineer", "tester", "automation engineer"],
    },
    "Android / Mobile Developer": {
        "core": ["Android", "Kotlin", "Java", "Git"],
        "bonus": ["iOS", "Swift", "React Native", "REST APIs", "Testing", "UI/UX Design", "CI/CD"],
        "titles": ["android", "ios", "mobile developer", "flutter"],
    },
    "Cybersecurity Analyst": {
        "core": ["Cybersecurity", "Networking", "Linux"],
        "bonus": ["Python", "Monitoring", "AWS", "Bash", "Communication"],
        "titles": ["security analyst", "soc", "cyber", "infosec", "penetration tester"],
    },
    "Product Manager": {
        "core": ["Product Management", "Agile", "Communication", "Data Analysis"],
        "bonus": ["Jira", "UI/UX Design", "SQL", "Project Management", "Leadership", "SEO & Marketing"],
        "titles": ["product manager", "product owner", "associate product manager", "apm"],
    },
    "Project / Delivery Manager": {
        "core": ["Project Management", "Agile", "Communication", "Leadership", "Jira"],
        "bonus": ["Excel", "Product Management", "Finance & Accounting"],
        "titles": ["project manager", "program manager", "scrum master", "delivery manager"],
    },
    "UI/UX Designer": {
        "core": ["UI/UX Design", "Accessibility", "Responsive Design"],
        "bonus": ["HTML", "CSS", "Communication", "Product Management", "Agile"],
        "titles": ["ui/ux", "ux designer", "product designer", "ui designer"],
    },
    "Digital Marketing Specialist": {
        "core": ["SEO & Marketing", "Data Analysis", "Communication"],
        "bonus": ["Excel", "Tableau", "Sales & CRM", "Project Management"],
        "titles": ["digital marketing", "seo", "marketing executive", "growth"],
    },
    "Business Development / Sales": {
        "core": ["Sales & CRM", "Communication"],
        "bonus": ["Excel", "SEO & Marketing", "Leadership", "Finance & Accounting"],
        "titles": ["business development", "sales executive", "account manager", "bdm"],
    },
    "Finance / Accounting Analyst": {
        "core": ["Finance & Accounting", "Excel"],
        "bonus": ["SQL", "Power BI", "SAP", "Data Analysis", "Communication"],
        "titles": ["financial analyst", "accountant", "finance executive", "auditor"],
    },
    "SAP / ERP Consultant": {
        "core": ["SAP", "SQL"],
        "bonus": ["Finance & Accounting", "Project Management", "Communication", "Excel"],
        "titles": ["sap", "erp consultant", "functional consultant"],
    },
}
