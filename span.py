"""Time-weighted sensor summaries with a maximum reading lifetime."""
import argparse
import csv
import math
from typing import NamedTuple


class Summary(NamedTuple):
    mean: float
    covered: int
    missing: int
    above: int


def samples(stream):
    reader = csv.reader(stream, strict=True)
    if next(reader, None) != ["second", "value"]:
        raise ValueError("Expected second,value header")
    for number, row in enumerate(reader, 2):
        try:
            timestamp, value = row
            yield int(timestamp), float(value)
        except ValueError:
            raise ValueError(f"Invalid data at record {number}") from None


def summarize(rows, max_age, limit):
    if max_age <= 0 or not math.isfinite(limit):
        raise ValueError("Use a positive lifetime and finite limit")
    covered = missing = above = 0
    mean = 0.0
    previous = None
    for timestamp, value in rows:
        if timestamp < 0 or not math.isfinite(value):
            raise ValueError("Expected nonnegative time and a finite reading")
        if previous is not None:
            start, reading = previous
            gap = timestamp - start
            if gap <= 0:
                raise ValueError("Times must strictly increase")
            duration = min(gap, max_age)
            missing += gap - duration
            total = covered + duration
            mean = mean * (covered / total) + reading * (duration / total)
            covered = total
            if reading > limit:
                above += duration
        previous = timestamp, value
    if not covered:
        raise ValueError("Need at least two samples")
    return Summary(mean, covered, missing, above)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file")
    parser.add_argument("--max-age", required=True, type=int, help="seconds")
    parser.add_argument("--limit", required=True, type=float)
    args = parser.parse_args()
    try:
        with open(args.file, encoding="utf-8-sig", newline="") as stream:
            report = summarize(samples(stream), args.max_age, args.limit)
    except (OSError, ValueError, csv.Error) as error:
        parser.error(str(error))
    print(f"Time-weighted mean: {report.mean:.2f}")
    print(f"Covered: {report.covered}s | Unknown: {report.missing}s")
    print(f"Above limit: {report.above}s")


if __name__ == "__main__":
    main()
