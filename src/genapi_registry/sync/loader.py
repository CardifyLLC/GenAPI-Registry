"""Load and parse YAML provider files from disk."""

import hashlib
import logging
from pathlib import Path

import yaml

logger = logging.getLogger(__name__)


def compute_yaml_hash(content: str) -> str:
    """Compute SHA256 hash of YAML file content for change detection."""
    return hashlib.sha256(content.encode("utf-8")).hexdigest()


def load_yaml_file(path: Path) -> tuple[dict, str]:
    """Load a single YAML file and return (parsed_data, content_hash).

    Args:
        path: Path to the YAML file.

    Returns:
        Tuple of (parsed YAML dict, SHA256 hash of raw content).

    Raises:
        yaml.YAMLError: If the file contains invalid YAML.
        FileNotFoundError: If the file does not exist.
    """
    raw_content = path.read_text(encoding="utf-8")
    content_hash = compute_yaml_hash(raw_content)
    data = yaml.safe_load(raw_content)
    return data, content_hash


def load_all_providers(data_dir: Path) -> list[tuple[dict, str, Path]]:
    """Load all YAML provider files from a directory.

    Args:
        data_dir: Directory containing provider YAML files.

    Returns:
        List of (parsed_data, content_hash, file_path) tuples.
    """
    providers = []
    yaml_files = sorted(data_dir.glob("*.yaml")) + sorted(data_dir.glob("*.yml"))

    if not yaml_files:
        logger.warning(f"No YAML files found in {data_dir}")
        return providers

    for path in yaml_files:
        try:
            data, content_hash = load_yaml_file(path)
            providers.append((data, content_hash, path))
            logger.info(f"Loaded {path.name} (slug: {data.get('slug', 'unknown')})")
        except yaml.YAMLError as e:
            logger.error(f"Invalid YAML in {path.name}: {e}")
        except Exception as e:
            logger.error(f"Error loading {path.name}: {e}")

    logger.info(f"Loaded {len(providers)} provider files from {data_dir}")
    return providers
