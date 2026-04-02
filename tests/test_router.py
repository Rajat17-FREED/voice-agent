import pytest
from agent.router import UseCaseRouter
from use_cases.base import UseCase


def test_router_discovers_use_cases():
    router = UseCaseRouter()
    names = router.available_use_cases()
    assert "general_inquiry" in names
    assert "debt_counseling" in names
    assert "payment_support" in names
    assert "credit_education" in names


def test_router_returns_use_case():
    router = UseCaseRouter()
    uc = router.get("general_inquiry")
    assert isinstance(uc, UseCase)
    assert uc.name == "general_inquiry"
    assert isinstance(uc.system_prompt, str)
    assert len(uc.system_prompt) > 0


def test_router_default_fallback():
    router = UseCaseRouter()
    uc = router.get("nonexistent_use_case")
    assert uc.name == "general_inquiry"


def test_router_from_metadata_with_use_case():
    router = UseCaseRouter()
    uc = router.from_metadata({"use_case": "debt_counseling"})
    assert uc.name == "debt_counseling"


def test_router_from_metadata_without_use_case():
    router = UseCaseRouter()
    uc = router.from_metadata({})
    assert uc.name == "general_inquiry"
