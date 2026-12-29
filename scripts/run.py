import sys, pathlib, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
r = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(r / "scripts"))
import common
common.build(r, ['national','trusts'],['national_month','trust_month'])
d=pd.read_csv(r/"data/clean/national_month.csv",parse_dates=["month"]); d.plot(x="month",y=["pct_within_4h","pct_within_4h_type1"],figsize=(11,5),title="A&E: % seen within 4 hours"); out="trend.png"
plt.tight_layout(); plt.savefig(r / "images" / out, dpi=140)
