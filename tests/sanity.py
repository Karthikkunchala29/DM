from src.text.normalize import normalize
from src.text.shingles import char_shingles
from src.sim.minhash import MinHasher
from src.sim.lsh import LSHIndex

s1 = normalize("Hamilton Beach Toaster Oven, 2-Slice")
s2 = normalize("Black+Decker Toaster Oven (2 Slice)")
k=5
a = char_shingles(s1, k)
b = char_shingles(s2, k)

mh = MinHasher(num_perm=50, seed=42)
sig_a = mh.signature(a)
sig_b = mh.signature(b)

lsh = LSHIndex(bands=10, rows=5)  # 10*5=50
lsh.add(0, sig_a)
lsh.add(1, sig_b)
print("Candidates for a:", lsh.query(sig_a))
print("Candidates for b:", lsh.query(sig_b))
print("OK")
