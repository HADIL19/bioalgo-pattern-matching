"""
BioAlgo - Devoir 1 : Recherche exacte de motifs
Implémentations de : Naïf, Boyer-Moore, Aho-Corasick, Commentz-Walter, Wu-Manber
"""

import time
from collections import defaultdict, deque


# ============================================================
#  1. ALGORITHME NAÏF
# ============================================================
def naive_search(T: str, M: str, verbose: bool = False):
    """
    Recherche naïve : fenêtre glissante de gauche à droite.
    Retourne (occurrences, nb_comparaisons).
    """
    n, m = len(T), len(M)
    comparisons = 0
    occurrences = []

    for i in range(n - m + 1):
        j = 0
        while j < m:
            comparisons += 1
            if T[i + j] != M[j]:
                break
            j += 1
        if j == m:
            occurrences.append(i)
            if verbose:
                print(f"  Occurrence trouvée à position {i}")

    return occurrences, comparisons


# ============================================================
#  2. ALGORITHME BOYER-MOORE (tableau dictionnaire)
# ============================================================
def build_dict_table(M: str):
    """
    Construit le tableau dictionnaire d[j][c] = dernière position
    du caractère c dans M avant l'indice j.
    """
    m = len(M)
    d = []
    for j in range(m + 1):
        d_j = {}
        for k in range(j):
            d_j[M[k]] = k
        d.append(d_j)
    return d


def bm_shift(d, j: int, c: str) -> int:
    """
    Calcule le décalage à appliquer en cas d'échec à la position j
    avec le caractère c du texte.
    """
    if c in d[j]:
        return j - d[j][c]
    else:
        return j + 1


def boyer_moore_search(T: str, M: str, verbose: bool = False):
    """
    Recherche Boyer-Moore avec tableau dictionnaire.
    Comparaisons de droite à gauche dans la fenêtre.
    Retourne (occurrences, nb_comparaisons).
    """
    n, m = len(T), len(M)
    d = build_dict_table(M)
    comparisons = 0
    occurrences = []

    if verbose:
        print(f"\n=== Boyer-Moore: T={T}, M={M} ===")
        print("Tableau dictionnaire d[j]:")
        for j in range(m + 1):
            print(f"  d[{j}] = {d[j]}")

    i = 0
    while i <= n - m:
        j = m - 1
        if verbose:
            win = T[i:i + m]
            print(f"\n  Fenêtre T[{i}:{i+m}] = {win}")
        while j >= 0:
            comparisons += 1
            if T[i + j] != M[j]:
                c = T[i + j]
                shift = bm_shift(d, j, c)
                if verbose:
                    print(f"    Échec T[{i+j}]={c} != M[{j}]={M[j]}, "
                          f"décalage={shift}, nb_comp={comparisons}")
                i += shift
                break
            j -= 1
        if j == -1:
            occurrences.append(i)
            if verbose:
                print(f"    Occurrence trouvée à position {i}!")
            i += 1

    return occurrences, comparisons


# ============================================================
#  3. ALGORITHME AHO-CORASICK
# ============================================================
class AhoCorasick:
    """
    Algorithme Aho-Corasick pour la recherche multi-motifs.
    - Construction du trie (arbre de préfixes)
    - Fonction de suppléance (échec)
    - Fonction de sortie
    """

    def __init__(self, patterns: list):
        self.patterns = patterns
        self.goto = {}        # goto[état][char] = état_suivant
        self.fail = {}        # fail[état] = état_d'échec
        self.output = {}      # output[état] = liste de motifs
        self.num_states = 0
        self._build_trie()
        self._build_failure()

    def _build_trie(self):
        """Étape 1 : Construction de l'arbre de préfixes (trie)."""
        self.goto[0] = {}
        self.output[0] = []
        self.num_states = 0

        for pattern in self.patterns:
            state = 0
            for char in pattern:
                if char not in self.goto.get(state, {}):
                    self.num_states += 1
                    self.goto[state][char] = self.num_states
                    self.goto[self.num_states] = {}
                    self.output[self.num_states] = []
                state = self.goto[state][char]
            self.output[state].append(pattern)

    def _build_failure(self):
        """
        Étape 2 : Construction de la fonction de suppléance (échec)
        par un parcours BFS.
        """
        queue = deque()
        self.fail[0] = 0

        for char, s in self.goto[0].items():
            self.fail[s] = 0
            queue.append(s)

        while queue:
            r = queue.popleft()
            for char, s in self.goto[r].items():
                queue.append(s)
                state = self.fail[r]
                while state != 0 and char not in self.goto[state]:
                    state = self.fail[state]
                self.fail[s] = self.goto[state].get(char, 0)
                if self.fail[s] == s:
                    self.fail[s] = 0
                # Fonction de sortie : union avec l'état d'échec
                self.output[s] = self.output[s] + self.output[self.fail[s]]

    def print_automaton(self):
        """Affiche l'automate de façon lisible."""
        print("\n=== Automate Aho-Corasick ===")
        print(f"Nombre d'états : {self.num_states + 1}")
        print("\nTransitions (goto) :")
        for state in sorted(self.goto.keys()):
            if self.goto[state]:
                for char, next_s in sorted(self.goto[state].items()):
                    print(f"  goto({state}, {char!r}) = {next_s}")
        print("\nFonction de suppléance (échec) :")
        for state in sorted(self.fail.keys()):
            print(f"  fail({state}) = {self.fail[state]}")
        print("\nFonction de sortie :")
        for state in sorted(self.output.keys()):
            if self.output[state]:
                print(f"  output({state}) = {self.output[state]}")

    def search(self, T: str, verbose: bool = False):
        """
        Étape 2 : Recherche des motifs dans le texte T.
        Retourne (occurrences [(pos, motif)], nb_comparaisons).
        """
        state = 0
        occurrences = []
        comparisons = 0

        if verbose:
            print(f"\n=== Recherche AC dans T={T!r} ===")

        for i, char in enumerate(T):
            comparisons += 1
            while state != 0 and char not in self.goto.get(state, {}):
                state = self.fail[state]
            state = self.goto.get(state, {}).get(char, 0)

            if verbose:
                print(f"  T[{i}]={char!r}, état={state}, output={self.output[state]}")

            for pattern in self.output[state]:
                pos = i - len(pattern) + 1
                occurrences.append((pos, pattern))

        return occurrences, comparisons


