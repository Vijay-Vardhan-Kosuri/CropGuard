# Machine Learning Models & Evaluation

## 1. Plant Disease Detection (`CropGuard-LeafRF-v1`)
- **Architecture**: `RandomForestClassifier` trained on 24-D RGB/HSV/vegetation-index/lesion/texture features + crop context.
- **Supported Crops (10)**: Rice, Wheat, Maize, Cotton, Tomato, Potato, Chilli, Groundnut, Soybean, Sugarcane (26 classes).
- **Safeguards**:
  - Rejects non-plant/blank/low-variance images (`unsupported_image`).
  - Flags predictions below `ML_CONFIDENCE_THRESHOLD` (0.55) as `Unknown / Uncertain`.
  - Returns explicit `model_unavailable` error if artifacts are missing.
- **Observed Test Metrics**: Accuracy `0.8718`, Macro F1 `0.8700`, Macro Precision `0.8711`, Macro Recall `0.8718`.

## 2. Crop Yield Prediction (`CropGuard-Yield-GradientBoostingRegressor`)
- **Candidates Evaluated**: `LinearRegression`, `RandomForestRegressor`, `GradientBoostingRegressor`.
- **Selected Model**: `GradientBoostingRegressor` (R² `0.9838`, MAE `933.58 kg/ha`, RMSE `2235.69 kg/ha` on 2,400-sample agronomic hold-out split).
- **Outputs**: Predicted yield (kg/ha), total production (kg), uncertainty interval, top influencing features, historical comparison, and explicit limitations disclaimer.
