# GenAPI Registry

Open-source registry of AI image & video generation APIs. A comprehensive, queryable database of every provider's capabilities, pricing, models, and endpoints.

## Quick Start

```bash
# Start PostgreSQL
docker-compose up -d db

# Install dependencies
pip install -e ".[dev]"

# Validate YAML data
python -m genapi_registry.sync.cli --validate-only

# Run database migration and import
alembic upgrade head
python -m genapi_registry.sync.cli

# Start the API server
uvicorn genapi_registry.main:app --reload
```

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/v1/providers` | List all providers (filterable) |
| GET | `/api/v1/providers/{slug}` | Provider detail with models |
| GET | `/api/v1/models` | List/filter models across providers |
| GET | `/api/v1/models/{provider}/{model}` | Single model detail |
| GET | `/api/v1/search?q=...` | Full-text search |
| GET | `/api/v1/stats` | Aggregate statistics |
| GET | `/api/v1/enums` | Valid enum values |
| GET | `/health` | Health check |

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for how to add or update provider data.

## License

MIT
