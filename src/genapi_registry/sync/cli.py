"""CLI for YAML-to-database sync operations."""

import asyncio
import logging
import sys
from pathlib import Path

from genapi_registry.config import settings
from genapi_registry.db.engine import engine
from genapi_registry.db.session import async_session_factory
from genapi_registry.sync.importer import import_all_providers
from genapi_registry.sync.loader import load_all_providers
from genapi_registry.sync.validator import load_schema, validate_all_providers

logging.basicConfig(
    level=getattr(logging, settings.log_level.upper()),
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


async def sync(data_dir: Path | None = None, validate_only: bool = False) -> bool:
    """Run the full sync pipeline: load -> validate -> import.

    Args:
        data_dir: Directory containing provider YAML files.
        validate_only: If True, only validate without importing.

    Returns:
        True if successful (no validation errors), False otherwise.
    """
    data_path = data_dir or settings.data_dir

    if not data_path.exists():
        logger.error(f"Data directory does not exist: {data_path}")
        return False

    # Step 1: Load YAML files
    logger.info(f"Loading provider YAML files from {data_path}")
    providers = load_all_providers(data_path)

    if not providers:
        logger.warning("No provider files found")
        return True

    # Step 2: Validate
    logger.info("Validating provider data against schema...")
    schema = load_schema()
    errors = validate_all_providers(providers, schema)

    if errors:
        logger.error(f"Validation failed with errors in {len(errors)} file(s):")
        for filename, file_errors in errors.items():
            logger.error(f"  {filename}:")
            for error in file_errors:
                logger.error(f"    - {error}")
        return False

    logger.info(f"All {len(providers)} provider files passed validation")

    if validate_only:
        return True

    # Step 3: Import to database
    logger.info("Importing providers to database...")
    async with async_session_factory() as session:
        counts = await import_all_providers(session, providers)

    logger.info(f"Sync complete: {counts}")
    return counts["errors"] == 0


async def main() -> None:
    """CLI entry point."""
    import argparse

    parser = argparse.ArgumentParser(description="GenAPI Registry - YAML to DB sync")
    parser.add_argument("--data-dir", type=Path, help="Path to provider YAML directory")
    parser.add_argument("--validate-only", action="store_true", help="Only validate, don't import")
    args = parser.parse_args()

    try:
        success = await sync(data_dir=args.data_dir, validate_only=args.validate_only)
    finally:
        await engine.dispose()

    sys.exit(0 if success else 1)


if __name__ == "__main__":
    asyncio.run(main())
