"""Can we see the site's own keyword/category index via the AMP cache?"""
import requests

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")
H = {"User-Agent": UA, "Accept": "text/html,application/xhtml+xml,*/*;q=0.8",
     "Accept-Language": "en-US,en;q=0.9"}
AMP = "https://www-yellosa-co-za.cdn.ampproject.org/c/s/www.yellosa.co.za"

PATHS = [
    "/browse-business-keywords",
    "/browse-business-directory",
    "/browse-business-cities",
    "/category/agriculture",
    "/category/farming",
    "/category/agricultural-services",
    "/category/wholesale-traders",
    "/companies/fertilizer",
    "/companies/agriculture",
    "/companies/farming",
    "/companies/agricultural-equipment",
    "/companies/livestock",
    "/companies/poultry",
    "/companies/grain",
    "/companies/maize",
    "/companies/compost",
    "/companies/pesticides",
    "/companies/greenhouse",
]

s = requests.Session()
s.headers.update(H)

print(f"{'path':40} {'size':>8}  result")
print("-" * 78)
for p in PATHS:
    try:
        r = s.get(f"{AMP}{p}?amp=1", timeout=30)
        b = r.text
        if "<TITLE>Redirecting</TITLE>" in b:
            res = "not cached"
        else:
            listings = b.count("data-cmpid")
            kw_links = b.count("/companies/")
            cat_links = b.count("/category/")
            res = f"CACHED  listings={listings} kw_links={kw_links} cat_links={cat_links}"
        print(f"{p:40} {len(b):>8}  {res}")
    except Exception as e:
        print(f"{p:40} {'ERR':>8}  {type(e).__name__}")
