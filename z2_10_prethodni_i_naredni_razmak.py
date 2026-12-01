import csv
from array import array
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


projekat = Path(__file__).resolve().parent if "__file__" in globals() else Path.cwd()
folder = projekat / "Car-Hacking Dataset"

snimci = {
    "DoS": "DoS_dataset.csv",
    "Fuzzy": "Fuzzy_dataset.csv",
    "Gear": "gear_dataset.csv",
    "RPM": "RPM_dataset.csv",
}

odabrani_id = ["0316", "043f", "0130"]


def vrijeme_u_ns(zapis):
    sekunde, _, decimale = zapis.strip().partition(".")
    if len(decimale) > 9:
        raise ValueError(f"Vremenska oznaka ima više od 9 decimala: {zapis}")
    return int(sekunde) * 1_000_000_000 + int(decimale.ljust(9, "0"))


def prosjecni_rangovi(vrijednosti):
    # Jednaki vremenski razmaci dobijaju isti prosječni rang.
    _, indeksi, brojanja = np.unique(
        vrijednosti, return_inverse=True, return_counts=True
    )
    rangovi = np.cumsum(brojanja) - (brojanja - 1) / 2
    return rangovi[indeksi]


def spearman(x, y):
    if len(x) < 2 or x.min() == x.max() or y.min() == y.max():
        return np.nan

    rang_x = prosjecni_rangovi(x)
    rang_y = prosjecni_rangovi(y)
    return float(np.corrcoef(rang_x, rang_y)[0, 1])


rezultati = {}

for snimak, naziv in snimci.items():
    print(f"Čitam {naziv}...", flush=True)

    # Svaki ID ima vlastiti niz razmaka. Novi snimak počinje praznim nizovima.
    posljednje_vrijeme = {}
    razmaci_po_id = {can_id: array("q") for can_id in odabrani_id}

    with (folder / naziv).open(encoding="utf-8-sig", newline="") as ulaz:
        for red in csv.reader(ulaz):
            can_id = red[1].strip().lower()
            if can_id not in razmaci_po_id:
                continue

            vrijeme = vrijeme_u_ns(red[0])
            if can_id in posljednje_vrijeme:
                razmak = vrijeme - posljednje_vrijeme[can_id]
                if razmak < 0:
                    raise ValueError(f"Vrijeme ide unazad: {naziv}, ID {can_id}")
                razmaci_po_id[can_id].append(razmak)

            posljednje_vrijeme[can_id] = vrijeme

    for can_id, zapisani_razmaci in razmaci_po_id.items():
        razmaci = np.frombuffer(zapisani_razmaci, dtype=np.int64)

        # Za razmake [a, b, c] nastaju parovi (a, b) i (b, c).
        prethodni = razmaci[:-1]
        naredni = razmaci[1:]

        if len(naredni) > 0:
            q1, medijan, q3 = np.percentile(naredni, [25, 50, 75]) / 1_000_000
        else:
            q1, medijan, q3 = np.nan, np.nan, np.nan

        rezultati[snimak, can_id] = (
            len(naredni), q1, medijan, q3, spearman(prethodni, naredni)
        )

print("\nPrethodni i naredni razmak unutar istog CAN ID-a")
print("Snimak | CAN ID | Broj parova | Q1 (ms) | Medijan (ms) | Q3 (ms) | Spearman ρ")

for (snimak, can_id), (broj, q1, medijan, q3, rho) in rezultati.items():
    prikaz = "nedefinisan" if np.isnan(rho) else f"{rho:.4f}"
    print(
        f"{snimak:6} | {can_id:6} | {broj:11} | {q1:7.3f} | "
        f"{medijan:12.3f} | {q3:7.3f} | {prikaz}"
    )

matrica = np.array([
    [rezultati[snimak, can_id][-1] for can_id in odabrani_id]
    for snimak in snimci
])

fig, ax = plt.subplots(figsize=(7.5, 4.5))
slika = ax.imshow(matrica, cmap="RdBu", vmin=-1, vmax=1, aspect="auto")

ax.set_xticks(range(len(odabrani_id)), labels=odabrani_id)
ax.set_yticks(range(len(snimci)), labels=list(snimci))
ax.set_xlabel("CAN ID")
ax.set_ylabel("Snimak")
ax.set_title("Povezanost prethodnog i narednog vremenskog razmaka")

for i in range(len(snimci)):
    for j in range(len(odabrani_id)):
        rho = matrica[i, j]
        tekst = "–" if np.isnan(rho) else f"{rho:.3f}"
        boja = "white" if abs(rho) > 0.55 else "black"
        ax.text(j, i, tekst, ha="center", va="center", color=boja)

fig.colorbar(slika, ax=ax, label="Spearmanov koeficijent (ρ)")
fig.tight_layout()

putanja = projekat / "z2_grafikon_8_prethodni_i_naredni_razmak.png"
fig.savefig(putanja, dpi=200, bbox_inches="tight")
print(f"\nSačuvan grafikon: {putanja.name}")
plt.show()