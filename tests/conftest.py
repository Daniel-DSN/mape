"""Global test guards — isolation before anything else runs.

MAPE_TEST_MODE kills every AMBIENT resolution in the app (database
DSN today, anything the .env holds on the machine running the suite).
The suite must NEVER dial the production database: a developer with
MAPE_DATABASE_URL in .env would otherwise leak tests into Supabase.

Conftest runs before any test imports, so the flag is set before the
first create_app()/create_engine_from_config() call resolves.
"""

import os

os.environ.setdefault("MAPE_TEST_MODE", "1")
