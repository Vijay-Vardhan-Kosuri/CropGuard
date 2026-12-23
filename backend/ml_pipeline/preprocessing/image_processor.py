"""Image preprocessing and 24-dimensional leaf feature extraction."""

from io import BytesIO

import numpy as np
from PIL import Image

TARGET_SIZE = (224, 224)


def preprocess_image(image_bytes: bytes) -> np.ndarray:
    """Load, resize to 224x224 RGB, and normalize pixel values to [0.0, 1.0]."""
    with Image.open(BytesIO(image_bytes)) as img:
        rgb = img.convert("RGB").resize(TARGET_SIZE, Image.Resampling.BILINEAR)
        arr = np.asarray(rgb, dtype=np.float32) / 255.0
    return arr


def assess_plant_relevance(arr: np.ndarray) -> tuple[bool, str, dict]:
    """
    Heuristic vegetation & texture check to flag obviously irrelevant images
    (e.g., solid blank frames, pure blue/gray UI screenshots, monochrome noise).
    """
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
    std_all = float(np.std(arr))
    if std_all < 0.025:
        return (
            False,
            "Image has insufficient visual variance (blank or solid color).",
            {"std": std_all},
        )

    # Excess Green Index (ExG = 2G - R - B) and earthy/yellow-brown leaf pixels
    exg = 2.0 * g - r - b
    green_ratio = float(np.mean(exg > 0.04))
    organic_yellow_brown = float(np.mean((r > 0.25) & (g > 0.18) & (b < g * 0.95)))
    vegetation_score = green_ratio + 0.5 * organic_yellow_brown

    if vegetation_score < 0.06:
        return (
            False,
            "Uploaded image does not appear to contain plant foliage or crop tissue.",
            {"vegetation_score": round(vegetation_score, 4), "green_ratio": round(green_ratio, 4)},
        )

    return (
        True,
        "Valid plant image",
        {
            "vegetation_score": round(vegetation_score, 4),
            "green_ratio": round(green_ratio, 4),
        },
    )


def extract_image_features(arr: np.ndarray) -> tuple[np.ndarray, dict]:
    """Extract 24 color, vegetation-index, lesion, and texture features from normalized RGB image."""
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]

    # RGB stats
    rgb_means = [float(np.mean(r)), float(np.mean(g)), float(np.mean(b))]
    rgb_stds = [float(np.std(r)), float(np.std(g)), float(np.std(b))]

    # Excess Green, Normalized Difference Green-Red
    exg = 2.0 * g - r - b
    ndgr = (g - r) / (g + r + 1e-5)

    green_ratio = float(np.mean((g > r * 1.05) & (g > b * 1.05)))
    chlorosis_ratio = float(np.mean((r > 0.45) & (g > 0.40) & (b < 0.30)))  # yellowing
    necrosis_ratio = float(
        np.mean((r > 0.25) & (r < 0.60) & (g < 0.35) & (b < 0.25))
    )  # brown/dark spots
    mildew_white_ratio = float(
        np.mean((r > 0.72) & (g > 0.72) & (b > 0.70))
    )  # powdery/white patches
    rust_orange_ratio = float(np.mean((r > 0.55) & (g > 0.22) & (g < 0.48) & (b < 0.22)))

    # Spatial gradient / texture energy
    dx = np.abs(np.diff(arr, axis=1)).mean()
    dy = np.abs(np.diff(arr, axis=0)).mean()
    texture_energy = float(dx + dy)

    # HSV-like hue/saturation proxies
    cmax = np.maximum(np.maximum(r, g), b)
    cmin = np.minimum(np.minimum(r, g), b)
    delta = cmax - cmin
    saturation = np.where(cmax > 1e-5, delta / (cmax + 1e-5), 0.0)
    sat_mean = float(np.mean(saturation))
    sat_std = float(np.std(saturation))
    val_mean = float(np.mean(cmax))
    val_std = float(np.std(cmax))

    # Quadrant greenness variance (detects localized lesions vs uniform leaf)
    h, w = g.shape
    q1 = float(np.mean(exg[: h // 2, : w // 2]))
    q2 = float(np.mean(exg[: h // 2, w // 2 :]))
    q3 = float(np.mean(exg[h // 2 :, : w // 2]))
    q4 = float(np.mean(exg[h // 2 :, w // 2 :]))
    quad_std = float(np.std([q1, q2, q3, q4]))

    features = np.array(
        [
            *rgb_means,
            *rgb_stds,
            float(np.mean(exg)),
            float(np.std(exg)),
            float(np.mean(ndgr)),
            float(np.std(ndgr)),
            green_ratio,
            chlorosis_ratio,
            necrosis_ratio,
            mildew_white_ratio,
            rust_orange_ratio,
            texture_energy,
            sat_mean,
            sat_std,
            val_mean,
            val_std,
            q1,
            q2,
            q3,
            quad_std,
        ],
        dtype=np.float32,
    )

    lesion_ratio = min(
        1.0, chlorosis_ratio + necrosis_ratio + rust_orange_ratio + 0.5 * mildew_white_ratio
    )
    diagnostics = {
        "green_ratio": round(green_ratio, 4),
        "chlorosis_ratio": round(chlorosis_ratio, 4),
        "necrosis_ratio": round(necrosis_ratio, 4),
        "mildew_white_ratio": round(mildew_white_ratio, 4),
        "rust_orange_ratio": round(rust_orange_ratio, 4),
        "lesion_ratio": round(lesion_ratio, 4),
        "texture_energy": round(texture_energy, 4),
    }
    return features, diagnostics
