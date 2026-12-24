"""B1 - Reliable document retrieval."""


class IncompleteRetrieval(Exception):
    """Raised when we cannot prove that we received every document."""


def fetch_all_documents(client, applicant_id, page_size=50, max_pages=100):
    """Return every document for the applicant as a list of dicts.

    The document store silently returns fewer items per page than requested and reports
    {"items": [...], "total": N}. Page with `offset` until you have collected `total` items, and
    raise IncompleteRetrieval if the count can never be reached, the total changes between pages,
    or duplicate ids appear.
    """
    # TODO B1: page with limit/offset, validate counts against total, raise IncompleteRetrieval
    raise NotImplementedError
