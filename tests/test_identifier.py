"""Tests for the contact identification agent."""

import pytest

from agent.identifier import (
    _is_decision_maker,
    _score_contact,
    identify_contacts,
    run_identification_pipeline,
)
from agent.models import Company, Contact


class TestIsDecisionMaker:
    def test_ceo_is_decision_maker(self):
        assert _is_decision_maker("CEO") is True

    def test_vp_procurement_is_decision_maker(self):
        assert _is_decision_maker("VP of Procurement") is True

    def test_director_is_decision_maker(self):
        assert _is_decision_maker("Director of Operations") is True

    def test_junior_engineer_is_not_decision_maker(self):
        assert _is_decision_maker("Junior Software Engineer") is False

    def test_purchasing_manager_is_decision_maker(self):
        assert _is_decision_maker("Purchasing Manager") is True


class TestScoreContact:
    def test_ceo_scores_highest(self):
        ceo = Contact(name="Alice", title="CEO", company="Acme")
        vp = Contact(name="Bob", title="VP Operations", company="Acme")
        assert _score_contact(ceo) > _score_contact(vp)

    def test_procurement_bonus(self):
        vp_proc = Contact(name="Alice", title="VP Procurement", company="Acme")
        vp_ops = Contact(name="Bob", title="VP Operations", company="Acme")
        assert _score_contact(vp_proc) > _score_contact(vp_ops)

    def test_email_increases_score(self):
        with_email = Contact(name="Alice", title="Director", company="Acme", email="a@acme.com")
        without_email = Contact(name="Bob", title="Director", company="Acme")
        assert _score_contact(with_email) > _score_contact(without_email)

    def test_score_capped_at_one(self):
        contact = Contact(
            name="Alice",
            title="CEO",
            company="Acme",
            email="a@acme.com",
            phone="555-1234",
            linkedin="linkedin.com/in/alice",
        )
        assert _score_contact(contact) <= 1.0


class TestIdentifyContacts:
    def _company(self):
        return Company(name="Acme Manufacturing", industry="Manufacturing")

    def _raw_contacts(self):
        return [
            {"name": "Jane Smith", "title": "CEO", "email": "jane@acme.com"},
            {"name": "Bob Jones", "title": "Plant Manager"},
            {"name": "Carol White", "title": "VP Procurement", "phone": "555-0001"},
            {"name": "Dave Brown", "title": "Junior Engineer"},
            {"name": "Eve Green", "title": "Director of Supply Chain"},
        ]

    def test_returns_correct_type(self):
        result = identify_contacts(self._company(), self._raw_contacts())
        from agent.models import IdentificationResult
        assert isinstance(result, IdentificationResult)

    def test_total_count(self):
        result = identify_contacts(self._company(), self._raw_contacts())
        assert result.total_contacts_found == 5

    def test_priority_contacts_limited_to_top_n(self):
        result = identify_contacts(self._company(), self._raw_contacts(), top_n=3)
        assert len(result.priority_contacts) == 3

    def test_contacts_sorted_by_score_descending(self):
        result = identify_contacts(self._company(), self._raw_contacts())
        scores = [c.confidence_score for c in result.identified_contacts]
        assert scores == sorted(scores, reverse=True)

    def test_ceo_is_top_priority(self):
        result = identify_contacts(self._company(), self._raw_contacts(), top_n=1)
        assert result.priority_contacts[0].name == "Jane Smith"

    def test_summary_contains_company_name(self):
        result = identify_contacts(self._company(), self._raw_contacts())
        assert "Acme Manufacturing" in result.identification_summary

    def test_skips_contacts_missing_name_or_title(self):
        raw = [
            {"name": "", "title": "CEO"},
            {"name": "Alice", "title": ""},
            {"name": "Bob", "title": "Director"},
        ]
        result = identify_contacts(self._company(), raw)
        assert result.total_contacts_found == 1

    def test_decision_maker_flag(self):
        result = identify_contacts(self._company(), self._raw_contacts())
        ceo = next(c for c in result.identified_contacts if c.name == "Jane Smith")
        engineer = next(c for c in result.identified_contacts if c.name == "Dave Brown")
        assert ceo.decision_maker is True
        assert engineer.decision_maker is False


class TestRunIdentificationPipeline:
    def test_end_to_end(self):
        company_data = {"name": "Bolt Corp", "industry": "Manufacturing", "size": "500-1000"}
        contacts_data = [
            {"name": "Tom Hardy", "title": "COO", "email": "tom@bolt.com"},
            {"name": "Sara Lee", "title": "Procurement Manager"},
        ]
        result = run_identification_pipeline(company_data, contacts_data, top_n=2)
        assert result.company.name == "Bolt Corp"
        assert result.total_contacts_found == 2
        assert len(result.priority_contacts) == 2
