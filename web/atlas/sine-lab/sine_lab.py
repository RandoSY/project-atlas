"""Build a sine table from ruler readings. Run with Python 3, no packages needed."""
from math import sin, radians, isfinite
import csv
from datetime import datetime
from pathlib import Path

def reference(degrees):
    return sin(radians(degrees))

def compare(target, height, length, angle=None):
    measured = height / length
    ideal = reference(target)
    error = measured - ideal
    # Using the reread angle gives a diagnostic, not a perfect correction.
    residual = None if angle is None else measured - reference(angle)
    return [target, angle, height, length, measured, ideal, error, abs(error),
            100 * abs(error) / ideal if ideal else None, length * error, residual]

def read_row(target):
    while True:
        line = input(f"{target:2} degrees > ").strip()
        if not line:
            return None
        try:
            values = [float(x) for x in line.replace(',', ' ').split()]
            if len(values) not in (2, 3) or not all(map(isfinite, values)):
                raise ValueError
            h, length = values[:2]
            if h < 0 or length <= 0 or (len(values)==3 and not 0 <= values[2] <= 90):
                raise ValueError
            if h > length:
                print("Height exceeds the sloping length. Keep this reading and flag it for review.")
            return compare(target, *values)
        except ValueError:
            print("Enter height >= 0, length > 0 and optionally an angle from 0 to 90. Use spaces.")

def main():
    print("Use your paper table first. Enter height and hypotenuse in mm.")
    print("Optional third number = angle reread in degrees. Example: 74.0 149.5 29.5")
    print("Press Enter to skip a row. Skip all rows for a reference table only.")
    rows = []
    for target in range(0, 91, 5):
        row = read_row(target)
        if row is None:
            row = [target, None, None, None, None, reference(target)] + [None]*5
        rows.append(row)

    print(" deg   measured  reference    signed   absolute     abs %    gap mm")
    for t, a, h, length, m, ref, err, size, pct, gap, residual in rows:
        if m is None:
            print(f"{t:4}          -   {ref:.6f}")
        else:
            percent = 'n/a' if pct is None else f'{pct:.2f}'
            print(f"{t:4}   {m:8.6f}   {ref:.6f} {err:+9.6f}   {size:.6f} {percent:>9} {gap:+9.2f}")
    sample = [r for r in rows if 0 < r[0] < 90 and r[4] is not None]
    if sample:
        worst = max(sample, key=lambda r:r[7])
        print(f"Interior rows: {len(sample)}/17. Mean absolute error: "
              f"{sum(r[7] for r in sample)/len(sample):.6f}")
        print(f"Largest absolute error: {worst[7]:.6f} at {worst[0]} degrees (first if tied).")
    output = Path(__file__).resolve().with_name(datetime.now().strftime('sine_%Y%m%d_%H%M%S_%f.csv'))
    try:
        with output.open('x', newline='', encoding='utf-8') as file:
            writer = csv.writer(file)
            writer.writerow('target_deg reread_deg height_mm length_mm measured reference signed_error absolute_error absolute_percent_error height_gap_mm residual_at_reread'.split())
            writer.writerows(rows)
        print("Saved", output)
    except OSError as exc:
        print("Could not save CSV. Copy the table above.", exc)

if __name__ == '__main__':
    main()
