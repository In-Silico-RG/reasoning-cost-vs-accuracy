#!/usr/bin/env python3
"""
Verificacion independiente del item Turing (decadas configuracionales).

Objeto: una decada = 10 unidades monomericas contiguas cabeza-cola de un
polimero vinilico => 9 diadas, cada una m (meso) o r (racemica).

Simetria: la RMN no distingue una secuencia de su lectura invertida
(no hay direccion privilegiada en la cadena) => grupo C2 = {identidad, reversion}.

Estadistico: numero de triadas mm contenidas = numero de posiciones i en 1..8
con d_i = d_{i+1} = m.

Se pide N_j = numero de decadas DISTINTAS (orbitas bajo C2) con exactamente
j triadas mm, para j = 0..8.

Tres calculos independientes:
  (1) fuerza bruta sobre las 512 cadenas, orbitas por forma canonica
  (2) Burnside: (a_j + p_j)/2
  (3) formulas cerradas: runs/adyacencias y correccion de palindromos
"""

from itertools import product
from math import comb


L = 9  # diadas en una decada


def mm_count(s):
    """Numero de adyacencias (m,m) en la cadena de diadas s."""
    return sum(1 for i in range(len(s) - 1) if s[i] == 1 and s[i + 1] == 1)


# ---------------------------------------------------------------- (1) fuerza bruta
orbits = {}
for s in product((0, 1), repeat=L):
    canon = min(s, s[::-1])
    orbits[canon] = mm_count(s)

brute = [0] * (L)
for canon, j in orbits.items():
    brute[j] += 1

# ------------------------------------------------------------------- (2) Burnside
a = [0] * L          # cadenas crudas por j
p = [0] * L          # palindromos por j
for s in product((0, 1), repeat=L):
    j = mm_count(s)
    a[j] += 1
    if s == s[::-1]:
        p[j] += 1

burnside = [(a[j] + p[j]) // 2 for j in range(L)]
assert all((a[j] + p[j]) % 2 == 0 for j in range(L)), "Burnside no entero"

# -------------------------------------------------------------- (3) forma cerrada
# Cadenas de longitud L con k unos repartidos en r rachas => j = k - r adyacencias.
closed_a = [0] * L
closed_a[0] += 1  # k = 0
for k in range(1, L + 1):
    for r in range(1, min(k, L - k + 1) + 1):
        closed_a[k - r] += comb(k - 1, r - 1) * comb(L - k + 1, r)

# Un palindromo de longitud 9 es s1..s5 espejado; sus 8 adyacencias vienen en
# pares identicos => j SIEMPRE es par, j = 2t con t las adyacencias del prefijo
# de longitud 5. Esa es la razon estructural del repunte en j par.
closed_p = [0] * L
Lp = 5
b = [0] * Lp
b[0] += 1
for k in range(1, Lp + 1):
    for r in range(1, min(k, Lp - k + 1) + 1):
        b[k - r] += comb(k - 1, r - 1) * comb(Lp - k + 1, r)
for t, cnt in enumerate(b):
    if 2 * t < L:
        closed_p[2 * t] = cnt

closed = [(closed_a[j] + closed_p[j]) // 2 for j in range(L)]

# ------------------------------------------------------------------------ salida
print("j      :", list(range(L)))
print("a_j    :", closed_a, " suma", sum(closed_a), "(esperado 512)")
print("p_j    :", closed_p, " suma", sum(closed_p), "(esperado  32)")
print()
print("fuerza bruta :", brute)
print("Burnside     :", burnside)
print("forma cerrada:", closed)
print()
assert brute == burnside == closed, "los tres metodos discrepan"
print("LOS TRES METODOS COINCIDEN")
print("total de decadas distintas:", sum(brute))
print("cerrada (2^9 + 2^5)/2     :", (2 ** L + 2 ** ((L + 1) // 2)) // 2)
print()
print("control: a_0 debe ser Fibonacci F(11) = 89 ->", closed_a[0])
print("control: n-adas publicadas (diadas..decadas)")
for n in range(2, 11):
    ll = n - 1
    print(f"   n={n:2d}: {(2**ll + 2**((ll + 1)//2)) // 2}")