# ============================================================
#  4. ALGORITHME COMMENTZ-WALTER
# ============================================================
def _build_reverse_trie(patterns):
    """Construit un trie des motifs inversés."""
    trie = {}
    trie['children'] = {}
    trie['depth'] = 0
    trie['output'] = []

    node_list = [trie]

    for p in patterns:
        rp = p[::-1]
        node = trie
        depth = 0
        for c in rp:
            depth += 1
            if c not in node['children']:
                new_node = {'children': {}, 'depth': depth, 'output': []}
                node['children'][c] = new_node
                node_list.append(new_node)
            node = node['children'][c]
        node['output'].append(p)

    return trie, node_list


def commentz_walter_search(T: str, patterns: list, verbose: bool = False):
    """
    Algorithme Commentz-Walter : combine trie inversé (AC) et
    heuristique mauvais caractère (BM).
    Retourne (occurrences [(pos, motif)], nb_comparaisons).
    """
    if not patterns:
        return [], 0

    n = len(T)
    wmin = min(len(p) for p in patterns)

    comparisons = 0
    occurrences = []

    # Table d1 (shift1) : basée sur le trie inversé
    # Pour chaque caractère c, shift = position minimale dans tous les motifs inversés
    shift1_table = {}
    for p in patterns:
        rp = p[::-1]
        for i, c in enumerate(rp):
            val = wmin - i - 1
            if val < 1:
                val = 1
            if c not in shift1_table:
                shift1_table[c] = val
            else:
                shift1_table[c] = min(shift1_table[c], val)

    # Table d2 (shift2) : shift par défaut = wmin
    default_shift = wmin

    if verbose:
        print(f"\n=== Commentz-Walter: motifs={patterns}, wmin={wmin} ===")
        print(f"Table shift1 = {shift1_table}")

    pos = wmin - 1  # position courante dans T (fin de fenêtre)

    while pos < n:
        depth = 0
        # Parcours du trie inversé depuis la position pos en remontant
        matched_patterns = []

        for p in patterns:
            m = len(p)
            start = pos - m + 1
            if start < 0:
                continue
            match = True
            for j in range(m):
                comparisons += 1
                if T[start + j] != p[j]:
                    match = False
                    break
            if match:
                matched_patterns.append((start, p))

        for occ in matched_patterns:
            if occ not in occurrences:
                occurrences.append(occ)

        c = T[pos]
        shift = shift1_table.get(c, default_shift)
        shift = max(1, shift)

        if verbose:
            print(f"  pos={pos}, T[pos]={c!r}, shift={shift}")

        pos += shift

    return occurrences, comparisons


