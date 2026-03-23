# Sparkify Redshift Warehouse

> AWS Redshift ETL project for Sparkify that loads song metadata and user activity logs from Amazon S3 into staging tables, then transforms them into an analytics-ready star schema for song play analysis.

Repository: [gour6380/SparkifyRedshiftWarehouse](https://github.com/gour6380/SparkifyRedshiftWarehouse)

## Overview

Sparkify wants to move its song and event data pipelines to the cloud so analysts can study listening behavior at scale. This project implements that workflow on Amazon Redshift using Python orchestration and SQL transformations.

The pipeline copies raw JSON data from Amazon S3 into Redshift staging tables and then loads a dimensional model optimized for analytical queries. The final warehouse supports queries around song plays, users, artists, songs, and listening time.

## Problem Statement

Sparkify needs a reliable warehouse design for analyzing song-play activity from two S3 sources:

- song metadata in JSON format
- application event logs in JSON format

The challenge is to ingest semi-structured raw data, stage it efficiently in Redshift, and transform it into a query-friendly schema for downstream analytics.

## Objectives

- Load raw song and log data from Amazon S3 into Amazon Redshift
- Stage the raw data before applying transformations
- Build a star schema for song play analysis
- Provide a simple, repeatable ETL workflow with verification output

## Architecture / Pipeline

```text
Amazon S3 (song_data, log_data, log_json_path)
    -> Redshift staging tables (staging_songs, staging_events)
    -> Redshift analytics tables (songplays, users, songs, artists, time)
    -> Verification queries for row counts
```

## Schema Design

### Fact Table

- `songplays`: song play events filtered from log records where `page = 'NextSong'`

### Dimension Tables

- `users`
- `songs`
- `artists`
- `time`

## Key Highlights

- Uses Redshift `COPY` commands to bulk-load S3 data into staging tables
- Implements a star schema tailored for song-play analysis
- Separates raw ingestion from analytics-table transformations
- Uses Redshift-specific physical design choices such as `IDENTITY`, `DISTKEY`, `DISTSTYLE ALL`, and sort keys
- Includes a verification script to inspect row counts after ETL

## Tech Stack

- Python
- SQL
- Amazon Redshift
- Amazon S3
- IAM role-based access
- `psycopg2`
- `configparser`

## Project Structure

```text
SparkifyRedshiftWarehouse/
├── README.md
├── create_tables.py
├── etl.py
├── sql_queries.py
├── verify.py
└── dwh.example.cfg
```

## File Guide

| File | Purpose |
|------|---------|
| `create_tables.py` | Drops existing tables and creates staging and analytics tables in Redshift |
| `etl.py` | Loads raw data from S3 into staging tables and inserts transformed data into the final schema |
| `sql_queries.py` | Stores all DROP, CREATE, COPY, and INSERT SQL statements |
| `verify.py` | Runs row-count checks against staging and analytics tables |
| `dwh.example.cfg` | Public example configuration template for local Redshift, IAM, and S3 settings |

## Dataset

- **Song data:** `s3://udacity-dend/song_data`
- **Log data:** `s3://udacity-dend/log_data`
- **Log JSON path:** `s3://udacity-dend/log_json_path.json`
- **Region note:** the source bucket is in `us-west-2`, and the implemented `COPY` commands explicitly use that region

The datasets are not stored in this repository. This project reads them directly from Amazon S3.

## Methodology

1. Create or reset Redshift staging and analytics tables.
2. Bulk-load raw JSON data from S3 into `staging_events` and `staging_songs`.
3. Populate the final warehouse tables using SQL transformations.
4. Validate the load by checking row counts with `verify.py`.

The current implementation joins staged event and song data to populate the `songplays` fact table and uses `DISTINCT` plus window functions in dimension-table loads to reduce duplicate records.

## Redshift Design Notes

- `songplays.songplay_id` uses `IDENTITY(0,1)` instead of `SERIAL`
- `songplays` uses `DISTKEY(user_id)` and `SORTKEY(start_time)`
- `songs` uses `DISTKEY(song_id)`
- `users` and `artists` use `DISTSTYLE ALL`
- `time` uses `DISTKEY(start_time)` and `SORTKEY(start_time)`

## Setup

1. Create a local configuration file from the example template:

```bash
cp dwh.example.cfg dwh.cfg
```

2. Update `dwh.cfg` with your own values for:
   - Redshift cluster host, database name, user, password, and port
   - IAM role ARN with read access to S3
   - S3 paths for log data, song data, and the JSON path file

3. Ensure your Redshift cluster is reachable and the IAM role has the required permissions.

`dwh.cfg` is intentionally not committed to the repository.

## How to Run

Create the tables:

```bash
python create_tables.py
```

Run the ETL pipeline:

```bash
python etl.py
```

Check row counts:

```bash
python verify.py
```

## Expected Outputs

After a successful run, Redshift should contain:

- `staging_events`
- `staging_songs`
- `songplays`
- `users`
- `songs`
- `artists`
- `time`

`verify.py` prints row counts for these tables so you can confirm the load completed.

## Example Validation Counts

The project materials include the following example counts for a successful load. Treat them as reference validation output, not as guaranteed results for every environment.

| Table | Example Count |
|-------|---------------|
| `staging_events` | 8056 |
| `staging_songs` | 14896 |
| `songplays` | 6820 |
| `users` | 96 |
| `songs` | 14896 |
| `artists` | 9553 |
| `time` | 6813 |

## Analytical Use Cases

The warehouse design supports queries such as:

- most played songs
- peak listening hours
- listening behavior by subscription level
- user activity trends over time

## Limitations

- The project depends on an available Amazon Redshift cluster and correctly configured IAM permissions
- Configuration is externalized to `dwh.cfg`, which must be created locally before running the scripts
- Validation is limited to row-count checks in the current implementation
