import csv
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


projekat = Path(__file__).resolve().parent
folder = projekat / "Car-Hacking Dataset"

datoteke = [
    "DoS_dataset.csv",
    "Fuzzy_dataset.csv",
    "gear_dataset.csv",
    "RPM_dataset.csv",
]

# Deset najčešćih ID-eva među porukama koje imaju DATA[4] (poglavlje 1.4).
odabrani_id = [
    "0316", "043f", "018f", "0002", "0153",
    "0260", "02c0", "0130", "0370", "02a0",
]

# Red matrice je vrijednost DATA[2], a kolona vrijednost DATA[4].
svi_parovi = np.zeros((256, 256), dtype=np.int64)
parovi_po_id = {
    can_id: np.zeros((256, 256), dtype=np.int64)
    for can_id in odabrani_id
}

for naziv in datoteke:
    print(f"Čitam {naziv}...", flush=True)

    with (folder / naziv).open(encoding="utf-8-sig", newline="") as ulaz:
        for red in csv.reader(ulaz):
            if int(red[2]) < 5:
                continue

            can_id = red[1].strip().lower()
            data2 = int(red[5], 16)
            data4 = int(red[7], 16)

            svi_parovi[data2, data4] += 1

            if can_id in parovi_po_id:
                parovi_po_id[can_id][data2, data4] += 1


def spearman_iz_ucestalosti(parovi):
    """Računa Spearmanov koeficijent uz prosječne rangove za iste vrijednosti."""
    broj_parova = int(parovi.sum())
    frekvencije_x = parovi.sum(axis=1)
    frekvencije_y = parovi.sum(axis=0)

    # Ako je jedan bajt konstantan, korelacija nije definisana.
    if np.count_nonzero(frekvencije_x) < 2 or np.count_nonzero(frekvencije_y) < 2:
        return None

    rangovi_x = np.cumsum(frekvencije_x) - (frekvencije_x - 1) / 2
    rangovi_y = np.cumsum(frekvencije_y) - (frekvencije_y - 1) / 2

    srednji_rang = (broj_parova + 1) / 2
    x = rangovi_x - srednji_rang
    y = rangovi_y - srednji_rang

    brojnik = np.sum(parovi * x[:, None] * y[None, :])
    suma_x = np.sum(frekvencije_x * x**2)
    suma_y = np.sum(frekvencije_y * y**2)

    return float(brojnik / np.sqrt(suma_x * suma_y))


ukupni_rho = spearman_iz_ucestalosti(svi_parovi)

print("\nKontrola rezultata iz Z1")
print(f"Broj prisutnih parova DATA[2] i DATA[4]: {svi_parovi.sum()}")
print(f"Spearmanov koeficijent za sve poruke: {ukupni_rho:.4f}")

print("\nPovezanost unutar pojedinačnih CAN ID-eva")
print("CAN ID | Broj parova | Različitih DATA[2] | Različitih DATA[4] | Spearman ρ")

rezultati = {}

for can_id in odabrani_id:
    parovi = parovi_po_id[can_id]
    broj_parova = int(parovi.sum())
    razlicitih_x = np.count_nonzero(parovi.sum(axis=1))
    razlicitih_y = np.count_nonzero(parovi.sum(axis=0))
    rho = spearman_iz_ucestalosti(parovi)
    rezultati[can_id] = rho

    prikaz = "nedefinisan" if rho is None else f"{rho:.4f}"
    print(
        f"{can_id:>6} | {broj_parova:>11} | {razlicitih_x:>18} | "
        f"{razlicitih_y:>18} | {prikaz}"
    )

fig, ax = plt.subplots(figsize=(9, 5.5))

for pozicija, can_id in enumerate(odabrani_id):
    rho = rezultati[can_id]
    if rho is None:
        ax.text(0.02, pozicija, "nedefinisan", va="center")
    else:
        ax.plot(rho, pozicija, "o", color="#24678a", markersize=7)

ax.axvline(0, color="gray", linewidth=1)
ax.axvline(
    ukupni_rho,
    color="#a33a26",
    linestyle="--",
    label=f"Sve poruke zajedno (ρ = {ukupni_rho:.4f})",
)

ax.set_yticks(range(len(odabrani_id)), labels=odabrani_id)
ax.invert_yaxis()
ax.set_xlim(-1.05, 1.05)
ax.set_xlabel("Spearmanov koeficijent (ρ)")
ax.set_ylabel("CAN ID")
ax.set_title("Povezanost DATA[2] i DATA[4] unutar pojedinačnih CAN ID-eva")
ax.grid(axis="x", alpha=0.2)
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.14))
fig.tight_layout()

putanja = projekat / "z2_grafikon_3_korelacija_data2_data4.png"
fig.savefig(putanja, dpi=200, bbox_inches="tight")
print(f"\nSačuvan grafikon: {putanja.name}")
plt.show()