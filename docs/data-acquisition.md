# Data acquisition and restoration status

Status as of 2026-12-06: **the original CSV files and results are not available**, and the pipeline has **not** been re-run on real Seoul data. No LCEI values, district rankings or maps are published from this repository.

## What the archived notebook expects
File names and columns seen in `notebooks/lcei_original.ipynb` (Korean headers):
- `Seoul_house.csv`: rentals; columns include `자치구명`, `임대면적`, `보증금(만원)`, `임대료(만원)`, `건축년도`.
- `seoul_rent_coords_completed.csv`: rentals after geocoding, with `lat`, `lng`.
- `Seoul_convenience.csv` and `Seoul_subway.csv` (cp949): facility tables with `위도`, `경도`.

`lcei.py` instead takes English columns (`lat,lng,district,rent,deposit,area` and `lat,lng`). Rename `자치구명→district`, `임대료(만원)→rent`, `보증금(만원)→deposit`, `임대면적→area` before running.

## Sources
- **Rentals:** Seoul Open Data Plaza, "서울시 부동산 전월세가 정보" (dataset OA-21276), file `서울특별시_전월세가_2024.zip` (listed at 12.66 MB). License: check the dataset page. The file has addresses but no coordinates.
- **Geocoding:** Kakao Local API (address search). Needs your own REST API key, passed as the environment variable `KAKAO_REST_API_KEY`. Never commit the key.
- **Amenities (commercial districts) and subway stations:** the README names the data types, but the exact source files used originally are not recorded in this repository. Pick current official datasets (for example from Seoul Open Data Plaza or data.go.kr) and record the dataset name, version and download date here when you do.

## Notebook inconsistencies to resolve before re-running
- Normalization appears twice: to 10 points (cell 17) and to 100 points (cell 19), both with a 95th-percentile cap.
- Area filter differs by cell: `<= 28` m² in the preprocessing cells, `<= 33` m² in two exploratory cells.
- Amenity search uses H3 resolution 9 with `grid_disk(3)` (commented as about 800 m), an approximation of a distance radius. `lcei.py` uses exact BallTree radius queries.
- A rent-only fallback score (`(1/rent)*(1/p05_rent_scaler)`) exists besides the full index; it is not an accessibility index.
- The notebook's folium map plots individual rental coordinates. Do not publish such a map; aggregate by district instead.

## What was verified
`tests/test_lcei.py` uses synthetic random points only. It checks that BallTree band counts match a brute-force Haversine calculation, that invalid coordinates are rejected, that normalization stays within 0–100, and that the command-line run applies the filters and the ten-record district minimum without writing per-record output. Run: `python -m unittest discover -s tests`. It does not compare against the original H3 code (the `h3` package was not installed) and says nothing about real data.

## Not done
Real-data re-run, replication of historical results, district rankings, clustering results and Folium maps.
