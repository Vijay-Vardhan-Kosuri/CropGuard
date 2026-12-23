import pytest


@pytest.mark.integration
def test_yield_prediction_to_report_export_workflow(auth_client_for):
    client, _ = auth_client_for("farmer", "y_int@test.local")
    pred = client.post(
        "/api/v1/yield-prediction/predict/",
        {
            "crop_name": "Maize",
            "area_hectares": 6.0,
            "soil_type": "loam",
            "irrigation_method": "sprinkler",
            "rainfall_mm": 700,
            "temperature_c": 25.0,
            "humidity_pct": 65.0,
        },
        format="json",
    )
    assert pred.status_code == 201

    report = client.get("/api/v1/reports/yield/?crop=Maize")
    assert report.status_code == 200
    assert report.data["total_records"] == 1

    export = client.get("/api/v1/reports/export/?type=yield&export_format=csv&crop=Maize")
    assert export.status_code == 200
    assert b"Maize" in export.content
