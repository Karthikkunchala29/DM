#!/usr/bin/env python3
from __future__ import annotations
import gzip, json, os, re
from typing import List, Dict, Any, Optional, Tuple
from collections import Counter

from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

DATA_PATH = os.getenv("DATA_PATH", "data/meta_Appliances.json.gz")

_tag_re = re.compile(r"<[^>]+>")
_ws_re  = re.compile(r"\s+")

def strip_html(s: str) -> str:
    if not s:
        return ""
    s = _tag_re.sub(" ", s)
    return _ws_re.sub(" ", s).strip()

def coerce_desc(desc) -> str:
    if desc is None:
        return ""
    if isinstance(desc, list):
        return " ".join(str(x) for x in desc if x is not None)
    return str(desc)

def first_image(obj: Dict[str, Any]) -> Optional[str]:
    for key in ("imageURLHighRes", "images"):
        v = obj.get(key)
        if isinstance(v, list) and v:
            return str(v[0])
    for key in ("imageURL", "imUrl", "image"):
        v = obj.get(key)
        if isinstance(v, str) and v.strip():
            return v
    return None

def to_float(x):
    try:
        return float(x)
    except Exception:
        return None

class Product(BaseModel):
    asin: str
    title: Optional[str] = None
    description: Optional[str] = None
    brand: Optional[str] = None
    price: Optional[float] = None
    image: Optional[str] = None

class ProductsResponse(BaseModel):
    total: int
    items: List[Product]
    topBrands: List[str]

class Store:
    def __init__(self, path: str):
        self.path = path
        self.items: List[Product] = []
        self.brand_counts: List[Tuple[str, int]] = []

    def load(self, limit: Optional[int] = None) -> int:
        items: List[Product] = []
        n = 0
        with gzip.open(self.path, "rt", encoding="utf-8", errors="ignore") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    obj = json.loads(line)
                except json.JSONDecodeError:
                    continue
                asin = obj.get("asin") or obj.get("ASIN")
                title = (obj.get("title") or "").strip()
                desc  = strip_html(coerce_desc(obj.get("description")))
                if not asin or not (title or desc):
                    continue
                brand = (obj.get("brand") or obj.get("manufacturer") or "").strip() or None
                price = to_float(obj.get("price"))
                image = first_image(obj)
                items.append(Product(
                    asin=asin, title=title or None, description=desc or None,
                    brand=brand, price=price, image=image
                ))
                n += 1
                if limit is not None and n >= limit:
                    break
        self.items = items
        c = Counter([it.brand or "(Unknown)" for it in items])
        self.brand_counts = sorted(c.items(), key=lambda x: x[1], reverse=True)
        return len(items)

    def filter(self, q: str, brand: str,
               price_min: Optional[float], price_max: Optional[float]) -> List[Product]:
        if not q and not brand and price_min is None and price_max is None:
            return self.items
        ql = q.lower() if q else ""
        out: List[Product] = []
        for it in self.items:
            ok = True
            if ql:
                txt_t = (it.title or "").lower()
                txt_d = (it.description or "").lower()
                ok = ql in txt_t or ql in txt_d
            if ok and brand:
                ok = (it.brand == brand)
            if ok and (price_min is not None or price_max is not None):
                if it.price is None:
                    ok = False
                else:
                    if price_min is not None and it.price < price_min: ok = False
                    if price_max is not None and it.price > price_max: ok = False
            if ok:
                out.append(it)
        return out
    # --- replace your existing first_image with this ---
    def _sanitize_url(u: str) -> Optional[str]:
        if not u:
            return None
        u = u.strip()
        if u.startswith("//"):            # protocol-relative → force https
            u = "https:" + u
        if u.startswith("http://"):       # avoid mixed-content later
            u = "https://" + u[len("http://"):]
        if not (u.startswith("https://") or u.startswith("http://")):
            return None
        return u

    def first_image(obj: Dict[str, Any]) -> Optional[str]:
        # gather candidates from common keys
        candidates: list[str] = []
        for key in ("imageURLHighRes", "images", "imageURLs", "imageUrlList"):
            v = obj.get(key)
            if isinstance(v, list):
                for it in v:
                    if isinstance(it, str):
                        candidates.append(it)
        for key in ("imageURL", "imUrl", "image"):
            v = obj.get(key)
            if isinstance(v, str):
                candidates.append(v)

        # return first sanitized URL
        for url in candidates:
            su = _sanitize_url(url)
            if su:
                return su
        return None


store = Store(DATA_PATH)
try:
    store.load()
except FileNotFoundError:
    pass

app = FastAPI(title="Appliances Backend", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
def health():
    return {"ok": True, "count": len(store.items), "path": DATA_PATH}

@app.post("/reload")
def reload(limit: Optional[int] = None):
    n = store.load(limit=limit)
    return {"reloaded": n}

@app.get("/products", response_model=ProductsResponse)
def get_products(
    q: str = "",
    brand: str = "",
    price_min: Optional[float] = None,
    price_max: Optional[float] = None,
    offset: int = 0,
    limit: int = 24,
):
    filtered = store.filter(q, brand, price_min, price_max)
    slice_ = filtered[offset: offset + limit]
    top_brands = [b for b, _ in store.brand_counts[:50]]
    return ProductsResponse(total=len(filtered), items=slice_, topBrands=top_brands)

@app.get("/products/{asin}", response_model=Product)
def get_product(asin: str):
    for it in store.items:
        if it.asin == asin:
            return it
    return Product(asin=asin)
