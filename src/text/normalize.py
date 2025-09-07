"""
Simple text normalization for char-shingling.
We keep spaces but remove control chars and collapse whitespace.
"""
import unicodedata, re

_ws_re = re.compile(r"\s+")

def normalize(s: str) -> str:
    if not s:
        return ""
    s = unicodedata.normalize("NFKC", s)
    # lower
    s = s.lower()
    # strip control chars
    s = "".join(ch for ch in s if ch.isprintable())
    # collapse whitespace
    s = _ws_re.sub(" ", s).strip()
    return s
