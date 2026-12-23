from datetime import date, timedelta
from django.core.files.uploadedfile import SimpleUploadedFile

from apps.farms.models import Crop, CropCycle, Farm, Field


def create_sample_farm_bundle(owner, name="Test Farm"):
    farm = Farm.objects.create(
        owner=owner,
        name=name,
        location_name="Baramati, Pune",
        region="Western Maharashtra",
        total_area=10.0,
        area_unit="hectares",
        water_availability="moderate",
    )
    field = Field.objects.create(
        farm=farm,
        name="Plot 1",
        area=4.0,
        area_unit="hectares",
        soil_type="loam",
        irrigation_method="drip",
        ph_level=6.6,
    )
    crop, _ = Crop.objects.get_or_create(
        name="Tomato",
        defaults={"scientific_name": "Solanum lycopersicum", "category": "Vegetable"},
    )
    cycle = CropCycle.objects.create(
        field=field,
        crop=crop,
        sowing_date=date.today() - timedelta(days=20),
        expected_harvest_date=date.today() + timedelta(days=70),
        growth_stage="vegetative",
        status="active",
    )
    return farm, field, crop, cycle


def uploaded_image_from_bytes(raw: bytes, filename: str = "leaf.png", content_type: str = "image/png"):
    return SimpleUploadedFile(filename, raw, content_type=content_type)
