"""
Génération des courbes de performances pour le rapport BioAlgo.
"""

import sys
sys.path.insert(0, '/home/claude/bioalgo/code')

import time
import random
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import numpy as np

from algorithms import (naive_search, boyer_moore_search,
                        AhoCorasick, commentz_walter_search, wu_manber_search)

plt.rcParams.update({
    'font.family': 'DejaVu Sans',
    'font.size': 11,
    'axes.titlesize': 13,
    'axes.labelsize': 12,
    'legend.fontsize': 10,
    'figure.dpi': 150,
})

ALPHABET = "ACGT"

def rand_text(n):
    return ''.join(random.choices(ALPHABET, k=n))

def rand_pattern(m):
    return ''.join(random.choices(ALPHABET, k=m))

random.seed(42)

# ============================================================
# FIGURE 1 : Naïf vs BM — comparaisons selon la taille du texte
# ============================================================
sizes = [50, 100, 200, 400, 800, 1600, 3200]
M_fixed = "ACGT"

cmp_naive_sizes, cmp_bm_sizes = [], []
for n in sizes:
    T = rand_text(n)
    _, c_n = naive_search(T, M_fixed)
    _, c_b = boyer_moore_search(T, M_fixed)
    cmp_naive_sizes.append(c_n)
    cmp_bm_sizes.append(c_b)

# FIGURE 2 : Naïf vs BM — comparaisons selon la taille du motif
text_big = rand_text(500)
motif_sizes = [2, 4, 6, 8, 10, 15, 20]

cmp_naive_mot, cmp_bm_mot = [], []
for m in motif_sizes:
    M = rand_pattern(m)
    _, c_n = naive_search(text_big, M)
    _, c_b = boyer_moore_search(text_big, M)
    cmp_naive_mot.append(c_n)
    cmp_bm_mot.append(c_b)

# FIGURE 3 : Naïf vs BM — pire cas (texte = a^(n-1)b, motif = a^(m-1)b)
sizes_worst = [10, 20, 40, 80, 160, 320]
m_worst = 8
cmp_naive_worst, cmp_bm_worst = [], []
for n in sizes_worst:
    T = "A" * (n - 1) + "B"
    M = "A" * (m_worst - 1) + "B"
    _, c_n = naive_search(T, M)
    _, c_b = boyer_moore_search(T, M)
    cmp_naive_worst.append(c_n)
    cmp_bm_worst.append(c_b)

# FIGURE 4 : AC vs CW vs WM — comparaisons selon taille du texte
# k motifs fixes
motifs_fixed = ["ACGT", "CGTA", "GTAC"]
sizes_multi = [50, 100, 200, 400, 800, 1600]

cmp_ac_s, cmp_cw_s, cmp_wm_s = [], [], []
for n in sizes_multi:
    T = rand_text(n)
    ac = AhoCorasick(motifs_fixed)
    _, c_ac = ac.search(T)
    _, c_cw = commentz_walter_search(T, motifs_fixed)
    _, c_wm = wu_manber_search(T, motifs_fixed)
    cmp_ac_s.append(c_ac)
    cmp_cw_s.append(c_cw)
    cmp_wm_s.append(c_wm)

# FIGURE 5 : AC vs CW vs WM — comparaisons selon le nombre de motifs
text_multi = rand_text(500)
k_vals = [2, 4, 6, 8, 10, 12]
cmp_ac_k, cmp_cw_k, cmp_wm_k = [], [], []
for k in k_vals:
    motifs_k = [rand_pattern(4) for _ in range(k)]
    ac = AhoCorasick(motifs_k)
    _, c_ac = ac.search(text_multi)
    _, c_cw = commentz_walter_search(text_multi, motifs_k)
    _, c_wm = wu_manber_search(text_multi, motifs_k)
    cmp_ac_k.append(c_ac)
    cmp_cw_k.append(c_cw)
    cmp_wm_k.append(c_wm)

# ============================================================
# TRACÉ DES FIGURES
# ============================================================

fig, axes = plt.subplots(2, 3, figsize=(16, 10))
fig.suptitle("Comparaison expérimentale des algorithmes de recherche de motifs\n(Devoir BioAlgo 2026)", 
             fontsize=14, fontweight='bold')

