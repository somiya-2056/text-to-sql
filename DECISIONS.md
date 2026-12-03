# Decisions

| Decision | Why | Trade-off |
|---|---|---|
| SQLite first | No setup, easy to share | Not like a production DB; move to Postgres later |
| SELECT-only check | Model should never modify data | May block valid CTE queries (WITH ...) |
| Retry with error message | Many failures are small syntax mistakes | More API calls, higher cost/latency |
| _add yours_ | | |
