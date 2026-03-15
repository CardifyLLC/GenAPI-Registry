"""Tests for YAML loader."""

from pathlib import Path

import yaml

from genapi_registry.sync.loader import compute_yaml_hash, load_all_providers, load_yaml_file


def test_compute_yaml_hash():
    """Hash should be deterministic."""
    content = "slug: test\nname: Test"
    h1 = compute_yaml_hash(content)
    h2 = compute_yaml_hash(content)
    assert h1 == h2
    assert len(h1) == 64  # SHA256 hex length


def test_different_content_different_hash():
    """Different content should produce different hashes."""
    h1 = compute_yaml_hash("content A")
    h2 = compute_yaml_hash("content B")
    assert h1 != h2


def test_load_yaml_file(data_dir: Path, sample_provider_data: dict):
    """Should load and parse a YAML file."""
    file_path = data_dir / "test-provider.yaml"
    file_path.write_text(yaml.dump(sample_provider_data))

    data, content_hash = load_yaml_file(file_path)
    assert data["slug"] == "test-provider"
    assert data["name"] == "Test Provider"
    assert len(content_hash) == 64


def test_load_all_providers(data_dir: Path, sample_provider_data: dict):
    """Should load all YAML files from directory."""
    # Create two provider files
    for slug in ["provider-a", "provider-b"]:
        provider = {**sample_provider_data, "slug": slug, "name": f"Provider {slug}"}
        (data_dir / f"{slug}.yaml").write_text(yaml.dump(provider))

    providers = load_all_providers(data_dir)
    assert len(providers) == 2


def test_load_empty_directory(data_dir: Path):
    """Should return empty list for empty directory."""
    providers = load_all_providers(data_dir)
    assert providers == []
