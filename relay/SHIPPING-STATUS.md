# Datadog Shipping Status

## What Works
- **curl → Metrics API v2**: Live data (timestamps < 1 hour old) ships and appears in explorer ✓
- **pup metrics submit --file**: Same as curl, uses OAuth auth ✓
- **Fear & Trust dashboard**: Created via pup, live at us5.datadoghq.com ✓

## What Doesn't Work Yet
- **pup metrics submit --name/--value**: Flag-based submit not implemented in pup CLI
- **Historical metrics**: Enabled for nobul.* prefix but March 25-30 data not appearing yet. Support ticket pending.
- **ship-to-datadog.py (pup version)**: Ships successfully (no errors) but historical points silently dropped
- **ship-to-datadog-sdk.py**: Untested — requires `pip install datadog-api-client`

## Source of Truth
- 142 KPI events live in `~/repos/aitools/.aitools/harness.db`
- CSV export in `relay/kpi-export-20260403.csv`
- Historical data is preserved locally. Datadog ingestion pending support resolution.

## Next Steps
- Resolve historical metrics with Datadog support
- Test SDK-based shipping script
- Wire harness.db to ship in real-time as sessions generate data
