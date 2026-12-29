"""Historical figures used in the analysis, each with its source.

Roussier 1937: P. Roussier (ed.), Lettres du general Leclerc.
Lacroix 1819: P. de Lacroix, Memoires pour servir a l'histoire de la revolution de Saint-Domingue, vol. 2.
Geggus 1979: D. Geggus, "Yellow Fever in the 1790s", Medical History 23.
Johansson et al. 2014: modern estimates of yellow fever severity and fatality.
"""

import datetime as dt

MONTHS = [
    "Vendemiaire", "Brumaire", "Frimaire", "Nivose", "Pluviose", "Ventose",
    "Germinal", "Floreal", "Prairial", "Messidor", "Thermidor", "Fructidor",
]
YEAR_START = {
    10: dt.date(1801, 9, 23),
    11: dt.date(1802, 9, 23),
    12: dt.date(1803, 9, 24),
}

# Monthly losses in Leclerc's letters (Roussier 1937). Messidor is a projection
# of his rate of 160 deaths a day, reported on 6 July, over 30 days. For
# Fructidor he gave more than 4,000 to Bonaparte and more than 3,000 to the Minister.
MONTHLY_DEATHS = {
    "Germinal": 1200,
    "Floreal": 1800,
    "Prairial": 3000,
    "Messidor": 160 * 30,
    "Fructidor": 4000,
}
FRUCTIDOR_TO_MINISTER = 3000

# Itemized hospital returns (Roussier 1937).
MOLE_MESSIDOR = 677
MOLE_THERMIDOR = 693
FOUR_TOWNS_TWO_MONTHS = 874
FORT_LIBERTE = 392

# Men expected to be alive on 7 October 1802 (Roussier 1937, 232-33).
ALIVE_7_OCTOBER = 10_400

# Table of losses in Lacroix (1819, 2: 341-42).
LACROIX_SENT = 35_131
LACROIX_LOSSES = {
    "Inhabitants killed on Toussaint's orders": 3000,
    "Officers, combat or sickness": 1500,
    "Medical officers, sickness": 750,
    "Soldiers killed in war": 5000,
    "Soldiers dead of sickness": 20651,
    "Naval personnel": 8000,
    "Merchant sailors": 3000,
    "Civil and military employees": 2000,
    "Individuals seeking their fortune": 3000,
    "Inhabitants dead in combat": 800,
    "Inhabitants dead of sickness or fatigue": 1800,
    "Black and coloured men killed in war": 7000,
    "Black and coloured men dead of sickness or fatigue": 2000,
    "Black and coloured men drowned or judicially killed": 4000,
}
LACROIX_SURVIVORS = 2200 + 7500  # fit and sick men

# British deaths per 100 men per month, July to November 1795 (Geggus 1979, table 2).
BRITISH_FORCE_1795 = {7: 13.5, 8: 15.5, 9: 17.7, 10: 21.4, 11: 17.4}

# British regiments, deaths per 100 men in consecutive months (Geggus 1979).
BRITISH_REGIMENTS = {
    (1794, "1st Foot"): (10, 8, 8.5),
    (1794, "49th"): (6, 5.5, 10.5),
    (1794, "23rd"): (22, 29, 10),
    (1794, "41st"): (15, 24, 12),
    (1795, "81st"): (7, 8.6, 25.4, 27.4, 17.2),
    (1795, "96th"): (23.6, 35.5, 42.4, 8.5),
    (1795, "82nd"): (5.1, 14.8, 23.2, 24.2),
    (1795, "83rd"): (1.1, 27.8, 60.0),
    (1795, "130th"): (0.8, 34.2, 33.0, 62.3),
    (1796, "66th"): (0.3, 9.1, 17.1, 19.2, 5.9),
    (1797, "67th"): (2.7, 2.6, 4.2),
}

# Johansson et al. 2014: low, central and high estimates.
SEVERE_PER_INFECTION = (0.05, 0.12, 0.26)
DEATHS_PER_SEVERE_CASE = (0.31, 0.47, 0.62)
DEATHS_PER_INFECTION = tuple(
    s * d for s, d in zip(SEVERE_PER_INFECTION, DEATHS_PER_SEVERE_CASE)
)


def gregorian(day, month, year):
    """Convert a Republican date (day, month name, year 10 to 12) to a Gregorian date."""
    return YEAR_START[year] + dt.timedelta(days=30 * MONTHS.index(month) + day - 1)
