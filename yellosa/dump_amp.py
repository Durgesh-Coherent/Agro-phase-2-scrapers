import requests

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")
H = {"User-Agent": UA, "Accept": "text/html,application/xhtml+xml,*/*;q=0.8",
     "Accept-Language": "en-US,en;q=0.9"}

AMP = "https://www-yellosa-co-za.cdn.ampproject.org/c/s/www.yellosa.co.za"

pages = {
    "amp_search.html": f"{AMP}/companies/seeds?amp=1",
    "amp_search_p2.html": f"{AMP}/companies/seeds/2?amp=1",
    "amp_profile.html": f"{AMP}/company/966406/neesay-mercantile?amp=1",
}

for fname, url in pages.items():
    r = requests.get(url, headers=H, timeout=30)
    with open(fname, "w", encoding="utf-8") as f:
        f.write(r.text)
    print(f"{fname:22} {r.status_code}  len={len(r.text)}")
