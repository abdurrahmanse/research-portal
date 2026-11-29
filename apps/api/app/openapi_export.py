"""Writes the API contract without a database or secrets.

Usage: python -m app.openapi_export <output path>
"""

import json
import sys
from pathlib import Path

from app.core.config import Settings
from app.main import create_app


def main() -> None:
    settings = Settings(
        _env_file=None,
        environment="test",
        database_url="postgresql+asyncpg://unused/unused",
        redis_url="redis://unused",
        app_url="http://unused",
        secret_key="x" * 32,
        email_driver="console",
    )
    schema = create_app(settings).openapi()
    Path(sys.argv[1]).write_text(json.dumps(schema, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
