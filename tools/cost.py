"""OpenRation 1.0 economic scenario only; not an edible formula."""
import argparse
import csv
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

D = Decimal

def money(amount):
    return str(amount.quantize(D("0.01"), rounding=ROUND_HALF_UP))

def calculate(path):
    with open(path, encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    lo = hi = base = D("0")
    for row in rows:
        category = row["category"]
        if category == "ingredient":
            low = high = D(row["mass_g_reference"]) * D(row["price_cny_per_kg"]) / 1000
        elif category in ("fixed", "budget"):
            low, high = D(row["fixed_low_cny"]), D(row["fixed_high_cny"])
        else:
            raise ValueError("Unknown category: " + category)
        if not (low.is_finite() and high.is_finite() and D("0") <= low <= high):
            raise ValueError("Invalid price range: " + row["item"])
        lo += low
        hi += high
        if category != "budget":
            base += low
        print(f'{row["item"]}: {money(low)}–{money(high)} CNY ({row["evidence"]})')
    return base, lo, hi

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--csv", type=Path, default=Path(__file__).resolve().parents[1] / "data" / "cost-model.csv")
    p.add_argument("--units", type=int, default=1, help="number of reference production units, not a dosage")
    args = p.parse_args()
    if args.units < 1:
        p.error("--units must be positive")
    base, lo, hi = calculate(args.csv)
    print(f"Base per reference unit: {money(base)} CNY")
    print(f"Estimated subtotal for {args.units} units: {money(lo * args.units)}–{money(hi * args.units)} CNY")
    print("Unverified budget; excludes freight, testing, losses, overhead and other costs. Not a nutrition assessment.")
