#!/usr/bin/env python3
"""
Initialize SQLite/Turso database for competitor analysis.

Usage:
    python init_db.py <database_path>
    python init_db.py competitors.db
    python init_db.py libsql://your-db.turso.io --token <TURSO_TOKEN>
"""

from __future__ import annotations

import os
import sqlite3
import sys
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import Protocol, runtime_checkable

try:
    import libsql_experimental as libsql
    HAS_LIBSQL = True
except ImportError:
    HAS_LIBSQL = False


class DatabaseType(Enum):
    SQLITE = "sqlite"
    TURSO = "turso"


class ConfigurationError(Exception):
    """Raised when configuration is invalid."""
    pass


class DependencyError(Exception):
    """Raised when a required dependency is missing."""
    pass


@dataclass(frozen=True)
class DatabaseConfig:
    """Configuration for database connection."""

    db_type: DatabaseType
    path: str
    token: str | None = None

    def __post_init__(self) -> None:
        """Validate configuration on instantiation."""
        if self.db_type == DatabaseType.TURSO:
            if not self.token:
                raise ConfigurationError(
                    "Turso auth token required. "
                    "Set TURSO_AUTH_TOKEN env var or use --token flag."
                )
            if not HAS_LIBSQL:
                raise DependencyError(
                    "libsql_experimental not installed. "
                    "Install with: pip install libsql-experimental"
                )

    @classmethod
    def from_args(cls, path: str, token: str | None = None) -> DatabaseConfig:
        """Create config from connection string."""
        if path.startswith(("libsql://", "https://")):
            return cls(
                db_type=DatabaseType.TURSO,
                path=path,
                token=token or os.environ.get("TURSO_AUTH_TOKEN"),
            )
        return cls(
            db_type=DatabaseType.SQLITE,
            path=str(Path(path).resolve()),
            token=None,
        )


@runtime_checkable
class Connection(Protocol):
    """Protocol for database connections."""

    def execute(self, sql: str) -> None: ...
    def executescript(self, sql: str) -> None: ...
    def commit(self) -> None: ...
    def close(self) -> None: ...


SCHEMA_TABLES = """
CREATE TABLE IF NOT EXISTS competitors (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    url TEXT NOT NULL UNIQUE,
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS categories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    description TEXT
);

CREATE TABLE IF NOT EXISTS features (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    competitor_id INTEGER NOT NULL,
    name TEXT NOT NULL,
    description TEXT,
    category_id INTEGER,
    complexity TEXT CHECK(complexity IN ('simple', 'medium', 'complex')) DEFAULT 'medium',
    estimated_hours_min INTEGER,
    estimated_hours_max INTEGER,
    source_url TEXT,
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (competitor_id) REFERENCES competitors(id) ON DELETE CASCADE,
    FOREIGN KEY (category_id) REFERENCES categories(id)
);

CREATE TABLE IF NOT EXISTS analysis_runs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    competitor_id INTEGER NOT NULL,
    urls_analyzed TEXT,
    features_found INTEGER DEFAULT 0,
    notes TEXT,
    run_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (competitor_id) REFERENCES competitors(id) ON DELETE CASCADE
);
"""

SCHEMA_INDEXES = """
CREATE INDEX IF NOT EXISTS idx_features_competitor ON features(competitor_id);
CREATE INDEX IF NOT EXISTS idx_features_complexity ON features(complexity);
CREATE INDEX IF NOT EXISTS idx_features_category ON features(category_id);
CREATE INDEX IF NOT EXISTS idx_analysis_runs_competitor ON analysis_runs(competitor_id);
"""

SCHEMA_VIEWS = """
CREATE VIEW IF NOT EXISTS feature_summary AS
SELECT
    c.name as competitor_name,
    f.name as feature_name,
    f.description,
    cat.name as category,
    f.complexity,
    f.estimated_hours_min,
    f.estimated_hours_max,
    (f.estimated_hours_min + f.estimated_hours_max) / 2.0 as estimated_hours_avg,
    f.source_url
FROM features f
JOIN competitors c ON f.competitor_id = c.id
LEFT JOIN categories cat ON f.category_id = cat.id;

CREATE VIEW IF NOT EXISTS competitor_cost_summary AS
SELECT
    c.name as competitor_name,
    c.url,
    COUNT(f.id) as total_features,
    SUM(CASE WHEN f.complexity = 'simple' THEN 1 ELSE 0 END) as simple_features,
    SUM(CASE WHEN f.complexity = 'medium' THEN 1 ELSE 0 END) as medium_features,
    SUM(CASE WHEN f.complexity = 'complex' THEN 1 ELSE 0 END) as complex_features,
    SUM(f.estimated_hours_min) as total_hours_min,
    SUM(f.estimated_hours_max) as total_hours_max,
    SUM((f.estimated_hours_min + f.estimated_hours_max) / 2.0) as total_hours_avg
FROM competitors c
LEFT JOIN features f ON c.id = f.competitor_id
GROUP BY c.id;
"""

