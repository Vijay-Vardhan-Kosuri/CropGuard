"""Reproducible synthetic dataset generators for disease and yield ML pipelines."""

import numpy as np
import pandas as pd

from ml_pipeline.datasets.disease_taxonomy import DISEASE_CLASSES, SUPPORTED_CROPS


def generate_disease_feature_dataset(samples_per_class: int = 80, seed: int = 42):
    """
    Generate realistic 24-D image feature vectors + crop index for each disease class
    matching PlantVillage color/lesion/texture distributions.
    """
    rng = np.random.default_rng(seed)
    X_rows = []
    y_rows = []

    for cls_info in DISEASE_CLASSES:
        crop = cls_info["crop"]
        crop_idx = SUPPORTED_CROPS.index(crop)
        is_healthy = cls_info["is_healthy"]
        label = cls_info["label"]

        for _ in range(samples_per_class):
            if is_healthy:
                r_m = rng.normal(0.24, 0.04)
                g_m = rng.normal(0.56, 0.05)
                b_m = rng.normal(0.20, 0.04)
                green_r = rng.normal(0.76, 0.08)
                chlor = rng.normal(0.04, 0.02)
                necro = rng.normal(0.02, 0.015)
                mildew = rng.normal(0.01, 0.01)
                rust = rng.normal(0.01, 0.01)
                tex = rng.normal(0.08, 0.02)
            elif "Rust" in label or "Red_Rot" in label:
                r_m = rng.normal(0.46, 0.06)
                g_m = rng.normal(0.38, 0.05)
                b_m = rng.normal(0.18, 0.04)
                green_r = rng.normal(0.36, 0.08)
                chlor = rng.normal(0.16, 0.05)
                necro = rng.normal(0.14, 0.04)
                mildew = rng.normal(0.02, 0.01)
                rust = rng.normal(0.24, 0.06)
                tex = rng.normal(0.18, 0.03)
            elif "Mildew" in label or "Mold" in label:
                r_m = rng.normal(0.48, 0.06)
                g_m = rng.normal(0.55, 0.05)
                b_m = rng.normal(0.46, 0.06)
                green_r = rng.normal(0.42, 0.08)
                chlor = rng.normal(0.12, 0.04)
                necro = rng.normal(0.06, 0.03)
                mildew = rng.normal(0.26, 0.06)
                rust = rng.normal(0.02, 0.01)
                tex = rng.normal(0.15, 0.03)
            else:
                # Blights, spots, leaf curl
                r_m = rng.normal(0.39, 0.06)
                g_m = rng.normal(0.41, 0.05)
                b_m = rng.normal(0.20, 0.04)
                green_r = rng.normal(0.38, 0.09)
                chlor = rng.normal(0.20, 0.05)
                necro = rng.normal(0.22, 0.06)
                mildew = rng.normal(0.02, 0.01)
                rust = rng.normal(0.05, 0.03)
                tex = rng.normal(0.20, 0.04)

            exg_m = 2 * g_m - r_m - b_m
            ndgr_m = (g_m - r_m) / (g_m + r_m + 1e-5)
            vec = [
                np.clip(r_m, 0.05, 0.95),
                np.clip(g_m, 0.05, 0.95),
                np.clip(b_m, 0.05, 0.95),
                rng.uniform(0.05, 0.22),
                rng.uniform(0.05, 0.22),
                rng.uniform(0.05, 0.20),
                exg_m,
                rng.uniform(0.05, 0.25),
                ndgr_m,
                rng.uniform(0.05, 0.25),
                np.clip(green_r, 0.0, 1.0),
                np.clip(chlor, 0.0, 1.0),
                np.clip(necro, 0.0, 1.0),
                np.clip(mildew, 0.0, 1.0),
                np.clip(rust, 0.0, 1.0),
                np.clip(tex, 0.01, 0.5),
                rng.uniform(0.25, 0.80),
                rng.uniform(0.05, 0.25),
                rng.uniform(0.30, 0.85),
                rng.uniform(0.05, 0.25),
                exg_m + rng.normal(0, 0.04),
                exg_m + rng.normal(0, 0.04),
                exg_m + rng.normal(0, 0.04),
                rng.uniform(0.01, 0.15) if is_healthy else rng.uniform(0.08, 0.30),
                float(crop_idx),
            ]
            X_rows.append(vec)
            y_rows.append(label)

    return np.array(X_rows, dtype=np.float32), np.array(y_rows)


