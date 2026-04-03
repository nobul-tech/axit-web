#!/usr/bin/env python3
"""
Ship aitools harness KPI events to Datadog using official SDK.
Supports historical metrics (timestamps older than 1 hour).
"""

import sqlite3
import os
from datetime import datetime, timezone

from datadog_api_client import ApiClient, Configuration
from datadog_api_client.v2.api.metrics_api import MetricsApi
from datadog_api_client.v2.model.metric_intake_type import MetricIntakeType
from datadog_api_client.v2.model.metric_payload import MetricPayload
from datadog_api_client.v2.model.metric_point import MetricPoint
from datadog_api_client.v2.model.metric_series import MetricSeries

DB = os.path.expanduser("~/repos/aitools/.aitools/harness.db")
PREFIX = "nobul"


def iso_to_unix(iso_str):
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

    # Build series using official SDK models
    series = []
    for row in rows:
        metric_name = f"{PREFIX}.{row['metric_name']}"
        ts = iso_to_unix(row["collected_at"])

        series.append(
            MetricSeries(
                metric=metric_name,
                type=MetricIntakeType.GAUGE,
                points=[
                    MetricPoint(
                        timestamp=ts,
                        value=float(row["metric_value"]),
                    ),
                ],
                tags=[
                    f"source:harness",
                    f"session:{row['session_id']}",
                    f"project:aitools",
                ],
            )
        )

    body = MetricPayload(series=series)

    # Configure — reads DD_API_KEY and DD_SITE from environment
    configuration = Configuration()
    configuration.server_variables["site"] = os.environ.get(
        "DD_SITE", "us5.datadoghq.com"
    )

    print(f"Submitting {len(series)} metrics to {configuration.server_variables['site']}...")

    with ApiClient(configuration) as api_client:
        api_instance = MetricsApi(api_client)
        response = api_instance.submit_metrics(body=body)
        print(response)

    print("Done.")


if __name__ == "__main__":
    main()
