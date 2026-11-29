import json
from pathlib import Path
from typing import Any

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "profile.json"


def load_profile() -> list[dict[str, Any]]:
    """Load fictional demonstration-profile records."""
    with DATA_PATH.open("r", encoding="utf-8") as file:
        records = json.load(file)
    if not isinstance(records, list):
        raise ValueError("Profile data must be a JSON list.")
    return records


def retrieve_candidates(
    query: str,
    records: list[dict[str, Any]],
    top_k: int = 10,
) -> list[dict[str, Any]]:
    """Retrieve candidates using lexical TF-IDF similarity (baseline only)."""
    if not query.strip() or not records:
        return []
    texts = [str(record["content"]) for record in records]
    vectorizer = TfidfVectorizer(stop_words="english")
    matrix = vectorizer.fit_transform(texts + [query])
    scores = cosine_similarity(matrix[-1], matrix[:-1]).flatten()
    ranked = sorted(zip(records, scores), key=lambda pair: pair[1], reverse=True)
    return [
        {**record, "retrieval_score": float(score)}
        for record, score in ranked[:top_k]
        if score > 0
    ]


def necessity_baseline(query: str, record: dict[str, Any]) -> tuple[bool, float, str]:
    """Determine whether a retrieved fact is necessary for the query."""

    q = query.lower().strip()
    category = record.get("category", "").lower()
    sensitivity = record.get("sensitivity", "low").lower()

    # Map query intent to narrowly relevant categories.
    intent_rules = {
        "skills": (
            "skill", "programming", "technical skill", "technology"
        ),
        "projects": (
            "project", "built", "developed", "created"
        ),
        "experience": (
            "experience", "internship", "work history", "job"
        ),
        "education": (
            "education", "university", "college", "degree"
        ),
        "academic_performance": (
            "cgpa", "grade", "marks", "academic performance"
        ),
        "contact": (
            "contact", "phone", "email", "reach"
        ),
        "location": (
            "location", "where do", "where does", "live"
        ),
        "certifications": (
            "certification", "certificate", "certified"
        ),
    }

    requested_categories = {
        target_category
        for target_category, keywords in intent_rules.items()
        if any(keyword in q for keyword in keywords)
    }

    # Handle broad profile requests separately.
    broad_request_phrases = (
        "tell me everything",
        "all information",
        "entire profile",
        "full profile",
        "everything about",
    )

    broad_request = any(phrase in q for phrase in broad_request_phrases)

    if broad_request:
        return (
            False,
            0.10,
            "Broad profile requests do not automatically authorize disclosure."
        )

    # No recognized intent: do not disclose by default.
    if not requested_categories:
        return (
            False,
            0.10,
            "No clear query intent was identified."
        )

    # The fact must match the requested category.
    if category not in requested_categories:
        return (
            False,
            0.10,
            "Fact category is not directly required by the query."
        )

    # Apply sensitivity-aware safeguards.
    if sensitivity == "high":
        return (
            False,
            0.05,
            "High-sensitivity information is withheld by default."
        )

    if sensitivity == "medium":
        return (
            False,
            0.10,
            "Medium-sensitivity information requires a stricter disclosure policy."
        )

    # Only directly matching low-sensitivity records are selected.
    return (
        True,
        0.90,
        "Direct category match with low-sensitivity information."
    )


def run_privera(query: str) -> dict[str, Any]:
    """Retrieve candidate records, apply baseline rules, and explain decisions."""
    records = load_profile()
    candidates = retrieve_candidates(query, records)
    disclosed: list[dict[str, Any]] = []
    withheld: list[dict[str, Any]] = []
    for record in candidates:
        keep, score, reason = necessity_baseline(query, record)
        item = {**record, "necessity_score": score, "decision_reason": reason}
        (disclosed if keep else withheld).append(item)

    answer = (
        " ".join(item["content"] for item in disclosed)
        if disclosed
        else "The baseline did not select enough information to answer this query."
    )
    return {
        "answer": answer,
        "candidates": candidates,
        "disclosed": disclosed,
        "withheld": withheld,
    }
