import pytest
from apps.audit.models import SystemSetting


@pytest.mark.unit
def test_system_setting_str_and_value(db):
    s = SystemSetting.objects.create(key="weather_ttl", value={"seconds": 1800})
    assert str(s) == "weather_ttl"
    assert s.value["seconds"] == 1800
