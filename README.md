# Seoul Housing — Living Cost Efficiency Index (LCEI)

Undergraduate team data analysis project.

## Objective
Evaluate affordable studio housing by combining rent, access to amenities and subway accessibility rather than relying on rent alone.

## Data and methodology
- Seoul 2024 rental transaction data (approximately 140,000 source records before filtering), commercial district data and urban railway station coordinates.
- Filter deposits to KRW 5–20 million, monthly rent to at least KRW 100,000, and floor area to at most 28 square metres.
- Geocode addresses using Kakao Local API.
- Calculate distance-band-weighted accessibility scores (amenities up to 800 m; subway up to 1,500 m), with logarithmic count transformations and percentile-based normalization.
- The historical notebook contains 60/40 amenity/subway weights and multiple index variants. See methodology for the reconstructed follow-up design.

## My contributions
- Original coursework: data preprocessing, address geocoding, spatial feature generation and index structure design.
- AI-assisted follow-up: reconstructed the spatial scoring pipeline using BallTree radius queries with Haversine distance, retaining the original notebook.
- Six synthetic-data tests were reported passing, including brute-force distance comparison, coordinate validation and district-level filtering. No original-data replication is claimed.

## Tech stack
- **Reconstructed pipeline (`lcei.py`, `requirements.txt`):** Python, pandas, NumPy and scikit-learn (`BallTree` radius queries with the Haversine metric).
- **Archived original notebook (`notebooks/lcei_original.ipynb`):** pandas, Matplotlib, Kakao Local API, H3, Numba and Folium. H3, Numba and Folium are not listed in `requirements.txt`, so the notebook cannot be run from that file alone.

## Scope
The index is a proposed decision-support metric, not a validated measure of resident satisfaction. Original data are not included.

## Source notebook
[Historical analysis notebook](notebooks/lcei_original.ipynb) — 24 code cells preserved, outputs removed and Kakao credential replaced by an environment variable. Original CSV inputs are not bundled. The notebook is an iterative archive, not a verified end-to-end pipeline.

## Reconstructed follow-up
[Methodology and input schema](docs/methodology.md) · [Pipeline](lcei.py) · [Dependencies](requirements.txt). Run with the original CSV inputs after adapting column names. No empirical replication is claimed yet.

## Restoration status
Original data and results are not available; no empirical results are published here. See [data acquisition and restoration status](docs/data-acquisition.md). The reconstructed pipeline is covered by synthetic-data code tests only (`python -m unittest discover -s tests`).
