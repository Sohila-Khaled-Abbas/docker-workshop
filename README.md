<div align="center">

# Docker & Data Engineering Workshop

**Hands-on containerized data tooling, with a PostgreSQL and pgAdmin environment for a chunked NYC Yellow Taxi ingestion pipeline.**

![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?style=for-the-badge&logo=docker&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-18-4169E1?style=for-the-badge&logo=postgresql&logoColor=white)
![Python](https://img.shields.io/badge/Python-Data%20Pipeline-3776AB?style=for-the-badge&logo=python&logoColor=white)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-Database%20Access-D71F00?style=for-the-badge)

</div>

---

## Project overview

This repository contains a small Docker Compose environment and a Python data-ingestion exercise. The main workflow downloads a monthly NYC TLC Yellow Taxi CSV release, reads it in Pandas chunks, and appends the records to PostgreSQL using SQLAlchemy.

It is a learning project rather than a complete production data platform. The repository also includes a minimal DataFrame-to-Parquet example.

## Repository structure

| Path | Purpose |
| --- | --- |
| pipeline/docker-compose.yaml | PostgreSQL and pgAdmin local services |
| pipeline/ingest_data.py | Monthly CSV chunk-ingestion CLI |
| pipeline/pyproject.toml | Python project metadata and dependencies |
| pipeline/uv.lock | Locked Python dependency resolution |
| pipeline/pipeline.py | Small DataFrame-to-Parquet demonstration |
| pipeline/main.py | Minimal Python entry-point placeholder |
| pipeline/README.md | Pipeline-specific setup and command reference |

## Architecture

    NYC TLC monthly CSV release
              ↓
       Pandas chunk reader
              ↓
       SQLAlchemy + psycopg2
              ↓
          PostgreSQL
              ↕
            pgAdmin

## Quick start

### 1. Configure local credentials

Copy .env.example to .env in the repository root. Replace all placeholder values with local development credentials. The real .env file is ignored by Git.

### 2. Start PostgreSQL and pgAdmin

From the repository root:

    docker compose --env-file .env -f pipeline/docker-compose.yaml up -d

PostgreSQL is exposed on localhost:5432 and pgAdmin on http://localhost:8085.

### 3. Install the Python dependencies

    cd pipeline
    uv sync

Alternatively:

    python -m pip install -e .

### 4. Ingest a month of Yellow Taxi data

Set the PostgreSQL variables in your shell or use the CLI options:

    python ingest_data.py --year 2021 --month 1

The ingestion script reads the selected monthly CSV in chunks and appends it to the yellow_taxi_data table by default.

## Useful commands

| Command | Purpose |
| --- | --- |
| docker compose --env-file .env -f pipeline/docker-compose.yaml up -d | Start local services |
| docker compose --env-file .env -f pipeline/docker-compose.yaml ps | Inspect service status |
| docker compose --env-file .env -f pipeline/docker-compose.yaml down | Stop services |
| python ingest_data.py --year 2021 --month 1 --chunksize 50000 | Ingest with a smaller chunk size |

## Important data-loading behavior

The ingestion script uses append mode. It does not currently detect trips that were loaded previously, so running the same month more than once can create duplicate records. Use a development database and plan your reload strategy before processing a month again.

The code uses a typed schema for known TLC columns. If the source CSV changes, review the column names and data types before running a new ingestion.

## Credentials and data safety

- Keep database and pgAdmin passwords in your local ignored .env file.
- Use non-production credentials and a dedicated workshop database.
- Do not commit secrets, database exports, or private operational data.

## Further reading

See [pipeline/README.md](pipeline/README.md) for the full ingestion reference and [Docker documentation](https://docs.docker.com/) for container and Compose fundamentals.
