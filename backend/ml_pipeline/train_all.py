"""CLI entrypoint to train all CropGuard ML models and save artifacts."""

from ml_pipeline.disease_model.trainer import train_disease_model
from ml_pipeline.yield_model.trainer import train_yield_model


def main():
    print("Training CropGuard Disease Detection model...")
    d_meta = train_disease_model()
    print(f"Disease model trained: {d_meta['model_name']} | Metrics: {d_meta['metrics']}")

    print("Training CropGuard Yield Prediction model...")
    y_meta = train_yield_model()
    print(f"Yield model trained: {y_meta['model_name']} | Metrics: {y_meta['metrics']}")


if __name__ == "__main__":
    main()