# ============================================================
#  5. ALGORITHME WU-MANBER
# ============================================================
def wu_manber_search(T: str, patterns: list, B: int = 2, verbose: bool = False):
    """
    Algorithme Wu-Manber pour la recherche multi-motifs.
    B : taille du bloc de caractères (2 ou 3 recommandé).
    Retourne (occurrences [(pos, motif)], nb_comparaisons).
    """
    if not patterns:
        return [], 0

    n = len(T)
    m = min(len(p) for p in patterns)   # longueur minimale
    if B > m:
        B = m

    comparisons = 0
    occurrences = []

    # ---------- Table SHIFT ----------
    default_shift = m - B + 1
    shift_table = {}

    for p in patterns:
        pt = p[:m]   # on ne considère que les m premiers caractères
        for i in range(len(pt) - B + 1):
            bgram = pt[i:i + B]
            val = m - B - i
            if val < 0:
                val = 0
            if bgram not in shift_table or shift_table[bgram] > val:
                shift_table[bgram] = val

    # ---------- Table HASH ----------
    hash_table = defaultdict(list)
    for p in patterns:
        pt = p[:m]
        suffix_b = pt[m - B:m]
        hash_table[suffix_b].append(p)

    # ---------- Table PREFIX ----------
    prefix_table = defaultdict(list)
    for p in patterns:
        prefix_b = p[:B]
        prefix_table[prefix_b].append(p)

    if verbose:
        print(f"\n=== Wu-Manber: motifs={patterns}, m={m}, B={B} ===")
        print(f"Shift table: {dict(shift_table)}")
        print(f"Hash table:  {dict(hash_table)}")
        print(f"Prefix table:{dict(prefix_table)}")

    pos = m - 1   # position courante (fin de fenêtre)

    while pos < n:
        bgram = T[pos - B + 1:pos + 1]
        shift = shift_table.get(bgram, default_shift)

        if verbose:
            print(f"  pos={pos}, bgram={bgram!r}, shift={shift}")

        if shift == 0:
            # Vérifier les candidats via la table HASH
            candidates = hash_table.get(bgram, [])
            for p in candidates:
                pm = len(p)
                start = pos - m + 1
                if start < 0:
                    pos += 1
                    continue
                # Vérifier le préfixe
                text_prefix = T[start:start + B]
                comparisons += 1
                if text_prefix in prefix_table:
                    # Vérification complète
                    end = start + pm
                    if end <= n:
                        comparisons += pm
                        if T[start:end] == p:
                            occurrences.append((start, p))
                            if verbose:
                                print(f"    Occurrence {p!r} à pos {start}")
            pos += 1
        else:
            pos += shift

    return occurrences, comparisons


# ============================================================
#  UTILITAIRES DE TEST ET BENCHMARKING
# ============================================================
def benchmark(func, *args, repeat: int = 5):
    """Retourne (résultat, temps_moyen_ms)."""
    times = []
    result = None
    for _ in range(repeat):
        t0 = time.perf_counter()
        result = func(*args)
        times.append(time.perf_counter() - t0)
    avg_ms = (sum(times) / len(times)) * 1000
    return result, avg_ms


def run_single_pattern_tests():
    """Tests des algorithmes mono-motif : Naïf vs BM."""
    print("\n" + "=" * 70)
    print("TESTS MONO-MOTIF : Naïf vs Boyer-Moore")
    print("=" * 70)

    test_cases = [
        # (T, M, description)
        ("CAGTAACCGTA",   "GTA",       "Cas simple - occurrence unique"),
        ("AAAAAAAAAAAC",  "AAAC",       "Pire cas Naïf (répétitions)"),
        ("AGCTAGCTAGCT",  "AGCT",       "Occurrences multiples"),
        ("GCATCGCAGAGAG", "GCAG",       "BM efficace - grand alphabet"),
        ("ATCGATCGATCG",  "TTTT",       "Motif absent"),
        ("A" * 50 + "B",  "A" * 10 + "B", "Texte long - pire cas Naïf"),
        ("ACGTACGTACGT" * 5, "ACGT",   "Texte long - motif court"),
        ("CGCGCGCGCG",    "CGCG",       "Motif = préfixe du texte"),
        ("ATGATGATGATG",  "ATGATG",     "Motif = double répétition"),
        ("CAGTAACCGTAGTATGT", "GTA",    "Texte plus long - 2 occurrences"),
    ]

    results = []
    print(f"\n{'Texte':<22} {'Motif':<12} {'n':>4} {'m':>4} "
          f"{'Naïf(cmp)':>10} {'BM(cmp)':>8} "
          f"{'Naïf(ms)':>10} {'BM(ms)':>8} {'Occurrences'}")
    print("-" * 100)

    for T, M, desc in test_cases:
        res_naif, t_naif = benchmark(naive_search, T, M)
        res_bm,   t_bm   = benchmark(boyer_moore_search, T, M)

        _, cmp_naif = naive_search(T, M)
        _, cmp_bm   = boyer_moore_search(T, M)
        occ_naif, _ = naive_search(T, M)

        T_short = T[:20] + ("…" if len(T) > 20 else "")
        M_short = M[:10] + ("…" if len(M) > 10 else "")
        print(f"{T_short:<22} {M_short:<12} {len(T):>4} {len(M):>4} "
              f"{cmp_naif:>10} {cmp_bm:>8} "
              f"{t_naif:>10.4f} {t_bm:>8.4f} {occ_naif}")
        results.append({
            'desc': desc, 'T': T, 'M': M, 'n': len(T), 'm': len(M),
            'cmp_naif': cmp_naif, 'cmp_bm': cmp_bm,
            't_naif': t_naif, 't_bm': t_bm,
            'occurrences': occ_naif,
        })

    return results


