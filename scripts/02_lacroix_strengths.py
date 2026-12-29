"""Monthly test with army strengths derived from Lacroix."""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from leclerc.epidemic import matches_months
from leclerc.runs import MODERN_EXACT, interval, monthly_targets, run_blocks, write

VERSIONS = {
    "reinforced, one epidemic": dict(reinforced=True, ports=1, spread=0),
    "not reinforced, one epidemic": dict(reinforced=False, ports=1, spread=0),
    "reinforced, four ports": dict(reinforced=True, ports=4, spread=90),
    "not reinforced, four ports": dict(reinforced=False, ports=4, spread=90),
}
CHANGES = {
    "none": {},
    "other losses up to 6.7 per 100 a month": dict(other_losses=0.067),
    "other losses up to 20 per 100 a month": dict(other_losses=0.20),
    "reproduction number 2 to 5": dict(reproduction=(2, 5)),
    "interval coefficient of variation 0.5": dict(interval_cv=0.5),
    "interval 10 to 20 days": dict(interval=(10, 20)),
}


def main():
    targets = monthly_targets()
    tolerance_rows, scale_rows = [], []
    for j, (version, options) in enumerate(VERSIONS.items()):
        table = run_blocks(5000 + 100 * j, **options)
        modern = (table.ifr <= MODERN_EXACT).values
        for tolerance in (0.2, 0.3, 0.4):
            k = matches_months(table, targets, tolerance)
            tolerance_rows.append({
                "version": version, "tolerance": tolerance, "runs": len(table),
                "matches": int(k.sum()), "modern_matches": int((k & modern).sum()),
                **interval(table.ifr[k], "ifr"), **interval(table.attack[k], "infected"),
            })
        for scale in np.arange(10, 2, -1) / 10:
            k = matches_months(table, {m: v * scale for m, v in targets.items()})
            scale_rows.append({
                "version": version, "scale": scale, "matches": int(k.sum()),
                "modern_matches": int((k & modern).sum()), **interval(table.ifr[k], "ifr"),
            })
    write(tolerance_rows, "lacroix_tolerance")
    write(scale_rows, "lacroix_scaled_totals")

    rows = []
    for change, options in CHANGES.items():
        table = run_blocks(9000, blocks=8, **options)
        k = matches_months(table, targets)
        rows.append({
            "change": change, "runs": len(table), "matches": int(k.sum()),
            "modern_matches": int((k & (table.ifr <= MODERN_EXACT).values).sum()),
            **interval(table.ifr[k], "ifr"),
        })
    write(rows, "lacroix_changed_ranges")


if __name__ == "__main__":
    main()
