"""Tests for YAML schema validation."""

import pytest

from genapi_registry.sync.validator import load_schema, validate_provider


@pytest.fixture
def schema():
    return load_schema()


def test_valid_provider_passes(schema, sample_provider_data):
    """A fully valid provider should have no errors."""
    errors = validate_provider(sample_provider_data, schema)
    assert errors == [], f"Unexpected errors: {errors}"


def test_missing_required_field(schema, sample_provider_data):
    """Missing required fields should produce errors."""
    del sample_provider_data["name"]
    errors = validate_provider(sample_provider_data, schema)
    assert len(errors) > 0
    assert any("name" in e for e in errors)


def test_invalid_slug_pattern(schema, sample_provider_data):
    """Slugs with invalid characters should fail."""
    sample_provider_data["slug"] = "Invalid Slug!"
    errors = validate_provider(sample_provider_data, schema)
    assert len(errors) > 0


def test_invalid_status(schema, sample_provider_data):
    """Invalid status values should fail."""
    sample_provider_data["status"] = "invalid_status"
    errors = validate_provider(sample_provider_data, schema)
    assert len(errors) > 0


def test_invalid_category(schema, sample_provider_data):
    """Invalid category values should fail."""
    sample_provider_data["category"] = "not_a_category"
    errors = validate_provider(sample_provider_data, schema)
    assert len(errors) > 0


def test_empty_models_array(schema, sample_provider_data):
    """Empty models array should fail (minItems: 1)."""
    sample_provider_data["models"] = []
    errors = validate_provider(sample_provider_data, schema)
    assert len(errors) > 0


def test_invalid_model_type(schema, sample_provider_data):
    """Invalid model type should fail."""
    sample_provider_data["models"][0]["type"] = "not_a_type"
    errors = validate_provider(sample_provider_data, schema)
    assert len(errors) > 0


def test_invalid_output_format(schema, sample_provider_data):
    """Invalid output format should fail."""
    sample_provider_data["models"][0]["output"]["formats"] = ["invalid_format"]
    errors = validate_provider(sample_provider_data, schema)
    assert len(errors) > 0