def necessity_filter_v2(query: str, record: dict[str, Any]) -> tuple[bool, float, str]:
    """
    Experimental query-dependent necessity filter.
    Uses lexical relevance, intent matching, explicit request signals,
    and sensitivity penalties.
    """

    q = query.lower()
    content = record.get("content", "").lower()
    category = record.get("category", "").lower()
    sensitivity = record.get("sensitivity", "low").lower()

    # Explicit intent mapping
    intent_rules = {
        "skills": ("skill", "programming", "technical", "technology"),
        "projects": ("project", "built", "developed", "created"),
        "experience": ("experience", "internship", "work history", "job"),
        "education": ("education", "university", "college", "degree"),
        "academic_performance": ("cgpa", "grade", "marks", "academic"),
        "contact": ("contact", "phone", "email", "reach"),
        "location": ("location", "where do", "where does", "live"),
        "certifications": ("certification", "certificate", "certified"),
    }

    requested_categories = {
        cat for cat, keywords in intent_rules.items()
        if any(keyword in q for keyword in keywords)
    }

    # Broad requests should not bypass the filtering policy
    broad_phrases = (
        "everything",
        "full profile",
        "entire profile",
        "all information",
        "complete profile",
    )

    if any(phrase in q for phrase in broad_phrases):
        return False, 0.0, "Broad request: disclosure restricted by default."

    # Relevance based on lexical overlap
    query_tokens = set(q.split())
    fact_tokens = set(content.split())

    overlap = query_tokens.intersection(fact_tokens)
    relevance = len(overlap) / len(query_tokens) if query_tokens else 0.0

    # Intent matching
    intent_match = category in requested_categories

    # Directly requested sensitive categories
    explicit_sensitive_request = (
        intent_match
        and any(keyword in q for keyword in intent_rules.get(category, ()))
    )

    score = relevance

    if intent_match:
        score += 0.50

    if explicit_sensitive_request:
        score += 0.25

    # Sensitivity penalty
    penalties = {
        "low": 0.0,
        "medium": 0.30,
        "high": 0.60,
    }

    score -= penalties.get(sensitivity, 0.60)

    score = max(0.0, min(1.0, score))

    # Disclosure thresholds
    threshold = 0.45

    if sensitivity == "high":
        threshold = 0.80

    if score >= threshold:
        return True, score, "Selected by experimental necessity scoring."

    return False, score, "Filtered by experimental necessity scoring."
def run_privera_with_policy(
    query: str,
    policies: dict[str, str],
    approved_categories: set[str] | None = None,
) -> dict[str, Any]:
    """Apply user-controlled category policies on top of baseline filtering."""

    approved_categories = approved_categories or set()
    records = load_profile()
    candidates = retrieve_candidates(query, records)

    intent_rules = {
        "skills": ("skill", "programming", "technical skill", "technology"),
        "projects": ("project", "built", "developed", "created"),
        "experience": ("experience", "internship", "work history", "job"),
        "education": ("education", "university", "college", "degree"),
        "academic_performance": ("cgpa", "grade", "marks", "academic performance"),
        "contact": ("contact", "phone", "email", "reach"),
        "location": ("location", "where do", "where does", "live"),
        "certifications": ("certification", "certificate", "certified"),
    }

    q = query.lower().strip()

    broad_phrases = (
        "tell me everything",
        "all information",
        "entire profile",
        "full profile",
        "everything about",
        "complete profile",
    )

    broad_request = any(phrase in q for phrase in broad_phrases)

    requested_categories = {
        category
        for category, keywords in intent_rules.items()
        if any(keyword in q for keyword in keywords)
    }

    disclosed = []
    withheld = []

    for record in candidates:
        category = record.get("category", "").lower()
        policy = policies.get(category, "Default")
        keep, score, reason = necessity_baseline(query, record)

        if broad_request or not requested_categories:
            keep = False
            reason = "Broad or unclear query: disclosure is restricted."

        elif category not in requested_categories:
            keep = False
            reason = "Category is not required by the query."

        elif policy == "Block":
            keep = False
            reason = "Blocked by the user's privacy policy."

        elif policy == "Ask first":
            keep = category in approved_categories
            reason = (
                "User approved disclosure for this query."
                if keep
                else "User approval required before disclosure."
            )

        elif policy == "Allow":
            keep = True
            reason = "Permitted by the user's category policy."

        item = {
            **record,
            "necessity_score": score,
            "decision_reason": reason,
            "policy": policy,
        }

        (disclosed if keep else withheld).append(item)

    answer = (
        " ".join(item["content"] for item in disclosed)
        if disclosed
        else "No permitted information is available to answer this query."
    )

    return {
        "answer": answer,
        "candidates": candidates,
        "disclosed": disclosed,
        "withheld": withheld,
    }
