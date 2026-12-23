"""Supported crops and PlantVillage-aligned disease taxonomy."""

SUPPORTED_CROPS = [
    "Rice",
    "Wheat",
    "Maize",
    "Cotton",
    "Tomato",
    "Potato",
    "Chilli",
    "Groundnut",
    "Soybean",
    "Sugarcane",
]

# Each class maps to (crop, disease_name, is_healthy, typical_severity_base)
DISEASE_CLASSES = [
    {"label": "Rice___Healthy", "crop": "Rice", "disease": "Healthy", "is_healthy": True},
    {"label": "Rice___Blast", "crop": "Rice", "disease": "Rice Blast", "is_healthy": False},
    {"label": "Rice___Brown_Spot", "crop": "Rice", "disease": "Brown Spot", "is_healthy": False},
    {"label": "Wheat___Healthy", "crop": "Wheat", "disease": "Healthy", "is_healthy": True},
    {"label": "Wheat___Leaf_Rust", "crop": "Wheat", "disease": "Leaf Rust", "is_healthy": False},
    {
        "label": "Wheat___Powdery_Mildew",
        "crop": "Wheat",
        "disease": "Powdery Mildew",
        "is_healthy": False,
    },
    {"label": "Maize___Healthy", "crop": "Maize", "disease": "Healthy", "is_healthy": True},
    {
        "label": "Maize___Northern_Leaf_Blight",
        "crop": "Maize",
        "disease": "Northern Leaf Blight",
        "is_healthy": False,
    },
    {
        "label": "Maize___Common_Rust",
        "crop": "Maize",
        "disease": "Common Rust",
        "is_healthy": False,
    },
    {"label": "Cotton___Healthy", "crop": "Cotton", "disease": "Healthy", "is_healthy": True},
    {
        "label": "Cotton___Bacterial_Blight",
        "crop": "Cotton",
        "disease": "Bacterial Blight",
        "is_healthy": False,
    },
    {"label": "Tomato___Healthy", "crop": "Tomato", "disease": "Healthy", "is_healthy": True},
    {
        "label": "Tomato___Early_Blight",
        "crop": "Tomato",
        "disease": "Early Blight",
        "is_healthy": False,
    },
    {
        "label": "Tomato___Late_Blight",
        "crop": "Tomato",
        "disease": "Late Blight",
        "is_healthy": False,
    },
    {"label": "Tomato___Leaf_Mold", "crop": "Tomato", "disease": "Leaf Mold", "is_healthy": False},
    {"label": "Potato___Healthy", "crop": "Potato", "disease": "Healthy", "is_healthy": True},
    {
        "label": "Potato___Early_Blight",
        "crop": "Potato",
        "disease": "Early Blight",
        "is_healthy": False,
    },
    {
        "label": "Potato___Late_Blight",
        "crop": "Potato",
        "disease": "Late Blight",
        "is_healthy": False,
    },
    {"label": "Chilli___Healthy", "crop": "Chilli", "disease": "Healthy", "is_healthy": True},
    {
        "label": "Chilli___Leaf_Curl",
        "crop": "Chilli",
        "disease": "Chilli Leaf Curl",
        "is_healthy": False,
    },
    {"label": "Groundnut___Healthy", "crop": "Groundnut", "disease": "Healthy", "is_healthy": True},
    {
        "label": "Groundnut___Tikka_Leaf_Spot",
        "crop": "Groundnut",
        "disease": "Tikka Leaf Spot",
        "is_healthy": False,
    },
    {"label": "Soybean___Healthy", "crop": "Soybean", "disease": "Healthy", "is_healthy": True},
    {
        "label": "Soybean___Frog_Eye_Leaf_Spot",
        "crop": "Soybean",
        "disease": "Frog Eye Leaf Spot",
        "is_healthy": False,
    },
    {"label": "Sugarcane___Healthy", "crop": "Sugarcane", "disease": "Healthy", "is_healthy": True},
    {
        "label": "Sugarcane___Red_Rot",
        "crop": "Sugarcane",
        "disease": "Red Rot",
        "is_healthy": False,
    },
]

DISEASE_CLASS_MAP = {item["label"]: item for item in DISEASE_CLASSES}
