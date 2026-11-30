"""Build an eBay upload CSV from item.json files.

Usage: python3 build_batch.py <template.csv> <out.csv> SKU [SKU ...]

Copies the template byte-for-byte (info lines + header unchanged) and appends one row per item.
"""
import csv, io, json, sys
from pathlib import Path

ROOT = Path(__file__).parent
template, out, skus = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3:]
cfg = json.loads((ROOT / "config.json").read_text())

raw = template.read_bytes()
text = raw.decode("utf-8-sig")
nl = "\r\n" if "\r\n" in text else ("\r" if "\r" in text else "\n")
rows = list(csv.reader(io.StringIO(text, newline="")))
header = next(r for r in rows if r and r[0].startswith("*Action"))

def col(name):
    for i, h in enumerate(header):
        if h.lstrip("*") == name:
            return i
    raise KeyError(name)

buf = io.StringIO()
w = csv.writer(buf, lineterminator=nl)
for sku in skus:
    item = json.loads((ROOT / "items" / sku / "item.json").read_text())
    r = [""] * len(header)
    def put(name, val):
        r[col(name)] = "" if val is None else str(val)
    put(header[0].lstrip("*"), "Add")
    put("CustomLabel", item["sku"])
    put("Category", item["categoryId"])
    put("Title", item["title"])
    put("ConditionID", item["conditionId"])
    for k, v in item["specifics"].items():
        put("C:" + k, v["value"])
    put("PicURL", "|".join(item["photos"]))
    put("Description", item["description"])
    put("Format", cfg["defaults"]["format"])
    put("Duration", cfg["defaults"]["duration"])
    put("StartPrice", f'{item["price"]:.2f}')
    if cfg["defaults"]["bestOffer"]:
        put("BestOfferEnabled", 1)
        put("BestOfferAutoAcceptPrice", f'{item["bestOffer"]["autoAccept"]:.2f}')
        put("MinimumBestOfferPrice", f'{item["bestOffer"]["minimum"]:.2f}')
    put("Quantity", cfg["defaults"]["quantity"])
    put("Location", cfg["location"])
    # Required columns; the business policies below set the real values.
    put("DispatchTimeMax", 2)
    put("ReturnsAcceptedOption", "ReturnsNotAccepted")
    put("ShippingProfileName", cfg["policies"]["shipping"])
    put("ReturnProfileName", cfg["policies"]["return"])
    put("PaymentProfileName", cfg["policies"]["payment"])
    assert len(item["title"]) <= 80, item["title"]
    w.writerow(r)

body = raw if raw.endswith(nl.encode()) else raw + nl.encode()
out.parent.mkdir(parents=True, exist_ok=True)
out.write_bytes(body + buf.getvalue().encode("utf-8"))
print(f"wrote {out} with {len(skus)} item(s)")