colors = {'naive': '#e74c3c', 'bm': '#2980b9', 'ac': '#27ae60', 
          'cw': '#e67e22', 'wm': '#8e44ad'}
markers = {'naive': 'o', 'bm': 's', 'ac': '^', 'cw': 'D', 'wm': 'v'}

# ---- Ax 0,0 : BM vs Naïf selon n (cas moyen) ----
ax = axes[0, 0]
ax.plot(sizes, cmp_naive_sizes, color=colors['naive'], marker=markers['naive'],
        linewidth=2, markersize=6, label='Naïf O(n·m)')
ax.plot(sizes, cmp_bm_sizes,  color=colors['bm'],    marker=markers['bm'],
        linewidth=2, markersize=6, label='Boyer-Moore O(n/m)')
ax.set_title("BM vs Naïf — Nombre de comparaisons\n(cas moyen, m=4, alphabet ADN)")
ax.set_xlabel("Taille du texte n")
ax.set_ylabel("Nombre de comparaisons")
ax.legend(); ax.grid(alpha=0.3)

# ---- Ax 0,1 : BM vs Naïf selon m ----
ax = axes[0, 1]
ax.plot(motif_sizes, cmp_naive_mot, color=colors['naive'], marker=markers['naive'],
        linewidth=2, markersize=6, label='Naïf')
ax.plot(motif_sizes, cmp_bm_mot,   color=colors['bm'],    marker=markers['bm'],
        linewidth=2, markersize=6, label='Boyer-Moore')
ax.set_title("BM vs Naïf — Nombre de comparaisons\n(selon taille du motif, n=500)")
ax.set_xlabel("Taille du motif m")
ax.set_ylabel("Nombre de comparaisons")
ax.legend(); ax.grid(alpha=0.3)

# ---- Ax 0,2 : Pire cas Naïf vs BM ----
ax = axes[0, 2]
ax.plot(sizes_worst, cmp_naive_worst, color=colors['naive'], marker=markers['naive'],
        linewidth=2, markersize=6, label='Naïf — pire cas O(n·m)')
ax.plot(sizes_worst, cmp_bm_worst,   color=colors['bm'],    marker=markers['bm'],
        linewidth=2, markersize=6, label='Boyer-Moore')
ax.set_title(f"Pire cas Naïf vs BM\n(T=A^(n-1)B, M=A^{m_worst-1}B)")
ax.set_xlabel("Taille du texte n")
ax.set_ylabel("Nombre de comparaisons")
ax.legend(); ax.grid(alpha=0.3)

# ---- Ax 1,0 : AC vs CW vs WM selon n ----
ax = axes[1, 0]
ax.plot(sizes_multi, cmp_ac_s, color=colors['ac'],  marker=markers['ac'],
        linewidth=2, markersize=6, label='Aho-Corasick O(n+Σm)')
ax.plot(sizes_multi, cmp_cw_s, color=colors['cw'],  marker=markers['cw'],
        linewidth=2, markersize=6, label='Commentz-Walter')
ax.plot(sizes_multi, cmp_wm_s, color=colors['wm'],  marker=markers['wm'],
        linewidth=2, markersize=6, label='Wu-Manber O(Bn/m)')
ax.set_title("AC vs CW vs WM — Comparaisons\n(k=3 motifs, selon n)")
ax.set_xlabel("Taille du texte n")
ax.set_ylabel("Nombre de comparaisons")
ax.legend(); ax.grid(alpha=0.3)

# ---- Ax 1,1 : AC vs CW vs WM selon k ----
ax = axes[1, 1]
ax.plot(k_vals, cmp_ac_k, color=colors['ac'],  marker=markers['ac'],
        linewidth=2, markersize=6, label='Aho-Corasick')
ax.plot(k_vals, cmp_cw_k, color=colors['cw'],  marker=markers['cw'],
        linewidth=2, markersize=6, label='Commentz-Walter')
ax.plot(k_vals, cmp_wm_k, color=colors['wm'],  marker=markers['wm'],
        linewidth=2, markersize=6, label='Wu-Manber')
ax.set_title("AC vs CW vs WM — Comparaisons\n(n=500, selon nombre de motifs k)")
ax.set_xlabel("Nombre de motifs k")
ax.set_ylabel("Nombre de comparaisons")
ax.legend(); ax.grid(alpha=0.3)

