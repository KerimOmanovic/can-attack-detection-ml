import csv
from collections import Counter
from pathlib import Path

import matplotlib.pyplot as plt


# Skripta i notebook nalaze se pored foldera "Car-Hacking Dataset".
projekat = Path(__file__).resolve().parent if "__file__" in globals() else Path.cwd()
folder = projekat / "Car-Hacking Dataset"

snimci = {
    "DoS": "DoS_dataset.csv",
    "Fuzzy": "Fuzzy_dataset.csv",
    "Gear": "gear_dataset.csv",
    "RPM": "RPM_dataset.csv",
}

brojevi = {}

for snimak, naziv in snimci.items():
    print(f"Čitam {naziv}...", flush=True)
    oznake = Counter()

    with (folder / naziv).open(encoding="utf-8-sig", newline="") as ulaz:
        for broj_reda, red in enumerate(csv.reader(ulaz), start=1):
            # Flag je posljednje polje i u kratkim i u dugim porukama.
            oznaka = red[-1].strip() if red else ""
            if oznaka not in ("R", "T"):
                raise ValueError(f"{naziv}, red {broj_reda}: nepoznata oznaka {oznaka!r}")
            oznake[oznaka] += 1

    brojevi[snimak] = oznake

print("\nRaspodjela ciljne varijable Flag po snimku")
print("Snimak | Redovne (R) | Ubačene (T) | Ukupno | Udio R | Udio T")

ukupne_oznake = Counter()
udjeli_t = []

for snimak, oznake in brojevi.items():
    ukupno = oznake.total()
    udio_r = 100 * oznake["R"] / ukupno
    udio_t = 100 * oznake["T"] / ukupno
    udjeli_t.append(udio_t)
    ukupne_oznake.update(oznake)

    print(
        f"{snimak:6} | {oznake['R']:11} | {oznake['T']:11} | "
        f"{ukupno:7} | {udio_r:5.2f}% | {udio_t:5.2f}%"
    )

ukupno = ukupne_oznake.total()
ukupni_udio_t = 100 * ukupne_oznake["T"] / ukupno

print(
    f"Ukupno | {ukupne_oznake['R']:11} | {ukupne_oznake['T']:11} | "
    f"{ukupno:7} | {100 - ukupni_udio_t:5.2f}% | {ukupni_udio_t:5.2f}%"
)

fig, ax = plt.subplots(figsize=(8, 4.5))
stubovi = ax.bar(list(snimci), udjeli_t, color="#24678a", width=0.55)
ax.bar_label(stubovi, fmt="%.2f %%", padding=4)
ax.axhline(
    ukupni_udio_t,
    color="#a33a26",
    linestyle="--",
    label=f"Sva četiri snimka ({ukupni_udio_t:.2f} %)",
)
ax.set_ylim(0, max(udjeli_t) * 1.35)
ax.set_ylabel("Udio ubačenih poruka u snimku (%)")
ax.set_xlabel("Snimak")
ax.set_title("Zastupljenost ubačenih CAN poruka po snimku")
ax.legend()
fig.tight_layout()

putanja = projekat / "z2_grafikon_4_flag_po_snimku.png"
fig.savefig(putanja, dpi=200, bbox_inches="tight")
print(f"\nSačuvan grafikon: {putanja.name}")
plt.show()