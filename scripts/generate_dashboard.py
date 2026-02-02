#!/usr/bin/env python3
"""
Generate interactive dashboard from competitor analysis database.

Usage:
    python generate_dashboard.py <database_path> [output_dir] [--serve] [--port PORT]
    python generate_dashboard.py competitors.db
    python generate_dashboard.py competitors.db ./dashboard --serve
    python generate_dashboard.py competitors.db --serve --port 3000

Outputs:
    <output_dir>/index.html  - Dashboard page
    <output_dir>/data.json   - Feature data
"""

from __future__ import annotations

import functools
import http.server
import json
import os
import shutil
import socketserver
import sqlite3
import sys
import webbrowser
from dataclasses import dataclass
from pathlib import Path
from typing import Any


class DatabaseError(Exception):
    """Raised when database operations fail."""
    pass


@dataclass(frozen=True)
class Config:
    """Configuration for dashboard generation."""

    db_path: Path
    output_dir: Path
    template_path: Path
    serve: bool = False
    port: int = 8080

    def __post_init__(self) -> None:
        """Validate configuration on instantiation."""
        if not self.db_path.exists():
            raise DatabaseError(f"Database not found: {self.db_path}")
        if not self.template_path.exists():
            raise FileNotFoundError(f"Template not found: {self.template_path}")

    @classmethod
    def from_args(cls, args: list[str]) -> Config:
        """Create config from command line arguments."""
        serve = "--serve" in args
        args = [a for a in args if a != "--serve"]

        port = 8080
        if "--port" in args:
            port_idx = args.index("--port")
            if port_idx + 1 < len(args):
                port = int(args[port_idx + 1])
                args = args[:port_idx] + args[port_idx + 2 :]
            else:
                args = args[:port_idx]

        if len(args) < 1:
            raise ValueError("Database path required")

        db_path = Path(args[0]).resolve()
        output_dir = Path(args[1]).resolve() if len(args) > 1 else db_path.parent / "dashboard"

        script_dir = Path(__file__).parent
        template_path = script_dir.parent / "assets" / "dashboard-template.html"

        return cls(
            db_path=db_path,
            output_dir=output_dir,
            template_path=template_path,
            serve=serve,
            port=port,
        )


def query_competitors(conn: sqlite3.Connection) -> list[dict[str, Any]]:
    """Query all competitors."""
    conn.row_factory = sqlite3.Row
    cursor = conn.execute("""
        SELECT id, name, url, description, created_at
        FROM competitors
        ORDER BY name
    """)
    return [dict(row) for row in cursor.fetchall()]


def query_categories(conn: sqlite3.Connection) -> list[dict[str, Any]]:
    """Query all categories."""
    conn.row_factory = sqlite3.Row
    cursor = conn.execute("""
        SELECT id, name, description
        FROM categories
        ORDER BY name
    """)
    return [dict(row) for row in cursor.fetchall()]


def query_features(conn: sqlite3.Connection) -> list[dict[str, Any]]:
    """Query all features with competitor and category names."""
    conn.row_factory = sqlite3.Row
    cursor = conn.execute("""
        SELECT
            f.id,
            f.name as feature_name,
            f.description,
            f.complexity,
            f.estimated_hours_min,
            f.estimated_hours_max,
            f.source_url,
            f.notes,
            c.name as competitor_name,
            c.url as competitor_url,
            cat.name as category
        FROM features f
        JOIN competitors c ON f.competitor_id = c.id
        LEFT JOIN categories cat ON f.category_id = cat.id
        ORDER BY c.name, cat.name, f.estimated_hours_max DESC
    """)
    return [dict(row) for row in cursor.fetchall()]


def load_data(config: Config) -> dict[str, Any]:
    """Load all data from database."""
    try:
        conn = sqlite3.connect(config.db_path)
        data = {
            "competitors": query_competitors(conn),
            "categories": query_categories(conn),
            "features": query_features(conn),
        }
        conn.close()
        return data
    except sqlite3.Error as e:
        raise DatabaseError(f"Failed to query database: {e}")


def generate_dashboard(config: Config) -> dict[str, Any]:
    """Generate dashboard files. Returns loaded data."""
    config.output_dir.mkdir(parents=True, exist_ok=True)

    data = load_data(config)

    data_path = config.output_dir / "data.json"
    data_path.write_text(json.dumps(data, indent=2, default=str))

    html_path = config.output_dir / "index.html"
    shutil.copy(config.template_path, html_path)

    print(f"Dashboard generated: {config.output_dir}")
    print(f"  index.html - Dashboard page")
    print(f"  data.json  - {len(data['features'])} features, {len(data['competitors'])} competitors")

    return data


def serve_dashboard(config: Config) -> None:
    """Start HTTP server and open browser."""
    handler = functools.partial(
        http.server.SimpleHTTPRequestHandler,
        directory=str(config.output_dir),
    )

    with socketserver.TCPServer(("", config.port), handler) as httpd:
        url = f"http://localhost:{config.port}"
        print(f"\nServing at {url}")
        print("Press Ctrl+C to stop\n")
        webbrowser.open(url)
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nStopped")


def main() -> int:
    """Main entry point."""
    if len(sys.argv) < 2:
        print(__doc__)
        return os.EX_USAGE

    try:
        config = Config.from_args(sys.argv[1:])
        generate_dashboard(config)

        if config.serve:
            serve_dashboard(config)

        return os.EX_OK
    except ValueError as e:
        print(f"Usage error: {e}", file=sys.stderr)
        return os.EX_USAGE
    except DatabaseError as e:
        print(f"Database error: {e}", file=sys.stderr)
        return os.EX_NOINPUT
    except FileNotFoundError as e:
        print(f"File error: {e}", file=sys.stderr)
        return os.EX_NOINPUT
    except OSError as e:
        print(f"OS error: {e}", file=sys.stderr)
        return os.EX_IOERR
    except Exception as e:
        print(f"Unexpected error: {e}", file=sys.stderr)
        return os.EX_SOFTWARE


if __name__ == "__main__":
    sys.exit(main())