# ---- Ax 1,2 : Rapport comparaisons CW/AC et WM/AC ----
ax = axes[1, 2]
ratio_cw = [cmp_cw_s[i] / max(cmp_ac_s[i], 1) for i in range(len(sizes_multi))]
ratio_wm = [cmp_wm_s[i] / max(cmp_ac_s[i], 1) for i in range(len(sizes_multi))]
ax.plot(sizes_multi, ratio_cw, color=colors['cw'],  marker=markers['cw'],
        linewidth=2, markersize=6, label='CW / AC')
ax.plot(sizes_multi, ratio_wm, color=colors['wm'],  marker=markers['wm'],
        linewidth=2, markersize=6, label='WM / AC')
ax.axhline(1.0, color='gray', linestyle='--', linewidth=1.5, label='Référence AC=1')
ax.set_title("Rapport de comparaisons par rapport à AC\n(CW/AC et WM/AC selon n)")
ax.set_xlabel("Taille du texte n")
ax.set_ylabel("Rapport (×AC)")
ax.legend(); ax.grid(alpha=0.3)

plt.tight_layout()
plt.savefig('/home/claude/bioalgo/results/courbes_performances.pdf', bbox_inches='tight')
plt.savefig('/home/claude/bioalgo/results/courbes_performances.png', bbox_inches='tight', dpi=150)
plt.close()
print("Courbes sauvegardées.")

# ============================================================
# Générer les données numériques pour les tableaux LaTeX
# ============================================================
import json

data = {
    'single_pattern': {
        'sizes': sizes,
        'cmp_naive': cmp_naive_sizes,
        'cmp_bm': cmp_bm_sizes,
        'motif_sizes': motif_sizes,
        'cmp_naive_m': cmp_naive_mot,
        'cmp_bm_m': cmp_bm_mot,
        'sizes_worst': sizes_worst,
        'cmp_naive_worst': cmp_naive_worst,
        'cmp_bm_worst': cmp_bm_worst,
    },
    'multi_pattern': {
        'sizes': sizes_multi,
        'cmp_ac': cmp_ac_s,
        'cmp_cw': cmp_cw_s,
        'cmp_wm': cmp_wm_s,
        'k_vals': k_vals,
        'cmp_ac_k': cmp_ac_k,
        'cmp_cw_k': cmp_cw_k,
        'cmp_wm_k': cmp_wm_k,
    }
}

with open('/home/claude/bioalgo/results/data.json', 'w') as f:
    json.dump(data, f, indent=2)

print("Données JSON sauvegardées.")

# Afficher les tableaux formatés
print("\n--- Tableau 1 : BM vs Naïf (taille texte, m=4) ---")
print(f"{'n':>6} {'Naïf':>8} {'BM':>8}")
for i, n in enumerate(sizes):
    print(f"{n:>6} {cmp_naive_sizes[i]:>8} {cmp_bm_sizes[i]:>8}")

print("\n--- Tableau 2 : BM vs Naïf (taille motif, n=500) ---")
print(f"{'m':>6} {'Naïf':>8} {'BM':>8}")
for i, m in enumerate(motif_sizes):
    print(f"{m:>6} {cmp_naive_mot[i]:>8} {cmp_bm_mot[i]:>8}")

print("\n--- Tableau 3 : Pire cas ---")
print(f"{'n':>6} {'Naïf':>8} {'BM':>8}")
for i, n in enumerate(sizes_worst):
    print(f"{n:>6} {cmp_naive_worst[i]:>8} {cmp_bm_worst[i]:>8}")

print("\n--- Tableau 4 : AC vs CW vs WM (selon n) ---")
print(f"{'n':>6} {'AC':>8} {'CW':>8} {'WM':>8}")
for i, n in enumerate(sizes_multi):
    print(f"{n:>6} {cmp_ac_s[i]:>8} {cmp_cw_s[i]:>8} {cmp_wm_s[i]:>8}")

print("\n--- Tableau 5 : AC vs CW vs WM (selon k) ---")
print(f"{'k':>6} {'AC':>8} {'CW':>8} {'WM':>8}")
for i, k in enumerate(k_vals):
    print(f"{k:>6} {cmp_ac_k[i]:>8} {cmp_cw_k[i]:>8} {cmp_wm_k[i]:>8}")
