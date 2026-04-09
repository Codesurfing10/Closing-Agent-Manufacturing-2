"""
Contact Identification Agent

Identifies key contacts (decision-makers and influencers) within target companies
for manufacturing sales closing activities.
"""

import re
from typing import List, Optional

from .models import Company, Contact, IdentificationResult

# Titles that indicate decision-making authority in manufacturing
DECISION_MAKER_TITLES = [
    "ceo", "chief executive", "president", "owner", "founder",
    "coo", "chief operating", "vp", "vice president",
    "director", "head of", "manager", "procurement", "purchasing",
    "supply chain", "operations", "plant manager", "facility manager",
    "chief procurement", "cpo",
]

# Departments relevant to manufacturing sales
RELEVANT_DEPARTMENTS = [
    "procurement", "purchasing", "operations", "supply chain",
    "manufacturing", "production", "engineering", "facilities",
    "finance", "executive",
]


def _normalize(text: str) -> str:
    return text.lower().strip()


def _is_decision_maker(title: str) -> bool:
    """Determine if a title indicates decision-making authority."""
    normalized = _normalize(title)
    return any(keyword in normalized for keyword in DECISION_MAKER_TITLES)


def _score_contact(contact: Contact) -> float:
    """Score a contact based on relevance for closing manufacturing deals."""
    score = 0.0

    title_lower = _normalize(contact.title)

    # Higher weight for C-suite and VP
    if any(t in title_lower for t in ["ceo", "coo", "cpo", "president", "owner", "founder"]):
        score += 1.0
    elif any(t in title_lower for t in ["vp", "vice president", "director"]):
        score += 0.8
    elif any(t in title_lower for t in ["head of", "manager"]):
        score += 0.6

    # Bonus for procurement/purchasing roles
    if any(t in title_lower for t in ["procurement", "purchasing", "supply chain"]):
        score += 0.3

    # Bonus for having contact details
    if contact.email:
        score += 0.1
    if contact.phone:
        score += 0.1
    if contact.linkedin:
        score += 0.05

    return min(score, 1.0)


def _extract_department(title: str) -> str:
    """Infer department from job title."""
    title_lower = _normalize(title)
    for dept in RELEVANT_DEPARTMENTS:
        if dept in title_lower:
            return dept.title()
    if any(t in title_lower for t in ["ceo", "coo", "president", "owner", "founder"]):
        return "Executive"
    return "Unknown"


def identify_contacts(
    company: Company,
    raw_contacts: List[dict],
    top_n: int = 5,
) -> IdentificationResult:
    """
    Identify and rank contacts from a raw list for a given company.

    Args:
        company: The target Company object.
        raw_contacts: List of dicts with keys: name, title, and optionally
                      email, phone, linkedin.
        top_n: Number of top-priority contacts to surface.

    Returns:
        IdentificationResult with ranked and scored contacts.
    """
    identified: List[Contact] = []

    for raw in raw_contacts:
        name = raw.get("name", "").strip()
        title = raw.get("title", "").strip()
        if not name or not title:
            continue

        contact = Contact(
            name=name,
            title=title,
            company=company.name,
            email=raw.get("email"),
            phone=raw.get("phone"),
            linkedin=raw.get("linkedin"),
            decision_maker=_is_decision_maker(title),
        )
        contact.department = _extract_department(title)
        contact.confidence_score = _score_contact(contact)
        identified.append(contact)

    # Sort by confidence score descending
    identified.sort(key=lambda c: c.confidence_score, reverse=True)
    company.contacts = identified

    priority = identified[:top_n]

    summary_lines = [
        f"Identified {len(identified)} contact(s) at {company.name}.",
        f"Top {len(priority)} priority contact(s) surfaced for closing outreach.",
    ]
    if priority:
        top_names = ", ".join(c.name for c in priority[:3])
        summary_lines.append(f"Recommended first contacts: {top_names}.")

    return IdentificationResult(
        company=company,
        identified_contacts=identified,
        priority_contacts=priority,
        total_contacts_found=len(identified),
        identification_summary=" ".join(summary_lines),
    )


def run_identification_pipeline(
    company_data: dict,
    contacts_data: List[dict],
    top_n: int = 5,
) -> IdentificationResult:
    """
    Convenience function: build models from raw dicts and run identification.

    Args:
        company_data: Dict with keys: name, industry, and optionally
                      size, website, location.
        contacts_data: List of contact dicts (see identify_contacts).
        top_n: Number of top-priority contacts to return.

    Returns:
        IdentificationResult.
    """
    company = Company(
        name=company_data["name"],
        industry=company_data["industry"],
        size=company_data.get("size"),
        website=company_data.get("website"),
        location=company_data.get("location"),
    )
    return identify_contacts(company, contacts_data, top_n=top_n)
