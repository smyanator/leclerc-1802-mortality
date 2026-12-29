# Reported deaths in Leclerc's army, Saint-Domingue, 1802

Code and data for a study that asks whether yellow fever alone can account for the
deaths reported in General Leclerc's army in 1802. The analysis compares figures from
Leclerc's published letters and from Lacroix's memoir with modern estimates of deaths
per yellow fever infection.

## Contents

| Path | Purpose |
|---|---|
| `leclerc/sources.py` | Historical figures, each with its source |
| `leclerc/epidemic.py` | Epidemic model |
| `leclerc/runs.py` | Shared settings, parallel runs and output |
| `scripts/` | Analysis steps, numbered in order |
| `data/` | Map data and the loss estimates shown in Figure 4 |
| `results/` | Output tables (CSV) |
| `figures/` | Figures 1 to 4 (PNG and PDF) |

## Requirements

Python 3.14 with the packages in `requirements.txt`.

```
python -m pip install -r requirements.txt
```

## Reproducing the results

Run the scripts from the repository root. Script 05 needs the output of script 01. The
others are independent of each other.

| Script | Output in `results/` | In the paper |
|---|---|---|
| `python scripts/01_source_figures.py` | `monthly_rates.csv`, `source_checks.csv` | Table 4 |
| `python scripts/02_lacroix_strengths.py` | `lacroix_*.csv` | Earlier test with Lacroix's strengths |
| `python scripts/03_main_tests.py` | `balance_sheet_test.csv`, `monthly_test.csv`, `other_loss_bands.csv` | Table 5 and the reverse test |
| `python scripts/04_other_loss_limit.py` | `other_loss_limit.csv` | Sensitivity to other losses |
| `python scripts/05_figures.py` | Files in `figures/` | Figures 1 to 4 |

All random seeds are fixed, so repeated runs with the same package versions give the
same tables.

## Method

Each simulated epidemic draws one value for every unknown parameter, then follows the
army day by day from 1 April 1802. A run is kept if it reproduces Leclerc's figures:

- **Balance sheet:** 10,400 men alive on 7 October, within 20 percent. The test is
  repeated at 30 percent. Reinforcements stop at the 6,732 men reported by 13 September,
  because the balance sheet does not count the 910 who came later.
- **Monthly figures:** losses in Floréal, Prairial, Messidor and Fructidor, each within
  30 percent. The test is repeated without Messidor, because that figure is a projection
  of a daily rate.

Each version has 240,000 runs. The share of runs that match compares assumptions. It is
not a probability that an event happened in 1802.

## Column names

- `ifr`: deaths per infection
- `other`: losses from causes other than yellow fever, per 100 men per 30 days
- `modern_runs`, `modern_matches`: runs with 0.161 deaths per infection or fewer
- `high`, `low` (in `start`): 14,500 to 18,500, or 11,000 to 13,000, men alive on 1 April
- `percent_in_balance`, `alive_median`: among runs that match the monthly figures, the
  percent that also match the balance sheet and the median number of men alive on 7 October
- `best_worst_month`: smallest value, over all runs, of the largest monthly error
- `_median`, `_low`, `_high`: median and central 95 percent

## Sources

- Geggus, D. (1979) "Yellow Fever in the 1790s: The British Army in Occupied Saint
  Domingue." *Medical History* 23 (1): 38-58. https://doi.org/10.1017/S0025727300051012
- Johansson, M. A., P. F. C. Vasconcelos, and J. E. Staples (2014) "The Whole Iceberg:
  Estimating the Incidence of Yellow Fever Virus Infection from the Number of Severe
  Cases." *Transactions of the Royal Society of Tropical Medicine and Hygiene* 108 (8):
  482-87. https://doi.org/10.1093/trstmh/tru092
- Lacroix, P. de (1819) *Mémoires pour servir à l'histoire de la révolution de
  Saint-Domingue*, vol. 2. Paris: Pillet aîné.
  https://archive.org/details/mmoirespourser02lacr
- Roussier, P., ed. (1937) *Lettres du général Leclerc, commandant en chef de l'armée de
  Saint-Domingue en 1802*. https://www.persee.fr/doc/sfhom_1961-8166_1937_edc_6_1
- Coastline and border: Natural Earth (public domain).

## Use of artificial intelligence

The code was written with Claude (Anthropic), an artificial intelligence tool.
