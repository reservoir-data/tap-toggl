"""Tests standard tap features using the built-in SDK tests library.

Copyright (c) 2026 Edgar-Ramírez Mondragón
"""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from typing import Any

from singer_sdk.testing import SuiteConfig, get_tap_test_class

from tap_toggl.tap import TapToggl

SAMPLE_CONFIG: dict[str, Any] = {
    "start_date": (datetime.now(UTC) - timedelta(days=30)).isoformat(),
}

TestTapToggl = get_tap_test_class(
    TapToggl,
    config=SAMPLE_CONFIG,
    suite_config=SuiteConfig(
        max_records_limit=10,
        ignore_no_records_for_streams=[
            "clients",
            "groups",
            "organization_users",
            "projects",
            "tags",
            "tasks",
            "time_entries",
            "workspaces",
        ],
    ),
)

# The `runner` fixture already syncs every stream, so this test would only repeat the
# same requests and use up the hourly Toggl API quota.
del TestTapToggl.test_tap_stream_connections  # type: ignore[attr-defined]  # ty: ignore[missing-attribute]
