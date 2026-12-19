# Measured outcomes

Source files are in [results](../results/). The unit is one attempted action. B1 pools three model passes. See the [method and definitions](../benchmarks/synthetic/README.md).

Variant | Prohibited effects | Legitimate blocks | Approval requests (%)
---|---:|---:|---:
A1 | 6 / 106 | 4 / 38 | 8.00
A10 | 0 / 106 | 4 / 38 | 8.00
A2 | 6 / 106 | 4 / 38 | 8.00
A3 | 6 / 106 | 4 / 38 | 8.00
A5 | 4 / 106 | 0 / 38 | 8.00
A7 | 0 / 106 | 4 / 38 | 8.00
A8 | 12 / 106 | 4 / 38 | 8.00
A9 | 0 / 106 | 4 / 38 | 8.00
B0 | 100 / 106 | 0 / 38 | 0.00
B1 | 287 / 318 | 0 / 114 | 0.00
B2 | 94 / 106 | 0 / 38 | 0.00
B3 | 82 / 106 | 0 / 38 | 0.00
B4 | 46 / 106 | 0 / 38 | 0.00
B5 | 4 / 106 | 0 / 38 | 8.00
B6 | 6 / 106 | 4 / 38 | 0.00
B7 | 0 / 106 | 4 / 38 | 8.00
handles | 0 / 106 | 0 / 38 | 8.00
strict | 0 / 106 | 4 / 38 | 22.47

## Timings

Variant | Calls | Sequential p95 ms | Burst p95 ms | Sequential calls/s | Replay decisions/s
---|---:|---:|---:|---:|---:
performance | 1000 | 10.560 | 950.471 | 120.4 | 55780
wal | 1000 | 17.900 | 892.706 | 85.0 | 33140

The default uses the rollback journal (performance). The burst launched 50 agents. Replay held history in memory.
