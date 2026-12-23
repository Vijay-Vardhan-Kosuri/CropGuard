import pytest
from apps.common.pagination import StandardResultsSetPagination


@pytest.mark.unit
def test_pagination_defaults():
    p = StandardResultsSetPagination()
    assert p.page_size == 20
    assert p.max_page_size == 100
