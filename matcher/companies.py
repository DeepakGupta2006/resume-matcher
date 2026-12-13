"""Company profiles for target-company advice.

IMPORTANT: these are *general, publicly observable hiring patterns* (what kinds of
skills each type of employer usually screens for). They are not official
requirements and they do not predict an offer. Always read the real job posting.
"""
from __future__ import annotations

COMPANIES: dict[str, dict] = {
    # ---- Big tech / product
    "Google": {"type": "Big Tech", "focus": ["Data Structures & Algorithms", "System Design", "Python", "Java", "C++", "Go", "Machine Learning", "GCP"],
        "roles": ["Backend Developer", "Machine Learning Engineer", "Data Scientist", "DevOps / Cloud Engineer"],
        "tips": ["Lead with problem-solving depth: algorithms, complexity, scale.", "Quantify impact (latency, users, cost, accuracy).", "Show ownership of projects end to end, not just tasks."]},
    "Microsoft": {"type": "Big Tech", "focus": ["C#", ".NET", "Azure", "Data Structures & Algorithms", "System Design", "Python", "TypeScript"],
        "roles": ["Backend Developer", "Full Stack Developer", "DevOps / Cloud Engineer", "Product Manager"],
        "tips": ["Mention Azure / .NET / TypeScript projects if you have them.", "Show collaboration and growth mindset with concrete examples.", "Keep bullets impact-first."]},
    "Amazon": {"type": "Big Tech", "focus": ["Data Structures & Algorithms", "System Design", "Java", "AWS", "Python", "Microservices", "Leadership"],
        "roles": ["Backend Developer", "Data Engineer", "DevOps / Cloud Engineer", "Machine Learning Engineer"],
        "tips": ["Write bullets that show ownership, deliver results, and customer focus.", "Use numbers: scale, savings, latency, revenue.", "AWS services you have really used are a strong plus."]},
    "Meta": {"type": "Big Tech", "focus": ["Data Structures & Algorithms", "System Design", "Python", "C++", "React", "Machine Learning"],
        "roles": ["Backend Developer", "Frontend Developer", "Machine Learning Engineer"],
        "tips": ["Emphasise fast shipping and measurable product impact.", "Show large-scale or high-traffic work."]},
    "Apple": {"type": "Big Tech", "focus": ["Swift", "iOS", "C++", "Data Structures & Algorithms", "Testing", "UI/UX Design"],
        "roles": ["Android / Mobile Developer", "Backend Developer", "QA / Test Automation Engineer"],
        "tips": ["Craft, quality and attention to detail matter - keep the resume clean and precise."]},
    "Adobe": {"type": "Big Tech", "focus": ["Java", "JavaScript", "React", "Data Structures & Algorithms", "System Design", "AWS", "Machine Learning"],
        "roles": ["Full Stack Developer", "Backend Developer", "Frontend Developer"],
        "tips": ["Product thinking and clean UI engineering stand out."]},
    "Atlassian": {"type": "Big Tech", "focus": ["Java", "React", "TypeScript", "AWS", "Microservices", "Agile", "Testing"],
        "roles": ["Full Stack Developer", "Backend Developer", "Frontend Developer"],
        "tips": ["Show teamwork, code quality and testing habits."]},
    "NVIDIA": {"type": "AI / Hardware", "focus": ["C++", "Python", "Deep Learning", "PyTorch", "Machine Learning", "Linux"],
        "roles": ["Machine Learning Engineer", "Backend Developer", "Data Scientist"],
        "tips": ["Deep-learning projects with performance/optimisation results are valued."]},
    "Salesforce": {"type": "Enterprise SaaS", "focus": ["Java", "Sales & CRM", "JavaScript", "REST APIs", "Microservices", "AWS"],
        "roles": ["Backend Developer", "Full Stack Developer", "Product Manager"],
        "tips": ["Customer-impact framing works well for enterprise SaaS."]},
    "Oracle": {"type": "Enterprise SaaS", "focus": ["Java", "SQL", "Microservices", "Linux", "System Design", "Kubernetes"],
        "roles": ["Backend Developer", "DevOps / Cloud Engineer", "Data Engineer"],
        "tips": ["Strong SQL/database fundamentals and Java are common screens."]},
    # ---- Indian IT services
    "TCS": {"type": "IT Services", "focus": ["Java", "Python", "SQL", "Agile", "Testing", "Communication", "Git"],
        "roles": ["Backend Developer", "QA / Test Automation Engineer", "SAP / ERP Consultant", "Data Analyst"],
        "tips": ["Clear fundamentals, certifications and communication skills matter.", "List internships, projects and certifications prominently."]},
    "Infosys": {"type": "IT Services", "focus": ["Java", "Python", "SQL", "Agile", "Testing", "Communication", "AWS"],
        "roles": ["Backend Developer", "QA / Test Automation Engineer", "Data Analyst"],
        "tips": ["Fundamentals plus adaptability: show you learn new tools quickly."]},
    "Wipro": {"type": "IT Services", "focus": ["Java", "Python", "SQL", "Testing", "Agile", "AWS", "Communication"],
        "roles": ["Backend Developer", "QA / Test Automation Engineer", "DevOps / Cloud Engineer"],
        "tips": ["Certifications (AWS/Azure) and project exposure help."]},
    "HCLTech": {"type": "IT Services", "focus": ["Java", "Python", "SQL", "Linux", "Networking", "Cybersecurity", "AWS"],
        "roles": ["Backend Developer", "DevOps / Cloud Engineer", "Cybersecurity Analyst"],
        "tips": ["Infrastructure, support and engineering fundamentals are common themes."]},
    "Cognizant": {"type": "IT Services", "focus": ["Java", "Python", "SQL", "Testing", "Agile", "Azure", "Communication"],
        "roles": ["Backend Developer", "QA / Test Automation Engineer", "Data Analyst"],
        "tips": ["Client-facing communication and delivery experience matter."]},
    "Accenture": {"type": "Consulting", "focus": ["Communication", "Project Management", "Agile", "SQL", "Azure", "AWS", "SAP"],
        "roles": ["Project / Delivery Manager", "SAP / ERP Consultant", "Data Analyst", "Backend Developer"],
        "tips": ["Show client impact, teamwork and adaptability across technologies."]},
    "Capgemini": {"type": "Consulting", "focus": ["Java", "SQL", "Agile", "Communication", "Testing", "SAP", "Azure"],
        "roles": ["Backend Developer", "SAP / ERP Consultant", "QA / Test Automation Engineer"],
        "tips": ["Certifications and structured project descriptions help."]},
    "Deloitte": {"type": "Consulting", "focus": ["Data Analysis", "Excel", "SQL", "Communication", "Project Management", "Finance & Accounting", "Power BI"],
        "roles": ["Data Analyst", "Finance / Accounting Analyst", "Project / Delivery Manager"],
        "tips": ["Structured, business-impact writing with analytical depth."]},
    # ---- Indian product / startups
    "Flipkart": {"type": "Product Startup", "focus": ["Java", "Data Structures & Algorithms", "System Design", "Microservices", "Kafka", "Redis", "Machine Learning"],
        "roles": ["Backend Developer", "Data Scientist", "Data Engineer"],
        "tips": ["E-commerce scale: show performance, reliability and data-driven work."]},
    "Swiggy": {"type": "Product Startup", "focus": ["Java", "Go", "Python", "System Design", "Kafka", "Machine Learning", "Data Analysis"],
        "roles": ["Backend Developer", "Data Scientist", "Data Analyst"],
        "tips": ["Fast-moving ops + data: highlight shipped features and metrics."]},
    "Razorpay": {"type": "Fintech", "focus": ["Go", "Java", "Python", "System Design", "Microservices", "SQL", "Kafka", "Testing"],
        "roles": ["Backend Developer", "Full Stack Developer", "Data Engineer"],
        "tips": ["Reliability, correctness and API design matter in payments."]},
    "Zerodha": {"type": "Fintech", "focus": ["Go", "Python", "SQL", "Linux", "Redis", "System Design"],
        "roles": ["Backend Developer", "DevOps / Cloud Engineer"],
        "tips": ["Simple, efficient engineering and personal projects are respected."]},
    "Paytm": {"type": "Fintech", "focus": ["Java", "Microservices", "SQL", "Kafka", "Redis", "Data Structures & Algorithms"],
        "roles": ["Backend Developer", "Full Stack Developer", "Android / Mobile Developer"],
        "tips": ["Show high-volume transaction systems or app work if you have it."]},
    "Zoho": {"type": "Product Company", "focus": ["Java", "Data Structures & Algorithms", "SQL", "JavaScript", "Problem Solving", "OOP"],
        "roles": ["Backend Developer", "Full Stack Developer"],
        "tips": ["Strong programming fundamentals and problem solving come first."]},
    "Freshworks": {"type": "Product Company", "focus": ["Ruby", "JavaScript", "React", "AWS", "Microservices", "SQL", "Testing"],
        "roles": ["Full Stack Developer", "Backend Developer", "Frontend Developer"],
        "tips": ["SaaS product thinking and clean full-stack work."]},
    # ---- Finance / analytics
    "Goldman Sachs": {"type": "Finance", "focus": ["Java", "Python", "Data Structures & Algorithms", "SQL", "System Design", "Finance & Accounting"],
        "roles": ["Backend Developer", "Data Scientist", "Finance / Accounting Analyst"],
        "tips": ["Rigour, accuracy and quantitative thinking are key."]},
    "JPMorgan Chase": {"type": "Finance", "focus": ["Java", "Python", "SQL", "Spring Boot", "AWS", "Microservices", "Agile"],
        "roles": ["Backend Developer", "Data Engineer", "DevOps / Cloud Engineer"],
        "tips": ["Enterprise Java, cloud and testing discipline are common themes."]},
    "Databricks": {"type": "Data / AI", "focus": ["Spark", "Python", "Scala", "SQL", "ETL", "Machine Learning", "AWS", "System Design"],
        "roles": ["Data Engineer", "Machine Learning Engineer", "Backend Developer"],
        "tips": ["Distributed data processing experience is the standout."]},
}

COMPANY_TYPES: dict[str, str] = {
    "Big Tech": "Algorithms, system design and measurable impact decide the screen.",
    "IT Services": "Fundamentals, certifications, communication and willingness to learn.",
    "Consulting": "Client communication, structured thinking and delivery.",
    "Product Startup": "Shipped features, ownership and speed.",
    "Fintech": "Reliability, backend depth and data correctness.",
    "Product Company": "Core programming strength and clean projects.",
    "Enterprise SaaS": "Solid backend/database skills and customer impact.",
    "Finance": "Accuracy, quantitative skills and enterprise engineering.",
    "Data / AI": "Distributed data and ML depth.",
    "AI / Hardware": "Low-level performance and deep-learning depth.",
}


def find_company(name: str) -> tuple[str, dict] | None:
    """Case-insensitive lookup that tolerates small variations (e.g. 'tcs ltd')."""
    n = (name or "").strip().lower()
    if not n:
        return None
    for key, prof in COMPANIES.items():
        k = key.lower()
        if n == k or k in n or n in k and len(n) >= 3:
            return key, prof
    return None
