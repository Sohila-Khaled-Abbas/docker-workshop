#!/usr/bin/env python3
"""Download a monthly NYC TLC Yellow Taxi CSV and append it to PostgreSQL."""

from __future__ import annotations

import re
from collections.abc import Iterator

import click
import pandas as pd
from sqlalchemy import URL, create_engine
from sqlalchemy.engine import Engine
from tqdm.auto import tqdm


COLUMN_TYPES = {
    "VendorID": "Int64",
    "passenger_count": "Int64",
    "trip_distance": "float64",
    "RatecodeID": "Int64",
    "store_and_fwd_flag": "string",
    "PULocationID": "Int64",
    "DOLocationID": "Int64",
    "payment_type": "Int64",
    "fare_amount": "float64",
    "extra": "float64",
    "mta_tax": "float64",
    "tip_amount": "float64",
    "tolls_amount": "float64",
    "improvement_surcharge": "float64",
    "total_amount": "float64",
    "congestion_surcharge": "float64",
}

PARSE_DATES = ["tpep_pickup_datetime", "tpep_dropoff_datetime"]
DATA_URL = (
    "https://github.com/DataTalksClub/nyc-tlc-data/releases/download/yellow/"
    "yellow_tripdata_{year:04d}-{month:02d}.csv.gz"
)


def iter_chunks(url: str, chunksize: int) -> Iterator[pd.DataFrame]:
    """Yield CSV chunks from the remote monthly release."""
    reader = pd.read_csv(
        url,
        dtype=COLUMN_TYPES,
        parse_dates=PARSE_DATES,
        chunksize=chunksize,
    )
    yield from reader


def ingest_data(
    url: str,
    engine: Engine,
    target_table: str,
    chunksize: int = 100_000,
) -> int:
    """Append the source file in chunks and return the number of inserted rows."""
    if chunksize <= 0:
        raise ValueError("chunksize must be a positive integer.")
    if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", target_table):
        raise ValueError("target_table must be a simple SQL identifier.")

    total_rows = 0
    for chunk in tqdm(iter_chunks(url, chunksize), desc="Ingesting CSV chunks"):
        if chunk.empty:
            continue
        chunk.to_sql(
            name=target_table,
            con=engine,
            if_exists="append",
            index=False,
            method="multi",
            chunksize=min(chunksize, 10_000),
        )
        total_rows += len(chunk)

    if total_rows == 0:
        raise ValueError(
            "The source file contained no rows. No data was inserted."
        )

    return total_rows


@click.command()
@click.option("--pg-user", envvar="POSTGRES_USER", required=True, help="PostgreSQL username.")
@click.option(
    "--pg-pass",
    envvar="POSTGRES_PASSWORD",
    prompt=True,
    hide_input=True,
    help="PostgreSQL password. Use POSTGRES_PASSWORD to avoid an interactive prompt.",
)
@click.option("--pg-host", envvar="POSTGRES_HOST", default="localhost", show_default=True)
@click.option("--pg-port", envvar="POSTGRES_PORT", default=5432, type=int, show_default=True)
@click.option("--pg-db", envvar="POSTGRES_DB", required=True, help="PostgreSQL database.")
@click.option("--year", default=2021, type=click.IntRange(min=2000, max=2100), show_default=True)
@click.option("--month", default=1, type=click.IntRange(min=1, max=12), show_default=True)
@click.option("--chunksize", default=100_000, type=click.IntRange(min=1), show_default=True)
@click.option("--target-table", default="yellow_taxi_data", show_default=True)
def main(
    pg_user: str,
    pg_pass: str,
    pg_host: str,
    pg_port: int,
    pg_db: str,
    year: int,
    month: int,
    chunksize: int,
    target_table: str,
) -> None:
    """Ingest one month of NYC TLC Yellow Taxi data."""
    database_url = URL.create(
        "postgresql+psycopg2",
        username=pg_user,
        password=pg_pass,
        host=pg_host,
        port=pg_port,
        database=pg_db,
    )

    engine = create_engine(database_url, pool_pre_ping=True)
    source_url = DATA_URL.format(year=year, month=month)

    try:
        inserted = ingest_data(
            url=source_url,
            engine=engine,
            target_table=target_table,
            chunksize=chunksize,
        )
        click.echo(
            f"Inserted {inserted:,} rows from {year:04d}-{month:02d} "
            f"into {pg_db}.{target_table}."
        )
    except Exception as exc:
        raise click.ClickException(str(exc)) from exc
    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
