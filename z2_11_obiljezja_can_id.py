import csv
from array import array
from collections import Counter, defaultdict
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


def vrijeme_u_ns(zapis):
    sekunde, _, decimale = zapis.strip().partition(".")
    if len(decimale) > 9:
        raise ValueError(f"Vremenska oznaka ima više od 9 decimala: {zapis}")
    return int(sekunde) * 1_000_000_000 + int(decimale.ljust(9, "0"))


redovi = []
pregled = []

for snimak, naziv in snimci.items():
    print(f"Čitam {naziv}...", flush=True)

    broj_poruka = Counter()
    posljednje_po_id = {}
    razmaci_po_id = defaultdict(lambda: array("q"))
    pocetak = None
    kraj = None

    with (folder / naziv).open(encoding="utf-8-sig", newline="") as ulaz:
        for red in csv.reader(ulaz):
            vrijeme = vrijeme_u_ns(red[0])
            can_id = red[1].strip().lower()

            if pocetak is None:
                pocetak = vrijeme
            if kraj is not None and vrijeme < kraj:
                raise ValueError(f"Vrijeme ide unazad u datoteci {naziv}.")
            kraj = vrijeme

            broj_poruka[can_id] += 1
            if can_id in posljednje_po_id:
                razmaci_po_id[can_id].append(vrijeme - posljednje_po_id[can_id])
            posljednje_po_id[can_id] = vrijeme

    if pocetak is None or kraj == pocetak:
        raise ValueError(f"Nije moguće izračunati trajanje snimka {naziv}.")

    trajanje_s = (kraj - pocetak) / 1_000_000_000
    ukljuceno = 0

    for can_id, broj in sorted(broj_poruka.items()):
        # Tri poruke daju dva razmaka – minimum da raspršenost ima smisla.
        if broj < 3:
            continue

        razmaci = np.frombuffer(razmaci_po_id[can_id], dtype=np.int64)
        q1, medijan, q3 = np.percentile(razmaci, [25, 50, 75]) / 1_000_000

        redovi.append({
            "snimak": snimak,
            "can_id": can_id,
            "broj_poruka": broj,
            "poruka_u_sekundi": broj / trajanje_s,
            "medijan_razmaka_ms": medijan,
            "iqr_razmaka_ms": q3 - q1,
        })
        ukljuceno += 1

    pregled.append((snimak, len(broj_poruka), ukljuceno, len(broj_poruka) - ukljuceno))

csv_putanja = projekat / "z2_obiljezja_can_id.csv"
kolone = [
    "snimak", "can_id", "broj_poruka", "poruka_u_sekundi",
    "medijan_razmaka_ms", "iqr_razmaka_ms",
]

with csv_putanja.open("w", encoding="utf-8", newline="") as izlaz:
    pisac = csv.DictWriter(izlaz, fieldnames=kolone)
    pisac.writeheader()
    pisac.writerows(redovi)

print("\nPregled opažanja")
print("Snimak | Svi ID-evi | Uključeno | Manje od 3 poruke")
for snimak, ukupno, ukljuceno, izostavljeno in pregled:
    print(f"{snimak:6} | {ukupno:10} | {ukljuceno:9} | {izostavljeno:17}")
print(f"Ukupno uključenih opažanja: {len(redovi)}")

obiljezja = {
    "poruka_u_sekundi": "Poruka u sekundi",
    "medijan_razmaka_ms": "Medijan razmaka (ms)",
    "iqr_razmaka_ms": "IQR razmaka (ms)",
}

print("\nRaspodjela obilježja među ID-evima unutar svakog snimka")
print("Snimak | Obilježje | Q1 | Medijan | Q3")

fig, ose = plt.subplots(1, 3, figsize=(13, 4.5), sharey=True)

for ax, (kolona, naslov) in zip(ose, obiljezja.items()):
    for snimak in snimci:
        vrijednosti = np.array([
            red[kolona] for red in redovi if red["snimak"] == snimak
        ])
        if vrijednosti.size == 0:
            continue

        q1, medijan, q3 = np.percentile(vrijednosti, [25, 50, 75])
        print(f"{snimak:6} | {naslov:20} | {q1:.4f} | {medijan:.4f} | {q3:.4f}")

        x = np.sort(vrijednosti)
        y = 100 * np.arange(1, len(x) + 1) / len(x)
        ax.step(x, y, where="post", label=snimak)

    ax.set_title(naslov)
    ax.set_xlabel(naslov)
    # Prikazuje i nule i velike vrijednosti na istoj osi.
    ax.set_xscale("symlog", linthresh=1)
    ax.grid(alpha=0.25)

ose[0].set_ylabel("Udio ID-eva s vrijednošću do x (%)")
ose[0].legend()
fig.suptitle("Raspodjele obilježja CAN identifikatora po snimku")
fig.tight_layout()

slika = projekat / "z2_grafikon_9_obiljezja_can_id.png"
fig.savefig(slika, dpi=200, bbox_inches="tight")
print(f"\nSačuvani fajlovi: {csv_putanja.name}, {slika.name}")
plt.show()