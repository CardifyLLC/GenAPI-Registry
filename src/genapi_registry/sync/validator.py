"""Validate provider YAML data against JSON Schema."""

import json
import logging
from pathlib import Path

import jsonschema

logger = logging.getLogger(__name__)

# Default schema path (relative to project root)
DEFAULT_SCHEMA_PATH = Path(__file__).parent.parent.parent.parent / "schemas" / "provider.schema.json"


def load_schema(schema_path: Path | None = None) -> dict:
    """Load the JSON Schema for provider validation.

    Args:
        schema_path: Path to the JSON Schema file. Defaults to schemas/provider.schema.json.

    Returns:
        Parsed JSON Schema dict.
    """
    path = schema_path or DEFAULT_SCHEMA_PATH
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def validate_provider(data: dict, schema: dict | None = None) -> list[str]:
    """Validate a provider data dict against the JSON Schema.

    Args:
        data: Parsed YAML provider data.
        schema: JSON Schema dict. Loaded from default path if not provided.

    Returns:
        List of validation error messages (empty if valid).
    """
    if schema is None:
        schema = load_schema()

    validator = jsonschema.Draft202012Validator(schema)
    errors = []

    for error in sorted(validator.iter_errors(data), key=lambda e: list(e.path)):
        path = ".".join(str(p) for p in error.absolute_path) or "(root)"
        errors.append(f"{path}: {error.message}")

    return errors


def validate_all_providers(providers: list[tuple[dict, str, Path]], schema: dict | None = None) -> dict[str, list[str]]:
    """Validate all provider data dicts.

    Args:
        providers: List of (data, hash, path) tuples from loader.
        schema: JSON Schema dict.

    Returns:
        Dict mapping file names to their validation errors (only files with errors included).
    """
    if schema is None:
        schema = load_schema()

    all_errors: dict[str, list[str]] = {}
    slugs_seen: set[str] = set()

    for data, _, path in providers:
        file_errors = validate_provider(data, schema)

        # Check for duplicate slugs
        slug = data.get("slug", "")
        if slug in slugs_seen:
            file_errors.append(f"Duplicate provider slug: '{slug}'")
        slugs_seen.add(slug)

        # Check slug matches filename
        expected_filename = f"{slug}.yaml"
        if path.name != expected_filename and path.name != f"{slug}.yml":
            file_errors.append(f"Filename '{path.name}' does not match slug '{slug}' (expected '{expected_filename}')")

        if file_errors:
            all_errors[path.name] = file_errors
            logger.error(f"Validation errors in {path.name}: {len(file_errors)} error(s)")
        else:
            logger.info(f"Validated {path.name}: OK")

    return all_errors
