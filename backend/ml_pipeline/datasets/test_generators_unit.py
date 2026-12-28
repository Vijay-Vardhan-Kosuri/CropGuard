"""Unit tests for CropGuard synthetic dataset generators."""
from ml_pipeline.datasets.generators import (
    generate_disease_feature_dataset,
    generate_yield_dataset,
)


def test_dataset_generators_return_non_empty_rows():
    disease_df = generate_disease_feature_dataset(samples_per_class=2)
    yield_df = generate_yield_dataset(n_samples=10)
    assert len(disease_df) > 0
    assert len(yield_df) == 10
