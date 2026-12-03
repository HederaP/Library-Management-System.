import pytest

from pydantic import ValidationError
from AI_query_agent import LibraryQuery


# Test a valid AI query.
def test_valid_query():

    query = LibraryQuery(
        operation="list_books",
        sort_by="Price",
        direction="desc",
        limit=5
    )

    assert query.operation == "list_books"
    assert query.sort_by == "Price"
    assert query.limit == 5


# Test an invalid operation.
def test_invalid_operation():

    with pytest.raises(ValidationError):

        LibraryQuery(
            operation="delete_database"
        )


# Test an invalid database column.
def test_invalid_column():

    with pytest.raises(ValidationError):

        LibraryQuery(
            operation="list_books",
            sort_by="Password"
        )


# Test an invalid result limit.
def test_invalid_limit():

    with pytest.raises(ValidationError):

        LibraryQuery(
            operation="list_books",
            limit=101
        )


# Test the recommendation operation.
def test_recommendation_query():

    query = LibraryQuery(
        operation="recommend_books",
        limit=5
    )

    assert query.operation == "recommend_books"
    assert query.limit == 5


# Test the library insights operation.
def test_library_insights():

    query = LibraryQuery(
        operation="library_insights"
    )

    assert query.operation == "library_insights"