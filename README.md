# Providence homelessness proposal

Team policy project on homelessness in Providence, RI: *Supporting Providence's Transition of Homeless into Permanent Housing* (Rhode Island Coalition to End Homelessness to the Providence City Government).

**Website:** https://political-economy-analysis.github.io/providence_homelessness_proposal/

- `website/index.html`: project page following the final slide deck (problem, baseline, criteria, three options, outcomes matrix, recommendation, appendix). Slide images in `website/slides/` are PNG exports of the final deck (`Providence-Homelessness-Reformatted.pptx.pdf`, exported from Google Slides). The site uses the Rhode Island Coalition to End Homelessness logo and colors to match the deck; the full deck is `website/slides/Providence-Homelessness-Final-Deck.pdf`.
- `website/calculator.html`: the vacancy tax calculator on its own page (https://political-economy-analysis.github.io/providence_homelessness_proposal/calculator.html). The same calculator, from `website/calculators.js` and `website/calculators.css`, also appears on the project page and the dashboard.
- `website/property-map.html`: draft dashboard. A vacancy tax on empty buildings funds incentives for owners to rent vacant units to the city at below-market rents, for households leaving Providence shelters. Shows shelters, vacant homes, city-owned housing and redevelopment sites, with calculators for tax revenue, incentive cost and the balance between them.

## Data

- `website/data/property_layers.js`: city parcels, Redevelopment Agency sites and vacant buildings (City of Providence 2026 tax roll and GIS), from `scripts/make_property_map.py`.
- `website/data/shelters.js`: homeless shelters, compiled from provider sites, the RI Executive Office of Housing and the city's FY2024 CAPER.
- `website/data/basemap.js`: clean base map (U.S. Census Bureau 2024 boundaries and water), from `scripts/make_basemap.py`.
- `website/data/neighborhoods.js`: Providence neighborhoods with 2026 tax roll figures.

The site deploys to GitHub Pages from `website/` on each push to `main` (`.github/workflows/pages.yml`).
