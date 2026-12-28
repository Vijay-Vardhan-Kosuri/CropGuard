"""Unit tests for CropGuard common pagination."""
from apps.common.pagination import StandardResultsSetPagination


def test_standard_pagination_defaults():
    p = StandardResultsSetPagination()
    assert p.page_size_query_param == "page_size"
    assert p.max_page_size >= p.page_size
