# NYC Yellow Taxi — PostgreSQL Ingestion

A small Python CLI that downloads a monthly NYC TLC Yellow Taxi CSV release and inserts its records into PostgreSQL in configurable chunks.

## Components

- ingest_data.py — Click CLI, typed CSV chunk reader, and SQLAlchemy PostgreSQL loader.
- docker-compose.yaml — local PostgreSQL 18 and pgAdmin services.
- pipeline.py — small DataFrame-to-Parquet example.
- main.py — minimal project entry-point placeholder.

## Requirements

- Docker Engine or Docker Desktop with Compose.
- Python 3.13 or later, as declared in pyproject.toml.
- The monthly Yellow Taxi CSV release URL must be reachable.

## Configure the database

Copy the repository's root .env.example to .env and provide local development credentials. Compose reads these variables when the services start. Never commit the real .env file.

Start the services from the repository root:

    docker compose --env-file .env -f pipeline/docker-compose.yaml up -d

PostgreSQL is available to host processes at localhost:5432. pgAdmin is available at http://localhost:8085. Inside the Compose network, use pgdatabase as the PostgreSQL hostname.

## Install the Python project

From the pipeline directory:

    uv sync

Or install the project dependencies with pip:

    python -m pip install -e .

## Ingest one month

Set POSTGRES_USER, POSTGRES_PASSWORD, POSTGRES_DB, POSTGRES_HOST, and POSTGRES_PORT in your shell, or pass the connection values as CLI options.

Example using environment variables:

    python ingest_data.py --year 2021 --month 1

Example with explicit options:

    python ingest_data.py --pg-user root --pg-host localhost --pg-port 5432 --pg-db ny_taxi --year 2021 --month 1

The CLI appends chunks to the selected target table (default: yellow_taxi_data). It does not deduplicate previously loaded months. Avoid running the same month twice unless you intentionally clear or replace that month's records first.

## Chunk size

The default is 100,000 rows per chunk. Use --chunksize to tune memory use:

    python ingest_data.py --year 2021 --month 1 --chunksize 50000

## Data source

The script uses the DataTalksClub NYC TLC data release location for Yellow Taxi monthly CSV files. Data source availability and field schemas can change. Check the source before loading a month, and review the source provider's use terms.

## Safety notes

- Database and pgAdmin credentials are supplied through environment variables; do not commit real passwords.
- The loader uses SQLAlchemy's URL builder so passwords containing special characters are encoded correctly.
- Ingestion is append-only and not idempotent. A repeat run can insert duplicate trips.
- Use a dedicated development database rather than a production warehouse for this workshop.
