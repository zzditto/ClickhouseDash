# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

A Python Dash web application for querying and visualizing ClickHouse data. Provides both raw SQL input and a parameter-based query builder UI (table/column/condition selection). Targets non-programmer users who need to explore ClickHouse data without writing SQL.

## Running the App

```bash
pipenv install
pipenv shell
python index.py
# Opens at http://127.0.0.1:8050/
```

No test runner is configured. The `test/` directory contains a standalone Dash DataTable experiment, not a test suite.

## Architecture

**Entry point:** `index.py` — creates the Dash navbar and URL-based page routing. All pages currently resolve to `ch_show.layout`.

**App singleton:** `app.py` — creates the shared `dash.Dash` instance (with Bootstrap theme) imported by all modules via `from app import app`.

**Page modules (`apps/`):**
- `ch_show.py` — main page layout: left sidebar (`ch_show_info_ch`) + center query area (`ch_show_query`)
- `ch_show_info_ch.py` — left panel: ClickHouse connection form (host/port/user/password/database), shows databases and tables on successful connect. Persists connection changes back to `conf/clickhouse_dash.ini`.
- `ch_show_query.py` — center panel: SQL textarea or parameter-based query builder (up to 3 WHERE conditions with AND/OR). Results displayed in `dash_table.DataTable` with sort/filter/pagination. Supports CSV export.
- `ch_show_history.py` — placeholder, not yet implemented
- `ch_show_tmp.py` — scratch/prototype file with hardcoded ClickHouse credentials

**Utilities (`utils/`):**
- `util_clickhouse.py` — `UtilClickHouse.func_client()` wraps `clickhouse_driver.Client` connection creation
- `util_basic.py` — `UtilBasic` provides config file reading (`func_conf`), logging setup (`func_logging`), and project path resolution
- `constant.py` — directory names and config file name constants

**Configuration (`conf/`):**
- `clickhouse_dash.ini` — main config: ClickHouse connection parameters under `[CLICKHOUSE]`
- `clickhouse_dash_2.ini` — query settings: `flag_num` (max result rows, default 60) under `[OTHER]`

**Key dependencies:** `dash`, `dash-bootstrap-components`, `clickhouse-driver`, `pandas`, `plotly`

## Dash Callback Pattern

All interactive behavior uses Dash callbacks defined with `@app.callback`. Callbacks are scattered across the module files where their UI components live (not centralized). The `from app import app` import is required in every module that registers callbacks.

## Important Notes

- The `clickhouse-driver` uses the native TCP protocol (port 9000 by default), not HTTP.
- SQL queries automatically append `LIMIT flag_num` if no LIMIT clause is present (from `clickhouse_dash_2.ini`).
- `index.py` has a hardcoded `sys.path.append("/home/zz/project/project_training/")` that should be removed for other environments.
- `ch_show_tmp.py` contains hardcoded credentials — do not use as a reference.
