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


def vrijeme_u_ns(zapis):
    # Cjelobrojni zapis čuva preciznost pri oduzimanju vremenskih oznaka.
    sekunde, _, decimale = zapis.strip().partition(".")
    if len(decimale) > 9:
        raise ValueError(f"Vremenska oznaka ima više od 9 decimala: {zapis}")
    return int(sekunde) * 1_000_000_000 + int(decimale.ljust(9, "0"))


rezultati = {}

for snimak, naziv in snimci.items():
    print(f"Čitam {naziv}...", flush=True)

    # Na početku svakog snimka krećemo s praznom evidencijom.
    posljednje_vrijeme = {}
    razmaci_ns = array("q")
    broj_poruka = 0

    with (folder / naziv).open(encoding="utf-8-sig", newline="") as ulaz:
        for red in csv.reader(ulaz):
            broj_poruka += 1
            vrijeme = vrijeme_u_ns(red[0])
            can_id = red[1].strip().lower()

            if can_id in posljednje_vrijeme:
                # Ovo je vrijeme čekanja od PRETHODNE poruke ovog ID-a
                # do trenutne, odnosno cilj za tu prethodnu poruku.
                razmak = vrijeme - posljednje_vrijeme[can_id]
                if razmak < 0:
                    raise ValueError(f"Vrijeme ide unazad: {naziv}, red {broj_poruka}")
                razmaci_ns.append(razmak)

            posljednje_vrijeme[can_id] = vrijeme

    broj_id = len(posljednje_vrijeme)
    broj_razmaka = len(razmaci_ns)

    # Posljednja poruka svakog ID-a nema sljedeće pojavljivanje.
    if broj_razmaka != broj_poruka - broj_id:
        raise ValueError(f"Broj izvedenih razmaka nije ispravan za {snimak}.")

    vrijednosti = np.frombuffer(razmaci_ns, dtype=np.int64)
    q1, medijan, q3, p99 = np.percentile(vrijednosti, [25, 50, 75, 99]) / 1_000_000

    rezultati[snimak] = {
        "poruke": broj_poruka,
        "broj_id": broj_id,
        "razmaci": broj_razmaka,
        "q1": q1,
        "medijan": medijan,
        "q3": q3,
        "p99": p99,
        "maksimum": int(vrijednosti.max()) / 1_000_000,
    }

    del vrijednosti, razmaci_ns

print("\nVrijeme do sljedeće poruke istog CAN ID-a (ms)")
print("Snimak | Broj poruka | Broj ID-eva | Broj razmaka | Q1 | Medijan | Q3 | P99 | Maksimum")

for snimak, r in rezultati.items():
    print(
        f"{snimak:6} | {r['poruke']:11} | {r['broj_id']:11} | "
        f"{r['razmaci']:12} | {r['q1']:.3f} | {r['medijan']:.3f} | "
        f"{r['q3']:.3f} | {r['p99']:.3f} | {r['maksimum']:.3f}"
    )

fig, ax = plt.subplots(figsize=(9, 4.5))

for i, (snimak, r) in enumerate(rezultati.items()):
    ax.hlines(i, r["q1"], r["q3"], color="#24678a", linewidth=4)
    ax.plot(r["medijan"], i, "o", color="#a33a26")

ax.set_yticks(range(len(rezultati)), labels=list(rezultati))
ax.invert_yaxis()
ax.set_xlabel("Vrijeme do sljedeće poruke istog CAN ID-a (ms)")
ax.set_title("Medijan (tačka) i srednjih 50 % razmaka (linija)")
ax.grid(axis="x", alpha=0.25)
fig.tight_layout()

putanja = projekat / "z2_grafikon_7_razmak_istog_id.png"
fig.savefig(putanja, dpi=200, bbox_inches="tight")
print(f"\nSačuvan grafikon: {putanja.name}")
plt.show()