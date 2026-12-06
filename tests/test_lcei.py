"""Code-correctness checks for lcei.py using SYNTHETIC data only.

These tests verify the implementation (distance bands, validation, CLI output).
They produce no empirical LCEI results and say nothing about real Seoul data.
Run from the repository root: python -m unittest discover -s tests
"""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import lcei  # noqa: E402


def haversine_m(lat1, lng1, lat2, lng2):
    lat1, lng1, lat2, lng2 = map(np.radians, (lat1, lng1, lat2, lng2))
    a = np.sin((lat2 - lat1) / 2) ** 2 + np.cos(lat1) * np.cos(lat2) * np.sin((lng2 - lng1) / 2) ** 2
    return 2 * 6371000.0 * np.arcsin(np.sqrt(a))


def synthetic_points(n, seed):
    rng = np.random.default_rng(seed)
    return pd.DataFrame({"lat": rng.uniform(37.45, 37.65, n), "lng": rng.uniform(126.80, 127.15, n)})


def brute_force_score(homes, places, radii, weights):
    scores = []
    for _, h in homes.iterrows():
        d = haversine_m(h.lat, h.lng, places.lat.to_numpy(), places.lng.to_numpy())
        edges = [0] + list(radii)
        total = 0.0
        for i, w in enumerate(weights):
            count = int(((d > edges[i]) & (d <= edges[i + 1])).sum()) if i else int((d <= edges[1]).sum())
            total += w * np.log1p(count)
        scores.append(total)
    return np.array(scores)


class AccessibilityTest(unittest.TestCase):
    def test_balltree_matches_bruteforce_haversine(self):
        homes, places = synthetic_points(60, 1), synthetic_points(1500, 2)
        for radii, weights in (([300, 500, 800], [2, 1, .5]),
                               ([300, 500, 800, 1000, 1500], [2, 1.5, 1, .5, .2])):
            fast = lcei.accessibility(homes, places, radii, weights)
            slow = brute_force_score(homes, places, radii, weights)
            np.testing.assert_allclose(fast, slow, rtol=1e-9, atol=1e-9)

    def test_empty_places_gives_zero(self):
        homes = synthetic_points(5, 3)
        empty = pd.DataFrame({"lat": [], "lng": []})
        self.assertTrue((lcei.accessibility(homes, empty, [300], [1]) == 0).all())

    def test_invalid_coordinates_rejected(self):
        for bad in (pd.DataFrame({"lat": [91.0], "lng": [127.0]}),
                    pd.DataFrame({"lat": [37.5], "lng": [200.0]}),
                    pd.DataFrame({"lat": [np.nan], "lng": [127.0]})):
            with self.assertRaises(ValueError):
                lcei.coordinates(bad)


class NormalizationTest(unittest.TestCase):
    def test_range_and_p95_cap(self):
        s = pd.Series(np.arange(1, 101, dtype=float))
        n = lcei.normalized(s)
        self.assertTrue(n.between(0, 100).all())
        self.assertAlmostEqual(n.iloc[0], 100 * 1 / s.quantile(.95))
        self.assertEqual(n.iloc[-1], 100)

    def test_all_zero_input(self):
        self.assertTrue((lcei.normalized(pd.Series([0., 0., 0.])) == 0).all())


class CliTest(unittest.TestCase):
    def test_end_to_end_synthetic(self):
        rng = np.random.default_rng(4)
        n = 105
        rentals = synthetic_points(n, 5)
        rentals["district"] = np.where(np.arange(n) < 100, "A", "B")  # B has < 10 rows
        rentals["rent"] = rng.integers(20, 60, n)
        rentals["deposit"] = rng.integers(500, 2001, n)
        rentals["area"] = rng.uniform(10, 28, n)
        # rows that the filters must drop
        rentals.loc[0, "deposit"] = 3000
        rentals.loc[1, "area"] = 40
        rentals.loc[2, "rent"] = 5
        rentals.loc[3, "deposit"] = 499
        rentals.loc[4, "area"] = 0
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            rentals.to_csv(t / "r.csv", index=False)
            synthetic_points(800, 6).to_csv(t / "a.csv", index=False)
            synthetic_points(60, 7).to_csv(t / "s.csv", index=False)
            subprocess.run([sys.executable, str(ROOT / "lcei.py"), str(t / "r.csv"), str(t / "a.csv"),
                            str(t / "s.csv"), str(t / "out")], check=True, cwd=t, capture_output=True)
            summary = pd.read_csv(t / "out" / "district_summary.csv", index_col=0)
            self.assertEqual(list(summary.index), ["A"])
            self.assertEqual(int(summary.loc["A", "size"]), 95)  # 100 - 5 filtered
            self.assertTrue((t / "out" / "district_lcei.png").exists())
            self.assertTrue((t / "out" / "lcei_distribution.png").exists())
            self.assertFalse(any(p.suffix == ".csv" and p.name != "district_summary.csv"
                                 for p in (t / "out").iterdir()))  # no per-record output


if __name__ == "__main__":
    unittest.main()
