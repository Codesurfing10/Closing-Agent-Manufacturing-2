from dataclasses import dataclass, field
from typing import Optional


@dataclass
class Contact:
    name: str
    title: str
    company: str
    email: Optional[str] = None
    phone: Optional[str] = None
    linkedin: Optional[str] = None
    department: Optional[str] = None
    decision_maker: bool = False
    confidence_score: float = 0.0
    notes: str = ""

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "title": self.title,
            "company": self.company,
            "email": self.email,
            "phone": self.phone,
            "linkedin": self.linkedin,
            "department": self.department,
            "decision_maker": self.decision_maker,
            "confidence_score": self.confidence_score,
            "notes": self.notes,
        }


@dataclass
class Company:
    name: str
    industry: str
    size: Optional[str] = None
    website: Optional[str] = None
    location: Optional[str] = None
    contacts: list = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "industry": self.industry,
            "size": self.size,
            "website": self.website,
            "location": self.location,
            "contacts": [c.to_dict() for c in self.contacts],
        }


@dataclass
class IdentificationResult:
    company: Company
    identified_contacts: list
    priority_contacts: list
    total_contacts_found: int
    identification_summary: str

    def to_dict(self) -> dict:
        return {
            "company": self.company.to_dict(),
            "identified_contacts": [c.to_dict() for c in self.identified_contacts],
            "priority_contacts": [c.to_dict() for c in self.priority_contacts],
            "total_contacts_found": self.total_contacts_found,
            "identification_summary": self.identification_summary,
        }
