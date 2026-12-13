"""Check fixed-rate CSV logs in one pass using exact integer timestamps."""

import argparse
import csv
import json
import sys
from collections import Counter


def audit(stream, column, period, tolerance=0, limit=10):
    """Compare adjacent timestamps. Bound memory by the requested example count."""
    if period <= 0 or not 0 <= tolerance < period or limit < 0:
        raise ValueError("require period > tolerance >= 0 and limit >= 0")
    rows = csv.reader(stream, strict=True)
    header = next(rows, [])
    if header:
        header[0] = header[0].lstrip("\ufeff")
    if header.count(column) != 1:
        raise ValueError(f"expected exactly one column named {column!r}")
    index = header.index(column)
    counts = Counter()
    examples = []
    previous = None
    samples = 0
    for row in rows:
        if not row:
            continue
        if len(row) != len(header):
            raise ValueError(f"line {rows.line_num}: unexpected number of fields")
        try:
            current = int(row[index], 10)
        except ValueError:
            raise ValueError(f"line {rows.line_num}: expected integer timestamp") from None
        samples += 1
        if previous is not None:
            delta = current - previous
            if delta == 0:
                kind = "duplicate"
            elif delta < 0:
                kind = "backward"
            elif delta > period + tolerance:
                kind = "late"
            elif delta < period - tolerance:
                kind = "early"
            else:
                kind = None
            if kind:
                counts[kind] += 1
                if len(examples) < limit:
                    examples.append(dict(line=rows.line_num, kind=kind, delta=delta))
        previous = current
    if samples < 2:
        raise ValueError("need at least two samples")
    return dict(samples=samples, anomalies=sum(counts.values()),
                counts=dict(counts), examples=examples)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", help="UTF-8 CSV path or - for stdin")
    parser.add_argument("--column", default="time_ms", help="timestamp field (default time_ms)")
    parser.add_argument("--period", type=int, required=True, help="expected interval in timestamp units")
    parser.add_argument("--tolerance", type=int, default=0, help="allowed deviation in either direction")
    parser.add_argument("--limit", type=int, default=10, help="maximum examples to print")
    parser.add_argument("--json", action="store_true", help="print a machine-readable report")
    args = parser.parse_args(argv)
    options = (args.column, args.period, args.tolerance, args.limit)
    try:
        if args.file == "-":
            result = audit(sys.stdin, *options)
        else:
            with open(args.file, encoding="utf-8-sig", newline="") as stream:
                result = audit(stream, *options)
    except (ValueError, OSError, csv.Error) as error:
        parser.error(str(error))
    if args.json:
        print(json.dumps(result, sort_keys=True))
    else:
        print(f"{result['samples']} samples, {result['anomalies']} anomalous intervals")
        for kind, total in sorted(result["counts"].items()):
            print(f"  {kind}: {total}")
        for item in result["examples"]:
            print("line {line}: {kind} (delta {delta})".format(**item))
    return int(bool(result["anomalies"]))


if __name__ == "__main__":
    sys.exit(main())