def generate_yield_dataset(n_samples: int = 2400, seed: int = 42) -> pd.DataFrame:
    """Generate realistic agronomic yield prediction dataset across 10 crops."""
    rng = np.random.default_rng(seed)

    crop_base_yield_kg_ha = {
        "Rice": 4200.0,
        "Wheat": 3600.0,
        "Maize": 5200.0,
        "Cotton": 2100.0,
        "Tomato": 28000.0,
        "Potato": 24000.0,
        "Chilli": 9500.0,
        "Groundnut": 2200.0,
        "Soybean": 2400.0,
        "Sugarcane": 72000.0,
    }
    soil_factor_map = {
        "loam": 1.08,
        "alluvial": 1.12,
        "black_cotton": 1.04,
        "clay": 0.96,
        "silt": 1.02,
        "red": 0.94,
        "sandy": 0.86,
        "laterite": 0.88,
    }
    irrigation_factor_map = {
        "drip": 1.14,
        "sprinkler": 1.08,
        "furrow": 1.00,
        "flood": 0.96,
        "rainfed": 0.84,
    }

    rows = []
    soils = list(soil_factor_map.keys())
    irrigations = list(irrigation_factor_map.keys())

    for _ in range(n_samples):
        crop = rng.choice(SUPPORTED_CROPS)
        soil = rng.choice(soils)
        irrig = rng.choice(irrigations)
        area_ha = float(np.round(rng.uniform(0.5, 25.0), 2))
        rainfall = float(np.round(rng.uniform(250.0, 1600.0), 1))
        temp = float(np.round(rng.uniform(16.0, 36.0), 1))
        humidity = float(np.round(rng.uniform(35.0, 90.0), 1))
        nitrogen = float(np.round(rng.uniform(20.0, 180.0), 1))
        phosphorus = float(np.round(rng.uniform(10.0, 90.0), 1))
        potassium = float(np.round(rng.uniform(15.0, 150.0), 1))
        fertilizer = float(np.round(rng.uniform(40.0, 260.0), 1))
        ph = float(np.round(rng.uniform(5.2, 8.2), 2))

        base = crop_base_yield_kg_ha[crop]
        hist_yield = base * rng.uniform(0.82, 1.18)

        # Agronomic response curves
        rain_opt = 900.0 if crop in ("Rice", "Sugarcane") else 650.0
        rain_eff = np.exp(-((rainfall - rain_opt) ** 2) / (2 * 520.0**2))
        temp_eff = np.exp(-((temp - 26.0) ** 2) / (2 * 8.5**2))
        ph_eff = np.exp(-((ph - 6.6) ** 2) / (2 * 1.4**2))
        nutrient_eff = 0.78 + 0.25 * min(
            1.2, (nitrogen / 120.0 + phosphorus / 60.0 + potassium / 100.0) / 3.0
        )
        fert_eff = 0.85 + 0.20 * min(1.2, fertilizer / 160.0)

        yield_kg_ha = (
            base
            * soil_factor_map[soil]
            * irrigation_factor_map[irrig]
            * (0.65 + 0.35 * rain_eff)
            * (0.70 + 0.30 * temp_eff)
            * (0.85 + 0.15 * ph_eff)
            * nutrient_eff
            * fert_eff
            * (0.88 + 0.12 * (hist_yield / base))
            * rng.normal(1.0, 0.04)
        )

        rows.append(
            {
                "crop": crop,
                "area_hectares": area_ha,
                "soil_type": soil,
                "irrigation_method": irrig,
                "rainfall_mm": rainfall,
                "temperature_c": temp,
                "humidity_pct": humidity,
                "nitrogen_ppm": nitrogen,
                "phosphorus_ppm": phosphorus,
                "potassium_ppm": potassium,
                "fertilizer_kg_ha": fertilizer,
                "soil_ph": ph,
                "historical_yield_kg_ha": float(np.round(hist_yield, 1)),
                "yield_kg_ha": float(np.round(max(200.0, yield_kg_ha), 2)),
            }
        )

    return pd.DataFrame(rows)
