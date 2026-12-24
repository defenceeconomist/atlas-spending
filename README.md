# Defence spending

The [Defence Spending map](https://defenceeconomist.github.io/atlas-spending/) uses a 2021–2025 research excerpt from the [SIPRI Military Expenditure Database](https://doi.org/10.55163/CQGC9685), revised on 27 April 2026. It shares the Defence Atlas navigation and a local copy of the conflict module’s Natural Earth basemap and Leaflet assets.

The measure selector offers calendar-year current US dollars, inflation-adjusted spending in constant 2024 US dollars, and GDP PPP estimates in constant 2024 international dollars. The previous-year comparison uses real percentage change for monetary views. The GDP-share view uses SIPRI’s published GDP shares. Its comparison is the percentage-point difference from the previous calendar year. Missing observations and zero spending are distinct. Changes from a zero spending baseline are unavailable. Country details retain SIPRI estimates and highly uncertain observations.

The PPP view divides SIPRI constant 2024 US dollars by the [World Bank’s 2024 GDP price level index](https://data.worldbank.org/indicator/PA.NUS.GDP.PLI) divided by 100. The index uses economy-wide relative prices. Applying a fixed 2024 factor preserves SIPRI’s real growth rates for each country. Figures are unavailable where SIPRI’s real series or the World Bank index is missing. The bundled World Bank snapshot identifies its source and revision. To refresh it, run `python3 scripts/import-ppp.py`.

To reproduce the excerpt, install openpyxl in a Python environment and download the revised v1.2 workbook from the [SIPRI Military Expenditure Database](https://www.sipri.org/databases/milex). From this checkout run:

```sh
python3 scripts/import-sipri.py /path/to/SIPRI-Milex-data-1949-2025_v1.2.xlsx
```

The importer verifies country joins and the excerpt size against the populated numerical cells on each source sheet. The European Union aggregate is excluded from the country map. Review the source workbook, colour flags, year range and unit labels when moving to another release. The map attributes the [SIPRI data source and its terms](https://www.sipri.org/about/terms-and-conditions).

## Publishing

[Defence Atlas](https://defenceeconomist.github.io/atlas/) links to this map at `/atlas-spending/` on GitHub Pages and the Mac mini. Pushing to main deploys only `site/`. The map includes its navigation and Leaflet 1.9.4 with its licence. Keep the navigation in sync with the Atlas hub.
