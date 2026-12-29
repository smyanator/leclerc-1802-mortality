"""Balance sheet test with different limits on losses from other causes."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from leclerc.epidemic import matches_balance_sheet
from leclerc.runs import MODERN, OUTBREAKS, STARTS, interval, run_blocks, write
from leclerc.sources import ALIVE_7_OCTOBER

LIMITS = (0.067, 0.10, 0.15, 0.20, 0.30)
SEEDS = {"high": 72000, "low": 93000}


def main():
    rows = []
    for start, men in STARTS.items():
        for limit in LIMITS:
            for version, (ports, spread) in OUTBREAKS.items():
                table = run_blocks(SEEDS[start] + 100 * ports, start=men, ports=ports,
                                   spread=spread, other_losses=limit)
                k = matches_balance_sheet(table, ALIVE_7_OCTOBER)
                modern = (table.ifr <= MODERN).values
                hits = int((k & modern).sum())
                rows.append({
                    "start": start, "version": version, "other_loss_limit": round(100 * limit, 1),
                    "matches": int(k.sum()), "modern_runs": int(modern.sum()),
                    "modern_matches": hits,
                    "percent_modern_matching": round(100 * hits / modern.sum(), 3),
                    **interval(table.ifr[k], "ifr"),
                })
    write(rows, "other_loss_limit")


if __name__ == "__main__":
    main()
