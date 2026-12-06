"""Reconstructed follow-up, not the original experiment.
Inputs: geocoded rentals (lat,lng,district,rent,deposit,area),
amenities and subway CSVs (lat,lng). Rent/deposit in KRW 10,000.
"""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.neighbors import BallTree

def coordinates(df):
    xy = df[["lat", "lng"]].to_numpy(dtype=float)
    if not np.isfinite(xy).all() or (abs(xy[:,0])>90).any() or (abs(xy[:,1])>180).any():
        raise ValueError("Invalid coordinates")
    return np.radians(xy)

def accessibility(homes, places, radii, weights):
    q = coordinates(homes)
    p = coordinates(places)
    if not len(p):
        return np.zeros(len(q))
    tree = BallTree(p, metric="haversine")
    cumulative = np.column_stack([tree.query_radius(q, r=r/6371000, count_only=True) for r in radii])
    bands = np.diff(cumulative, axis=1, prepend=0)
    return np.log1p(bands) @ np.asarray(weights)

def normalized(s):
    p95 = s.quantile(.95)
    return (100*s/p95).clip(0,100) if p95>0 else s*0

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("rentals","amenities","subway","output"):
        parser.add_argument(name)
    a = parser.parse_args()
    d = pd.read_csv(a.rentals)
    d = d.dropna(subset=["lat","lng","district","rent","deposit","area"])
    d = d[d.deposit.between(500,2000) & (d.rent>=10) & d.area.between(0,28,inclusive="right")].copy()
    if d.empty or not np.isfinite(d[["rent","deposit","area"]].to_numpy()).all():
        raise ValueError("No valid rental records or nonfinite input")
    d["amenity"] = accessibility(d,pd.read_csv(a.amenities),[300,500,800],[2,1,.5])
    d["subway"] = accessibility(d,pd.read_csv(a.subway),[300,500,800,1000,1500],[2,1.5,1,.5,.2])
    d["lvs"] = .6*normalized(d.amenity)+.4*normalized(d.subway)
    d["lcei"] = d.lvs/(d.rent/d.rent.max())
    out = Path(a.output); out.mkdir(parents=True,exist_ok=True)
    summary = d.groupby("district").lcei.agg(["size","mean","median"]).query("size >= 10").sort_values("mean",ascending=False)
    summary.to_csv(out/"district_summary.csv")
    # Do not publish precise rental coordinates or individual records.
    import matplotlib.pyplot as plt
    if len(summary):
        ax=summary["mean"].sort_values().plot.barh(title="Mean LCEI by district (n >= 10)")
        ax.set_xlabel("Relative accessibility / rent index")
        ax.figure.tight_layout(); ax.figure.savefig(out/"district_lcei.png",dpi=160)
        plt.close(ax.figure)
    plt.hist(d.lcei,bins=30); plt.xlabel("LCEI"); plt.ylabel("Count")
    plt.tight_layout(); plt.savefig(out/"lcei_distribution.png",dpi=160); plt.close()

if __name__ == "__main__":
    main()
