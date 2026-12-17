HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/138.0.0.0 Safari/537.36"
    )
}

# ----------------------------
# Networking configuration
# ----------------------------

REQUEST_TIMEOUT = 20
MAX_RETRIES = 3
BACKOFF_FACTOR = 2

# ----------------------------
# Output configuration
# ----------------------------

TOP_PRIORITY_LIMIT = 30

# ----------------------------
# Search configuration
# ----------------------------

SOURCE_SEARCH_TERMS = [
    "healthcare ai",
    "clinical ai",
    "medical data",
    "healthcare product",
    "healthcare operations",
]

# ----------------------------
# Scoring dictionaries
# ----------------------------

HEALTHCARE_TERMS = {
    "healthcare": 8,
    "health care": 8,
    "clinical": 8,
    "medical": 7,
    "hospital": 6,
    "patient": 6,
    "clinician": 6,
    "telehealth": 6,
    "telemedicine": 6,
    "digital health": 7,
    "healthtech": 7,
    "ehr": 7,
    "emr": 7,
    "fhir": 7,
    "hl7": 7,
    "radiology": 6,
    "care coordination": 6,
    "provider": 4,
    "payer": 4,
    "claims": 4,
    "revenue cycle": 5,
}

AI_DATA_TERMS = {
    "ai": 7,
    "artificial intelligence": 8,
    "machine learning": 8,
    "ml": 6,
    "llm": 7,
    "generative ai": 8,
    "nlp": 6,
    "predictive analytics": 7,
    "data science": 7,
    "data scientist": 7,
    "data analyst": 6,
    "analytics": 5,
    "business intelligence": 5,
    "bi analyst": 5,
    "sql": 4,
    "python": 4,
    "model": 4,
    "automation": 4,
}

CLINICAL_WORKFLOW_TERMS = {
    "workflow": 7,
    "clinical workflow": 9,
    "operations": 6,
    "clinical operations": 8,
    "implementation": 6,
    "solutions": 4,
    "process improvement": 6,
    "care operations": 7,
    "patient access": 6,
    "patient intake": 6,
    "triage": 5,
    "scheduling": 4,
    "utilization management": 6,
    "prior authorization": 6,
    "case management": 5,
}

PRODUCT_SYSTEMS_TERMS = {
    "product manager": 8,
    "product owner": 8,
    "product analyst": 7,
    "product operations": 7,
    "product": 4,
    "roadmap": 5,
    "requirements": 5,
    "user research": 5,
    "stakeholder": 4,
    "systems": 5,
    "platform": 4,
    "solution design": 5,
}

REMOTE_TERMS = {
    "remote": 6,
    "work from home": 6,
    "distributed": 4,
    "anywhere": 4,
    "worldwide": 4,
}

LOCATION_PENALTY_TERMS = {
    "on-site": 12,
    "onsite": 12,
    "in-office": 12,
    "in office": 12,
    "hybrid": 8,
    "office requirement": 8,
}
