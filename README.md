# ECO346 Lab Exam, Part II (Fall 2026, Section B)

**Name:** Rubeem Afzal | **Reg. no:** FA24-BED-058 | **Language:** Python (geopandas, mapclassify, matplotlib)
**N = 58:** focus country Egypt (EGY), focus district Narowal (dist_code 226), world change **W2** (58 is even), district change **D1** (58 mod 3 = 1).

Run it with `pip install -r requirements.txt` then `python code/analysis.py` from the repo root. Every file is read straight from the course repository.

## Q13. World change W2: Robinson beside Equal Earth

![W2](figures/w2_equal_earth_vs_robinson.svg)

Share of total area by continent, Antarctica excluded (the "Seven seas" unit is 0.0% in both):

| Continent | Equal Earth (%) | Robinson (%) |
|---|---|---|
| Africa | 22.2 | **19.2** |
| Asia | 23.1 | 21.9 |
| Europe | 17.1 | **20.7** |
| North America | 18.1 | 20.9 |
| Oceania | 6.3 | 5.7 |
| South America | 13.2 | 11.5 |

Egypt's area in Robinson divided by its area in Equal Earth: **0.89**.

**My prediction:** Egypt looks smaller, and Africa's share falls.

**Result against prediction:**
I was right on both. Egypt shrinks to 0.89 of its Equal Earth area, and Africa's share falls from 22.2% to 19.2%. Robinson is a compromise projection: it distorts shape and area a little to look balanced, so it is not equal-area. Land near the equator is drawn too small and high latitudes too large, so Europe rises from 17.1% to 20.7% and passes Africa. I did not predict the size: Africa loses 3 points, against 12 under Web Mercator. The Chapter 7 idea is that a choropleth needs an equal-area projection, because readers judge importance by area.

## Q14. District change D1: domestic beside foreign remittances

![D1](figures/d1_foreign_vs_domestic.svg)

A household receives domestic remittances if `hh_inc_remit_dom > 0`. Shares are weighted by `hhweight`, and the 18 households with a missing value are left out. Red hatching = fewer than 50 households (7 districts); gray = not surveyed (Gilgit-Baltistan, Azad Jammu and Kashmir, and five Balochistan districts).

| Fisher-Jenks classes (%, district counts in brackets) | Class 1 | Class 2 | Class 3 | Class 4 | Class 5 |
|---|---|---|---|---|---|
| Foreign (Assignment 4) | 0.00 to 2.75 (71) | 2.75 to 8.39 (28) | 8.39 to 15.84 (16) | 15.84 to 25.89 (6) | 25.89 to 37.68 (5) |
| Domestic (new) | 0.00 to 4.27 (65) | 4.27 to 12.28 (31) | 12.28 to 25.04 (21) | 25.04 to 40.44 (6) | 40.44 to 65.09 (3) |

| | Foreign | Domestic |
|---|---|---|
| Districts at exactly zero | 43 | **27** |
| Narowal's share | 9.43% | **40.44%** |
| Narowal's class | 3 | **4** (it is the upper limit of the class) |

**My prediction:** Narowal's domestic share is higher than its foreign share, and there are fewer zero districts.

**Result against prediction:**
I was right on both directions. Narowal's domestic share is 40.44% (class 4), over four times its foreign 9.43% (class 3), and zero districts fall from 43 to 27. I missed how uneven the change is: only 74 of 126 districts have a higher domestic share. Sindh's zeros fell from 21 to 6, but Balochistan's only from 22 to 19. The Chapter 7 idea is classification: Fisher-Jenks breaks come from the data, so class 4 means 25.04 to 40.44 here but 15.84 to 25.89 on the foreign map, and the colors cannot be compared directly.
