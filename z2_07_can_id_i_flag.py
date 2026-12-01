import csv
from collections import Counter, defaultdict
from math import sqrt
from pathlib import Path

import matplotlib.pyplot as plt


projekat = Path(__file__).resolve().parent if "__file__" in globals() else Path.cwd()
folder = projekat / "Car-Hacking Dataset"

snimci = {
    "DoS": "DoS_dataset.csv",
    "Fuzzy": "Fuzzy_dataset.csv",
    "Gear": "gear_dataset.csv",
    "RPM": "RPM_dataset.csv",
}

odabrani_id = ["0316", "043f"]
rezultati = {}


def cramerov_v(brojevi_po_id):
    """Cramérov V za tabelu u kojoj su redovi CAN ID-evi, a kolone R i T."""
    ukupno_r = sum(oznake["R"] for oznake in brojevi_po_id.values())
    ukupno_t = sum(oznake["T"] for oznake in brojevi_po_id.values())
    ukupno = ukupno_r + ukupno_t

    if len(brojevi_po_id) < 2 or ukupno_r == 0 or ukupno_t == 0:
        return None

    udio_t = ukupno_t / ukupno
    hi_kvadrat = 0.0

    for oznake in brojevi_po_id.values():
        broj_poruka = oznake["R"] + oznake["T"]
        ocekivano_t = broj_poruka * udio_t
        ocekivano_r = broj_poruka * (1 - udio_t)

        hi_kvadrat += (oznake["T"] - ocekivano_t) ** 2 / ocekivano_t
        hi_kvadrat += (oznake["R"] - ocekivano_r) ** 2 / ocekivano_r

    # Kada Flag ima dvije kategorije, V = sqrt(hi-kvadrat / N).
    return sqrt(hi_kvadrat / ukupno)


for snimak, naziv in snimci.items():
    print(f"Čitam {naziv}...", flush=True)
    brojevi_po_id = defaultdict(Counter)

    with (folder / naziv).open(encoding="utf-8-sig", newline="") as ulaz:
        for red in csv.reader(ulaz):
            can_id = red[1].strip().lower()
            oznaka = red[-1].strip()
            brojevi_po_id[can_id][oznaka] += 1

    rezultati[snimak] = brojevi_po_id

print("\nPovezanost CAN ID-a i oznake Flag za sve ID-eve")
print("Snimak | Broj ID-eva | Broj poruka | Cramérov V")

v_po_snimku = {}
for snimak, brojevi_po_id in rezultati.items():
    broj_poruka = sum(oznake.total() for oznake in brojevi_po_id.values())
    v = cramerov_v(brojevi_po_id)
    v_po_snimku[snimak] = v
    prikaz = "nedefinisan" if v is None else f"{v:.4f}"
    print(f"{snimak:6} | {len(brojevi_po_id):11} | {broj_poruka:11} | {prikaz}")

print("\nUdio ubačenih poruka unutar odabranog ID-a i snimka")
print("Snimak | CAN ID | Redovne (R) | Ubačene (T) | Udio T")

udjeli_po_id = {can_id: [] for can_id in odabrani_id}

for snimak, brojevi_po_id in rezultati.items():
    for can_id in odabrani_id:
        oznake = brojevi_po_id.get(can_id, Counter())
        ukupno = oznake.total()
        udio_t = 100 * oznake["T"] / ukupno if ukupno else float("nan")
        udjeli_po_id[can_id].append(udio_t)

        print(
            f"{snimak:6} | {can_id:6} | {oznake['R']:11} | "
            f"{oznake['T']:11} | {udio_t:.2f}%"
        )

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.6))

for snimak, v in v_po_snimku.items():
    if v is not None:
        stub = ax1.bar(snimak, v, color="#24678a")
        ax1.bar_label(stub, fmt="%.3f", padding=3)

ax1.set_ylim(0, 1.10)
ax1.set_ylabel("Cramérov V")
ax1.set_title("Povezanost CAN ID-a i oznake Flag")

pozicije = list(range(len(snimci)))
sirina = 0.36

for can_id, pomak, boja in [
    ("0316", -sirina / 2, "#24678a"),
    ("043f", sirina / 2, "#c66a32"),
]:
    x = [p + pomak for p in pozicije]
    stubovi = ax2.bar(x, udjeli_po_id[can_id], sirina, label=can_id, color=boja)
    ax2.bar_label(stubovi, fmt="%.2f", padding=3, fontsize=8)

ax2.set_xticks(pozicije, labels=list(snimci))
ax2.set_ylim(0, 100)
ax2.set_ylabel("Udio ubačenih poruka unutar ID-a (%)")
ax2.set_title("Primjer za ID-eve 0316 i 043f")
ax2.legend(title="CAN ID")
fig.tight_layout()

putanja = projekat / "z2_grafikon_5_can_id_i_flag.png"
fig.savefig(putanja, dpi=200, bbox_inches="tight")
print(f"\nSačuvan grafikon: {putanja.name}")
plt.show()