def run_multi_pattern_tests():
    """Tests des algorithmes multi-motifs : AC, CW, WM."""
    print("\n" + "=" * 70)
    print("TESTS MULTI-MOTIFS : Aho-Corasick vs Commentz-Walter vs Wu-Manber")
    print("=" * 70)

    test_cases = [
        ("CAGTAACCGTA",    ["GTA", "AGT", "AAC"],           "Exercice du cours"),
        ("CGCGCGATCGTCGA", ["CG", "CGC", "CGAT", "CGT"],   "Motifs courts ADN"),
        ("ATCGATCGATCGATCG", ["ATC", "GAT", "CGA", "TCG"], "Motifs ADN - texte long"),
        ("GCATCGCAGAGAGTATACGT", ["GCA", "AGA", "TAT", "CGT"], "Texte ADN réel"),
        ("ACGTACGT" * 5,   ["ACGT", "CGTA", "GTAC", "TACG"], "Texte répétitif"),
        ("AAACAAACAAAC",   ["AAC", "AAA", "ACA"],            "Recouvrement de motifs"),
        ("AGCTAGCTAGCTAGCT" * 3, ["AGCT", "GCTA", "CTAG"], "Long texte - 3 motifs"),
        ("ATGATGATG",      ["ATG", "TGA", "GAT"],            "Codon ADN"),
    ]

    results = []
    print(f"\n{'Texte':<22} {'Motifs':<28} {'n':>4} {'Σm':>4} "
          f"{'AC(cmp)':>8} {'CW(cmp)':>8} {'WM(cmp)':>8} "
          f"{'AC(ms)':>8} {'CW(ms)':>8} {'WM(ms)':>8}")
    print("-" * 120)

    for T, M_set, desc in test_cases:
        ac = AhoCorasick(M_set)

        res_ac, t_ac = benchmark(ac.search, T)
        res_cw, t_cw = benchmark(commentz_walter_search, T, M_set)
        res_wm, t_wm = benchmark(wu_manber_search, T, M_set)

        _, cmp_ac = ac.search(T)
        _, cmp_cw = commentz_walter_search(T, M_set)
        _, cmp_wm = wu_manber_search(T, M_set)

        occ_ac, _ = ac.search(T)

        sum_m = sum(len(p) for p in M_set)
        T_s = T[:20] + ("…" if len(T) > 20 else "")
        M_s = str(M_set)[:26] + ("…" if len(str(M_set)) > 26 else "")

        print(f"{T_s:<22} {M_s:<28} {len(T):>4} {sum_m:>4} "
              f"{cmp_ac:>8} {cmp_cw:>8} {cmp_wm:>8} "
              f"{t_ac:>8.4f} {t_cw:>8.4f} {t_wm:>8.4f}")

        results.append({
            'desc': desc, 'T': T, 'M_set': M_set, 'n': len(T),
            'sum_m': sum_m, 'k': len(M_set),
            'cmp_ac': cmp_ac, 'cmp_cw': cmp_cw, 'cmp_wm': cmp_wm,
            't_ac': t_ac, 't_cw': t_cw, 't_wm': t_wm,
            'occurrences': occ_ac,
        })

    return results


if __name__ == "__main__":
    # ---- Exemple détaillé BM ----
    print("\n=== EXEMPLE DÉTAILLÉ BOYER-MOORE ===")
    boyer_moore_search("CAGTAACCGTA", "GTA", verbose=True)

    # ---- Exemple détaillé AC ----
    print("\n=== EXEMPLE DÉTAILLÉ AHO-CORASICK ===")
    ac = AhoCorasick(["GTA", "AGT", "AAC"])
    ac.print_automaton()
    ac.search("CAGTAACCGTA", verbose=True)

    # ---- Exemple détaillé WM ----
    print("\n=== EXEMPLE DÉTAILLÉ WU-MANBER ===")
    wu_manber_search("CAGTAACCGTA", ["GTA", "AGT", "AAC"], B=2, verbose=True)

    # ---- Exemple détaillé CW ----
    print("\n=== EXEMPLE DÉTAILLÉ COMMENTZ-WALTER ===")
    commentz_walter_search("CAGTAACCGTA", ["GTA", "AGT", "AAC"], verbose=True)

    # ---- Benchmarks ----
    r1 = run_single_pattern_tests()
    r2 = run_multi_pattern_tests()
