# bioalgo-pattern-matching

Implementations and benchmarks of five exact pattern matching algorithms on DNA sequences, written in Python.

Built for the *Bio-Algorithmique* course — M1 Bio-Informatique, USTHB (2025–2026).

---

## Algorithms

| Algorithm | Type | Search complexity |
|---|---|---|
| Naïf (Brute Force) | Single pattern | O(n·m) |
| Boyer-Moore | Single pattern | O(n/m) avg, O(n·m) worst |
| Aho-Corasick | Multi-pattern | O(n + Σmᵢ + k) |
| Commentz-Walter | Multi-pattern | O(n·wmax) worst |
| Wu-Manber | Multi-pattern | O(B·n/m) avg |

---

## Project Structure

```
bioalgo-pattern-matching/
├── algorithms.py          # All five algorithm implementations
├── generate_curves.py     # Benchmark script — generates performance plots
└── README.md
```

---

## Usage

### Requirements

```bash
pip install matplotlib numpy
```

### Run the benchmarks

```bash
python3 generate_curves.py
```

This generates `courbes_performances.png` and `courbes_performances.pdf` with 6 comparison plots:

1. Boyer-Moore vs Naïf — varying text size (average case)
2. Boyer-Moore vs Naïf — varying pattern size
3. Boyer-Moore vs Naïf — worst case (T = Aⁿ⁻¹B, M = Aᵐ⁻¹B)
4. Aho-Corasick vs Commentz-Walter vs Wu-Manber — varying text size
5. Aho-Corasick vs Commentz-Walter vs Wu-Manber — varying pattern count
6. Comparison ratio CW/AC and WM/AC

### Use the algorithms directly

```python
from algorithms import naive_search, boyer_moore_search
from algorithms import AhoCorasick, commentz_walter_search, wu_manber_search

# Single pattern
positions, comparisons = naive_search("CAGTAACCGTA", "GTA")
positions, comparisons = boyer_moore_search("CAGTAACCGTA", "GTA")

# Multi-pattern
patterns = ["GTA", "AGT", "AAC"]
ac = AhoCorasick(patterns)
results, comparisons = ac.search("CAGTAACCGTA")

results, comparisons = commentz_walter_search("CAGTAACCGTA", patterns)
results, comparisons = wu_manber_search("CAGTAACCGTA", patterns, B=2)
```

All functions return `(occurrences, nb_comparisons)`. Pass `verbose=True` for step-by-step output.

---

## Benchmark Results (sample)

**Naïf vs Boyer-Moore** (m = 4, random DNA text):

| n | Naïf (cmp) | BM (cmp) |
|---|---|---|
| 100 | 129 | 70 |
| 800 | 1 029 | 597 |
| 3 200 | 4 223 | 2 240 |

**Multi-pattern** (k = 3 motifs, random DNA text):

| n | Aho-Corasick | Commentz-Walter | Wu-Manber |
|---|---|---|---|
| 100 | 100 | 392 | 14 |
| 800 | 800 | 3 205 | 122 |
| 1 600 | 1 600 | 6 392 | 258 |

---

## References

- Boyer, Moore. *A fast string searching algorithm*. CACM, 1977.
- Aho, Corasick. *Efficient string matching*. CACM, 1975.
- Commentz-Walter. *A string matching algorithm fast on the average*. ICALP, 1979.
- Wu, Manber. *A fast algorithm for multi-pattern searching*. TR-94-17, U. of Arizona, 1994.
