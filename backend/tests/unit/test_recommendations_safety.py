import pytest
from apps.recommendations.services import DEFAULT_SAFETY_NOTE


@pytest.mark.unit
def test_default_safety_note_prohibits_unverified_dosages():
    assert "never prescribes unverified chemical dosages" in DEFAULT_SAFETY_NOTE.lower()
