import pytest
from apps.farms.models import Farm


@pytest.mark.unit
def test_soft_delete_and_restore_farm(create_user_with_role):
    farmer = create_user_with_role("sd@test.local", "farmer")
    farm = Farm.objects.create(
        owner=farmer, name="Soft Farm", location_name="Pune", region="MH", total_area=5.0
    )
    farm.soft_delete()
    assert Farm.objects.filter(id=farm.id).count() == 0
    assert Farm.all_objects.filter(id=farm.id).count() == 1
    farm.restore()
    assert Farm.objects.filter(id=farm.id).count() == 1
