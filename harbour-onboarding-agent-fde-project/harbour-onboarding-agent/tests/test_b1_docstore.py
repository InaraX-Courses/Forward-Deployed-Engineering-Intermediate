"""B1 - document retrieval"""
import pytest

from app.docstore import IncompleteRetrieval, fetch_all_documents
from tests.conftest import make_pages_client


def test_fetches_every_document_across_pages(services):
    docs = fetch_all_documents(services, "A-001")
    assert len(docs) == 4
    assert len({d["id"] for d in docs}) == 4


def test_big_applicant_is_fully_retrieved_even_when_server_caps_pages(services):
    docs = fetch_all_documents(services, "A-BIG", page_size=500)
    assert len(docs) == 230


def test_detects_documents_that_never_arrive(services):
    services.post("/_admin/faults", json={"docstore_hide_last": 1})
    with pytest.raises(IncompleteRetrieval):
        fetch_all_documents(services, "A-001")


def test_gives_up_instead_of_looping_forever(services):
    with pytest.raises(IncompleteRetrieval):
        fetch_all_documents(services, "A-BIG", max_pages=3)


def test_unknown_applicant_is_an_http_error(services):
    with pytest.raises(Exception) as e:   # an HTTP status error (404) must surface, not be swallowed
        fetch_all_documents(services, "NOPE")
    assert "404" in str(e.value)


def test_total_changing_between_pages_is_detected():
    c = make_pages_client([{"items": [{"id": "1"}], "total": 3}, {"items": [{"id": "2"}], "total": 4}])
    with pytest.raises(IncompleteRetrieval):
        fetch_all_documents(c, "X")


def test_duplicate_ids_are_detected():
    c = make_pages_client([{"items": [{"id": "1"}, {"id": "1"}], "total": 2}])
    with pytest.raises(IncompleteRetrieval):
        fetch_all_documents(c, "X")


def test_empty_applicant_returns_empty_list():
    c = make_pages_client([{"items": [], "total": 0}])
    assert fetch_all_documents(c, "X") == []
