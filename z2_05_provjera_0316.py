import csv
from pathlib import Path

import numpy as np


folder = Path(__file__).resolve().parent / "Car-Hacking Dataset"
datoteke = [
    "DoS_dataset.csv",
    "Fuzzy_dataset.csv",
    "gear_dataset.csv",
    "RPM_dataset.csv",
]

# Za svaku oznaku brojimo kombinacije vrijednosti DATA[2] i DATA[4].
parovi_po_oznaci = {
    "R": np.zeros((256, 256), dtype=np.int64),
    "T": np.zeros((256, 256), dtype=np.int64),
}

for naziv in datoteke:
    print(f"Čitam {naziv}...", flush=True)

    with (folder / naziv).open(encoding="utf-8-sig", newline="") as ulaz:
        for red in csv.reader(ulaz):
            if red[1].strip().lower() != "0316" or int(red[2]) < 5:
                continue

            data2 = int(red[5], 16)
            data4 = int(red[7], 16)
            oznaka = red[-1].strip()
            parovi_po_oznaci[oznaka][data2, data4] += 1


def spearman(parovi):
    frekvencije_x = parovi.sum(axis=1)
    frekvencije_y = parovi.sum(axis=0)

    if np.count_nonzero(frekvencije_x) < 2 or np.count_nonzero(frekvencije_y) < 2:
        return None

    # Iste vrijednosti bajta dobijaju isti prosječni rang.
    srednji_rang = (int(parovi.sum()) + 1) / 2
    x = np.cumsum(frekvencije_x) - (frekvencije_x - 1) / 2 - srednji_rang
    y = np.cumsum(frekvencije_y) - (frekvencije_y - 1) / 2 - srednji_rang

    brojnik = np.sum(parovi * x[:, None] * y[None, :])
    nazivnik = np.sqrt(np.sum(frekvencije_x * x**2) * np.sum(frekvencije_y * y**2))
    return float(brojnik / nazivnik)


redovne = parovi_po_oznaci["R"]
ubacene = parovi_po_oznaci["T"]

print("\nCAN ID 0316 – povezanost DATA[2] i DATA[4]")
print("Grupa | Broj poruka | Različitih DATA[2] | Različitih DATA[4] | Spearman ρ")

for grupa, parovi in [
    ("Sve", redovne + ubacene),
    ("R", redovne),
    ("T", ubacene),
]:
    broj = int(parovi.sum())
    razlicitih_data2 = np.count_nonzero(parovi.sum(axis=1))
    razlicitih_data4 = np.count_nonzero(parovi.sum(axis=0))
    rho = spearman(parovi)
    prikaz = "nedefinisan" if rho is None else f"{rho:.4f}"

    print(
        f"{grupa:>5} | {broj:>11} | {razlicitih_data2:>18} | "
        f"{razlicitih_data4:>18} | {prikaz}"
    )