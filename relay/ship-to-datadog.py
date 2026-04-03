#!/usr/bin/env python3
"""
Ship aitools harness KPI events to Datadog via pup metrics submit --file.
Reads from harness.db, builds Datadog-format JSON, submits via pup.
"""

import sqlite3
import json
import subprocess
import tempfile
import os
from datetime import datetime

DB = os.path.expanduser("~/repos/aitools/.aitools/harness.db")
PREFIX = "nobul"

def iso_to_unix(iso_str):
    """Convert ISO timestamp to Unix epoch seconds."""
    dt = datetime.fromisoformat(iso_str.replace("Z", "+00:00"))
    return int(dt.timestamp())

def main():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(
        "SELECT metric_name, metric_value, session_id, collected_at "
        "FROM kpi_events ORDER BY collected_at"
    ).fetchall()
    conn.close()

    print(f"Found {len(rows)} KPI events in harness.db")

    # Build Datadog series format
    series = []
    for row in rows:
        metric_name = f"{PREFIX}.{row['metric_name']}"
        series.append({
            "metric": metric_name,
            "type": 3,  # gauge
            "points": [
                {
                    "timestamp": iso_to_unix(row["collected_at"]),
                    "value": float(row["metric_value"]),
                }
            ],
            "tags": [
                f"source:harness",
                f"session:{row['session_id']}",
                f"project:aitools",
            ],
        })

    payload = {"series": series}

    # Write to temp file
    with tempfile.NamedTemporaryFile(
        mode="w", suffix=".json", delete=False, prefix="dd-metrics-"
    ) as f:
        json.dump(payload, f, indent=2)
        tmpfile = f.name

    print(f"Wrote {len(series)} metrics to {tmpfile}")
    print(f"Submitting via pup...")

    # Submit via pup
    result = subprocess.run(
        ["pup", "metrics", "submit", "--file", tmpfile],
        capture_output=True,
        text=True,
    )

    if result.returncode == 0:
        print(f"✓ Shipped {len(series)} metrics to Datadog US5")
        if result.stdout.strip():
            print(result.stdout)
    else:
        print(f"✗ Failed:")
        print(result.stderr or result.stdout)
        print(f"\nJSON file preserved at: {tmpfile}")
        print("You can inspect and retry: pup metrics submit --file " + tmpfile)
        return

    # Cleanup
    os.unlink(tmpfile)
    print("Done.")

if __name__ == "__main__":
    main()
