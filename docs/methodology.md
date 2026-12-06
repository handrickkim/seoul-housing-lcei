# Historical methodology and reconstructed follow-up
The archived notebook contains multiple experimental variants, not a single consistent pipeline. Amenities use exclusive distance bands up to 300, 500 and 800 m (weights 2, 1, 0.5). Subway bands end at 300, 500, 800, 1000 and 1500 m (weights 2, 1.5, 1, 0.5, 0.2). Each band contributes weight × log(1 + count). The original used H3 candidate search and Haversine distance. The follow-up uses BallTree radius queries to cover all qualifying points without relying on a fixed H3 ring approximation.

The historical notebook includes 95th percentile normalization, a 60/40 weighted living value score divided by rent/max rent, and a separate rent-only fallback. The latter is not a full accessibility index. The follow-up explicitly combines the 100-point normalization with the 60/40 weights and ratio formula. This design choice is not a claim about the exact historical final index.

Run: python lcei.py rentals.csv amenities.csv subway.csv output
Install: pip install -r requirements.txt
CSV columns: rentals lat,lng,district,rent,deposit,area; facilities lat,lng. Rent and deposit in units of KRW 10,000; area m². Coordinates must be geocoded already. The script generates district summaries (minimum ten records) and plots. Original CSVs and historical results are missing; no empirical replication or district rankings are claimed.
