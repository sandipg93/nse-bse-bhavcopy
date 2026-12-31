import os
from datetime import datetime, timedelta, timezone
import requests

IST = timezone(timedelta(hours=5, minutes=30))
now_ist = datetime.now(IST)
os.makedirs("data", exist_ok=True)

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "*/*",
}

nse_host = "nsearchives" + "." + "nseindia" + "." + "com"
bse_host = "www" + "." + "bseindia" + "." + "com"

session = requests.Session()
session.headers.update(headers)
try:
    session.get("https://nseindia.com", timeout=15)
except Exception:
    pass

# Fetch last 14 calendar days (~10 trading days) to ensure B2:J2 + A3 always have data
for i in range(14):
    dt = now_ist - timedelta(days=i)
    if dt.weekday() >= 5:
        continue

    ddmmyyyy = dt.strftime("%d%m%Y")
    ddmm = dt.strftime("%d%m")
    yyyy = dt.strftime("%Y")

    # 1. NSE Full Bhavcopy CSV (Contains Delivery Qty + Close Price)
    nse_name = f"sec_bhavdata_full_{ddmmyyyy}.csv"
    nse_path = os.path.join("data", nse_name)
    if not os.path.exists(nse_path):
        nse_url = f"https://{nse_host}/products/content/{nse_name}"
        try:
            r = session.get(nse_url, timeout=20)
            if r.status_code == 200 and len(r.content) > 500:
                with open(nse_path, "wb") as f:
                    f.write(r.content)
                print(f"Downloaded {nse_name}")
        except Exception as e:
            print(f"NSE error {nse_name}: {e}")

    # 2. BSE Gross Deliverable ZIP
    bse_name = f"SCBSEALL{ddmm}.zip"
    bse_path = os.path.join("data", bse_name)
    if not os.path.exists(bse_path):
        bse_url = f"https://{bse_host}/BSEDATA/gross/{yyyy}/{bse_name}"
        try:
            r = requests.get(bse_url, headers={**headers, "Referer": f"https://{bse_host}/"}, timeout=20)
            if r.status_code == 200 and len(r.content) > 200:
                with open(bse_path, "wb") as f:
                    f.write(r.content)
                print(f"Downloaded {bse_name}")
        except Exception as e:
            print(f"BSE error {bse_name}: {e}")
