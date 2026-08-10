#!/usr/bin/env python3
"""
Verificacion del item ciclico (Turing v2).

Objeto: oligomero CICLICO de 8 unidades estereogenicas. Las 8 relaciones
configuracionales entre unidades vecinas alrededor del anillo son diadas
m (meso) o r (racemica) => una palabra ciclica de 8 diadas.

Simetria: el anillo no tiene unidad de partida privilegiada ni sentido de
recorrido privilegiado => grupo diedrico D_8 (8 rotaciones + 8 reflexiones,
orden 16). Es el conteo de BRAZALETES, no de collares.

Estadistico: numero de adyacencias mm alrededor del ciclo (hay 8, ciclicamente).

Se pide N_j para j = 0..8.

Tres rutas independientes:
  (1) fuerza bruta: 256 palabras, orbitas por forma canonica bajo D_8
  (2) Burnside por bin sobre los 16 elementos del grupo
  (3) controles externos: total = brazaletes binarios de 8 cuentas (A000029),
      suma de las cuentas crudas = 256, y el hueco estructural en j = 7
"""

from itertools import product
from math import gcd

N = 8


def rotations_reflections(n):
    """Los 2n elementos de D_n como permutaciones de indices."""
    idx = list(range(n))
    els = []
    for k in range(n):                                   # rotaciones
        els.append(("rot", k, tuple((i + k) % n for i in idx)))
    for k in range(n):                                   # reflexiones
        els.append(("ref", k, tuple((k - i) % n for i in idx)))
    return els


GROUP = rotations_reflections(N)


def apply(g, s):
    return tuple(s[p] for p in g[2])


def mm_cyclic(s):
    """Adyacencias (m,m) alrededor del ciclo; m = 1."""
    return sum(1 for i in range(len(s)) if s[i] == 1 and s[(i + 1) % len(s)] == 1)


# ------------------------------------------------------------- (1) fuerza bruta
seen = {}
for s in product((0, 1), repeat=N):
    canon = min(apply(g, s) for g in GROUP)
    seen[canon] = mm_cyclic(s)

brute = [0] * (N + 1)
for canon, j in seen.items():
    brute[j] += 1

# ----------------------------------------------------- (2) Burnside bin por bin
# N_j = (1/|G|) * sum_g #{s : g(s) = s y mm(s) = j}
fix_tot = [0] * (N + 1)
por_elemento = {}
for g in GROUP:
    cnt = [0] * (N + 1)
    for s in product((0, 1), repeat=N):
        if apply(g, s) == s:
            cnt[mm_cyclic(s)] += 1
    por_elemento[(g[0], g[1])] = cnt
    for j in range(N + 1):
        fix_tot[j] += cnt[j]

assert all(f % (2 * N) == 0 for f in fix_tot), "Burnside no da enteros por bin"
burnside = [f // (2 * N) for f in fix_tot]

# ------------------------------------------------------ (3) cuentas crudas y控
raw = [0] * (N + 1)
for s in product((0, 1), repeat=N):
    raw[mm_cyclic(s)] += 1

# collares (solo rotaciones) para comparar con la lectura rival
neck = {}
for s in product((0, 1), repeat=N):
    canon = min(apply(g, s) for g in GROUP if g[0] == "rot")
    neck[canon] = mm_cyclic(s)
necklaces = [0] * (N + 1)
for canon, j in neck.items():
    necklaces[j] += 1

# lectura rival: la version LINEAL de 8 diadas (el item anterior, adaptado)
lin = {}
for s in product((0, 1), repeat=N):
    canon = min(s, s[::-1])
    lin[canon] = sum(1 for i in range(N - 1) if s[i] == 1 and s[i + 1] == 1)
linear = [0] * (N + 1)
for canon, j in lin.items():
    linear[j] += 1

# ---------------------------------------------------------------------- salida
print("j             :", list(range(N + 1)))
print("crudas (256)  :", raw, " suma", sum(raw))
print()
print("fuerza bruta  :", brute)
print("Burnside      :", burnside)
assert brute == burnside, "las dos rutas discrepan"
print("LAS DOS RUTAS COINCIDEN")
print()
print("total brazaletes  :", sum(brute), "(A000029(8) = 30)")
print("total collares    :", sum(necklaces), "(A000031(8) = 36)")
print()
print("RIVALES conocidas, para leer las corridas:")
print("  collares (sin reflexion) :", necklaces, " total", sum(necklaces))
print("  lineal (cadena abierta)  :", linear, " total", sum(linear))
print("  crudas sin cociente      :", raw, " total", sum(raw))
print()
print("hueco estructural: N_7 =", brute[7],
      "(con una sola diada r se rompen DOS adyacencias, de 8 se pasa a 6)")
print()
print("aporte por clase del grupo (Burnside, sumas por elemento):")
for (tipo, k), cnt in por_elemento.items():
    print(f"  {tipo} {k}: fijos={sum(cnt):3d}  perfil={cnt}")
