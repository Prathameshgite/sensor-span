# Sensor Span

A sensor reports more often when its value changes. A simple average gives those busy moments extra weight. Sensor Span weights each reading by time and reports how much of the recording was lost to gaps.

## Try the synthetic example

Use Python 3.10+ in this folder. Everything runs locally with the standard library.

```sh
python -m unittest
python span.py sample.csv --max-age 4 --limit 25
```

```text
Time-weighted mean: 23.75
Covered: 8s | Unknown: 6s
Above limit: 3s
```

The reading of 20 lasts one second, then 30 lasts three seconds. The next 20 expires after four seconds. The remaining six seconds are unknown. The mean is (20 × 1 + 30 × 3 + 20 × 4) / 8. Only the interval from second 1 to second 4 exceeds 25.

## Use your own trace

Supply a UTF-8 CSV headed `second,value`. Use at least two strictly increasing nonnegative integer timestamps in seconds and finite numeric values in one unit. Choose a positive integer maximum age based on how long a reading remains useful. The limit uses the same unit as the readings.

The previous reading holds until the next sample or expiry, whichever comes first. Unknown time contributes to neither the mean nor the time strictly above the limit. The final sample closes the window and has no duration. Invalid inputs exit with code 2.

## Limits

Processes one sensor in one pass with constant working memory. The step model suits held readings. It cannot reconstruct changes between measurements. If outages coincide with extreme readings, the covered mean can be biased. Check unknown time before comparing runs.
