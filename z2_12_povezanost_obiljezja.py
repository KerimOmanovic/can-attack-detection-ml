import csv
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


projekat = Path(__file__).resolve().parent if "__file__" in globals() else Path.cwd()
putanja_csv = projekat / "z2_obiljezja_can_id.csv"

grupe = ["Svi snimci", "DoS", "Fuzzy", "Gear", "RPM"]
kolone = ["poruka_u_sekundi", "medijan_razmaka_ms", "iqr_razmaka_ms"]

with putanja_csv.open(encoding="utf-8", newline="") as ulaz:
    redovi = list(csv.DictReader(ulaz))


def rangovi(vrijednosti):
    # Jednake vrijednosti dobijaju isti prosječni rang.
    _, indeksi, brojanja = np.unique(
        vrijednosti, return_inverse=True, return_counts=True
    )
    prosjecni_rang = np.cumsum(brojanja) - (brojanja - 1) / 2
    return prosjecni_rang[indeksi]


def spearman(x, y):
    if len(x) < 2 or np.ptp(x) == 0 or np.ptp(y) == 0:
        return np.nan
    return float(np.corrcoef(rangovi(x), rangovi(y))[0, 1])


rezultati = []

print("Spearmanova korelacija između obilježja CAN identifikatora")
print("Grupa | N | Učestalost–medijan | Učestalost–IQR | Medijan–IQR")

for grupa in grupe:
    if grupa == "Svi snimci":
        odabrani = redovi
    else:
        odabrani = [red for red in redovi if red["snimak"] == grupa]

    ucestalost, medijan, iqr = [
        np.array([float(red[kolona]) for red in odabrani])
        for kolona in kolone
    ]

    veze = [
        spearman(ucestalost, medijan),
        spearman(ucestalost, iqr),
        spearman(medijan, iqr),
    ]
    rezultati.append(veze)

    ispis = " | ".join(
        f"{rho:.4f}" if np.isfinite(rho) else "nedefinisan"
        for rho in veze
    )
    print(f"{grupa:10} | {len(odabrani):4} | {ispis}")

matrica = np.array(rezultati)
nazivi_parova = [
    "Učestalost i\nmedijan razmaka",
    "Učestalost i\nIQR razmaka",
    "Medijan i\nIQR razmaka",
]

fig, ax = plt.subplots(figsize=(8, 4.8))
slika = ax.imshow(matrica, cmap="RdBu", vmin=-1, vmax=1, aspect="auto")

ax.set_xticks(range(len(nazivi_parova)), labels=nazivi_parova)
ax.set_yticks(range(len(grupe)), labels=grupe)
ax.set_title("Povezanost obilježja za grupisanje CAN identifikatora")

for i, veze in enumerate(matrica):
    for j, rho in enumerate(veze):
        tekst = f"{rho:.3f}" if np.isfinite(rho) else "–"
        boja = "white" if abs(rho) > 0.55 else "black"
        ax.text(j, i, tekst, ha="center", va="center", color=boja)

fig.colorbar(slika, ax=ax, label="Spearmanov koeficijent (ρ)")
fig.tight_layout()

putanja_slike = projekat / "z2_grafikon_10_povezanost_obiljezja.png"
fig.savefig(putanja_slike, dpi=200, bbox_inches="tight")
print(f"\nSačuvan grafikon: {putanja_slike.name}")
plt.show()