DEFAULT_CATEGORIES: list[tuple[str, str]] = [
    ("core", "Core product functionality"),
    ("integration", "Third-party integrations and APIs"),
    ("ui-ux", "User interface and experience features"),
    ("security", "Security and compliance features"),
    ("analytics", "Reporting and analytics capabilities"),
    ("collaboration", "Team and collaboration features"),
    ("automation", "Workflow automation features"),
    ("admin", "Administration and management features"),
    ("other", "Uncategorized features"),
]


def get_sqlite_connection(config: DatabaseConfig) -> sqlite3.Connection:
    """Create SQLite connection."""
    return sqlite3.connect(config.path)


def get_turso_connection(config: DatabaseConfig) -> Connection:
    """Create Turso connection."""
    return libsql.connect(database=config.path, auth_token=config.token)


def init_schema(conn: Connection, use_executescript: bool = True) -> None:
    """Initialize database schema."""
    if use_executescript:
        conn.executescript(SCHEMA_TABLES)
        conn.executescript(SCHEMA_INDEXES)
        conn.executescript(SCHEMA_VIEWS)
    else:
        for statement in (SCHEMA_TABLES + SCHEMA_INDEXES + SCHEMA_VIEWS).split(";"):
            statement = statement.strip()
            if statement:
                conn.execute(statement)
    conn.commit()


def seed_categories(conn: Connection) -> None:
    """Insert default categories."""
    for name, description in DEFAULT_CATEGORIES:
        try:
            conn.execute(
                "INSERT OR IGNORE INTO categories (name, description) VALUES (?, ?)",
                (name, description),
            )
        except TypeError:
            conn.execute(
                f"INSERT OR IGNORE INTO categories (name, description) "
                f"VALUES ('{name}', '{description}')"
            )
    conn.commit()


def init_database(config: DatabaseConfig) -> None:
    """Initialize the database with schema and seed data."""
    if config.db_type == DatabaseType.SQLITE:
        conn = get_sqlite_connection(config)
        init_schema(conn, use_executescript=True)
        seed_categories(conn)
        conn.close()
        print(f"Initialized SQLite database: {config.path}")
    else:
        conn = get_turso_connection(config)
        init_schema(conn, use_executescript=False)
        seed_categories(conn)
        conn.close()
        print(f"Initialized Turso database: {config.path}")


def parse_args(args: list[str]) -> DatabaseConfig:
    """Parse command line arguments."""
    if len(args) < 1:
        raise ValueError("Database path required")

    path = args[0]
    token = None

    if "--token" in args:
        token_idx = args.index("--token") + 1
        if token_idx < len(args):
            token = args[token_idx]

    return DatabaseConfig.from_args(path, token)


def main() -> int:
    """Main entry point."""
    if len(sys.argv) < 2:
        print(__doc__)
        return os.EX_USAGE

    try:
        config = parse_args(sys.argv[1:])
        init_database(config)
        return os.EX_OK
    except ConfigurationError as e:
        print(f"Configuration error: {e}", file=sys.stderr)
        return os.EX_CONFIG
    except DependencyError as e:
        print(f"Dependency error: {e}", file=sys.stderr)
        return os.EX_UNAVAILABLE
    except sqlite3.Error as e:
        print(f"Database error: {e}", file=sys.stderr)
        return os.EX_IOERR
    except OSError as e:
        print(f"OS error: {e}", file=sys.stderr)
        return os.EX_OSERR
    except Exception as e:
        print(f"Unexpected error: {e}", file=sys.stderr)
        return os.EX_SOFTWARE


if __name__ == "__main__":
    sys.exit(main())
