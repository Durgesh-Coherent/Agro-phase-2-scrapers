"""Measure how much of our keyword list the Google AMP cache actually serves."""
import csv
import random
import re
import time

import requests

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")
H = {"User-Agent": UA, "Accept": "text/html,application/xhtml+xml,*/*;q=0.8",
     "Accept-Language": "en-US,en;q=0.9"}
AMP = "https://www-yellosa-co-za.cdn.ampproject.org/c/s/www.yellosa.co.za"

SAMPLE_SIZE = 40


def slugify(term):
    return re.sub(r'[^a-z0-9]+', '-', term.lower()).strip('-')


terms = []
with open("0. ALL ENTITIES - List 1 (Master).csv", encoding="utf-8-sig") as f:
    for row in csv.DictReader(f):
        t = row.get("Search Term", "").strip()
        if t:
            terms.append(t)

uniq = sorted(set(terms))
print(f"{len(terms)} rows, {len(uniq)} unique search terms")

random.seed(42)
sample = random.sample(uniq, min(SAMPLE_SIZE, len(uniq)))

session = requests.Session()
session.headers.update(H)

cached = 0
empty = 0
missing = 0
total_listings = 0

print(f"\nTesting {len(sample)} random keywords...\n")
print(f"{'keyword':34} {'slug':34} result")
print("-" * 90)

for term in sample:
    slug = slugify(term)
    try:
        r = session.get(f"{AMP}/companies/{slug}?amp=1", timeout=30)
        body = r.text
        if "<TITLE>Redirecting</TITLE>" in body:
            result = "not cached"
            missing += 1
        else:
            n = body.count("data-cmpid")
            if n:
                result = f"OK  {n} listings"
                cached += 1
                total_listings += n
            else:
                result = "cached, 0 listings"
                empty += 1
    except Exception as e:
        result = f"ERR {type(e).__name__}"
        missing += 1

    print(f"{term[:33]:34} {slug[:33]:34} {result}")
    time.sleep(0.4)

print("-" * 90)
n = len(sample)
print(f"usable (has listings) : {cached}/{n}  ({cached*100//n}%)")
print(f"cached but empty      : {empty}/{n}")
print(f"not cached            : {missing}/{n}")
if cached:
    print(f"avg listings per hit  : {total_listings/cached:.1f}")
    print(f"\nProjected over {len(uniq)} unique keywords:")
    print(f"  ~{len(uniq)*cached//n} keywords with results")
    print(f"  ~{int(len(uniq)*(cached/n)*(total_listings/cached))} company rows (before dedupe)")
