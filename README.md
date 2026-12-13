# TickAudit

Find timing problems in fixed-rate sensor logs before plotting or resampling them. TickAudit reads a CSV once and reports exactly where the sample clock jumps, stalls, or runs backward.

**Python 3.9+ · Standard library only · Works offline**

## Try a 100 Hz capture

From the repository directory, run this command on the included example.

```sh
python3 tickaudit.py example.csv --period 10 --tolerance 1
```

A 100 Hz sensor should produce a sample every 10 ms. This check accepts intervals from 9 through 11 ms.

```text
7 samples, 3 anomalous intervals
  backward: 1
  duplicate: 1
  late: 1
line 5: late (delta 20)
line 6: duplicate (delta 0)
line 7: backward (delta -2)
```

Start at line 5. The clock jumped from 21 to 41 ms. A missing sample is one possible cause. Check the sequence counter or the original capture to distinguish a dropped sample from a delayed reading.

## Check a file in a pipeline

```sh
python3 tickaudit.py - --column tick_us --period 1000 --tolerance 25 --limit 5 --json < capture.csv
```

Use a UTF-8 CSV with a header and at least two samples. The default timestamp column is `time_ms`. Supply integer timestamps and use the same units for the period and tolerance. The tolerance must be nonnegative and smaller than the period.

| Exit code | Meaning |
| --- | --- |
| 0 | All intervals passed |
| 1 | At least one anomaly, including in the example |
| 2 | Invalid arguments, unreadable file or malformed input |

JSON reports include `samples`, `anomalies`, `counts` and `examples`. Use `--limit 0` for counts only. The default keeps the first ten examples. Counts cover the full file.

## Interpretation

Each sample is compared with the preceding row in file order. Negative intervals are backward, zero intervals are duplicates, and positive intervals outside tolerance are early or late. The tool skips empty lines. It reports the last physical line of each CSV record, counting the header as line 1.

Split interleaved sensors into separate files first. A counter rollover or device restart appears as a backward step. TickAudit does not infer how many samples were lost, repair timestamps or measure cumulative drift.

## Development

Run `python3 -B -m unittest -v` from this directory. See [Contributing](CONTRIBUTING.md) for the test workflow and [Security](SECURITY.md) for private reporting guidance.

Released under the [MIT license](LICENSE).
