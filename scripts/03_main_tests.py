"""Main tests with Leclerc's own strengths (Table 5).

The first set draws fatality from 0.01 to 0.95 with other losses up to 10 per
100 men a month. The reversed set holds fatality at the modern range and lets
other losses reach 60 per 100 men a month.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from leclerc.epidemic import matches_balance_sheet, matches_months, worst_month_error
from leclerc.runs import (FRUCTIDOR_VALUES, MODERN, MODERN_RANGE, OUTBREAKS, STARTS, interval,
                          monthly_targets, run_blocks, write)
from leclerc.sources import ALIVE_7_OCTOBER

SETS = {
    "all fatality": dict(fatality=(0.01, 0.95), other_losses=0.10),
    "modern fatality": dict(fatality=MODERN_RANGE, other_losses=0.60),
}
SEEDS = {
    ("high", "all fatality"): 71000,
    ("high", "modern fatality"): 73000,
    ("low", "all fatality"): 91000,
    ("low", "modern fatality"): 91000,
}


def main():
    balance, monthly, bands = [], [], []
    for set_name, options in SETS.items():
        for start, men in STARTS.items():
            for version, (ports, spread) in OUTBREAKS.items():
                seed = SEEDS[start, set_name] + 100 * ports
                table = run_blocks(seed, start=men, ports=ports, spread=spread, **options)
                modern = (table.ifr <= MODERN).values
                label = {"set": set_name, "start": start, "version": version}

                for tolerance in (0.2, 0.3):
                    k = matches_balance_sheet(table, ALIVE_7_OCTOBER, tolerance)
                    balance.append({
                        **label, "tolerance": tolerance, "matches": int(k.sum()),
                        "modern_runs": int(modern.sum()),
                        "modern_matches": int((k & modern).sum()),
                        **interval(table.ifr[k], "ifr"),
                        **interval(table.other[k], "other", 2),
                        **interval(table.other[k & modern], "other_if_modern", 2),
                    })
                for fructidor in FRUCTIDOR_VALUES:
                    for messidor in (True, False):
                        targets = monthly_targets(fructidor, messidor)
                        k = matches_months(table, targets)
                        fits = matches_balance_sheet(table, ALIVE_7_OCTOBER)[k]
                        monthly.append({
                            **label, "fructidor": fructidor, "messidor_included": messidor,
                            "matches": int(k.sum()), "modern_matches": int((k & modern).sum()),
                            **interval(table.ifr[k], "ifr"),
                            **interval(table.other[k], "other", 2),
                            "percent_in_balance": round(100 * fits.mean(), 1) if k.any() else None,
                            "alive_median": round(table.alive[k].median()) if k.any() else None,
                            "best_worst_month": round(worst_month_error(table, targets).min(), 3),
                        })
                if set_name == "modern fatality":
                    k = matches_balance_sheet(table, ALIVE_7_OCTOBER)
                    for low in range(0, 60, 5):
                        band = ((table.other >= low) & (table.other < low + 5)).values
                        bands.append({
                            "start": start, "version": version, "other_from": low,
                            "other_to": low + 5, "runs": int(band.sum()),
                            "percent_matching": round(100 * k[band].mean(), 2),
                        })
    write(balance, "balance_sheet_test")
    write(monthly, "monthly_test")
    write(bands, "other_loss_bands")


if __name__ == "__main__":
    main()
