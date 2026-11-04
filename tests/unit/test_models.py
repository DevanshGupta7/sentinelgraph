import pytest
from pydantic import ValidationError

from app.models.requests import ExpensiveRequest, SearchRequest


def test_search_request_valid_data():
    request = SearchRequest(query="Suspicious traffic")

    assert request.query == "Suspicious traffic"


def test_search_request_missing_query():
    with pytest.raises(ValidationError):
        SearchRequest()


def test_expensive_request_valid_data():
    request = ExpensiveRequest(query="Test operation")

    assert request.query == "Test operation"


def test_expensive_request_missing_query():
    with pytest.raises(ValidationError):
        ExpensiveRequest()
