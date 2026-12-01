import csv
from bisect import bisect_right
from itertools import accumulate
from pathlib import Path
from statistics import mean
from math import sqrt

import matplotlib.pyplot as plt


projekat = Path(__file__).resolve().parent
folder = projekat / "Car-Hacking Dataset"

datoteke = [
    "DoS_dataset.csv",
    "Fuzzy_dataset.csv",
    "gear_dataset.csv",
    "RPM_dataset.csv",
]

# Svaka od 256 mogućih vrijednosti bajta ima svoj brojač.
ucestalosti = [0] * 256
ukupno_poruka = 0
neprimjenjivo = 0
nedostaje = 0

for naziv in datoteke:
    print(f"Čitam {naziv}...", flush=True)

    with (folder / naziv).open(encoding="utf-8-sig", newline="") as ulaz:
        for red in csv.reader(ulaz):
            ukupno_poruka += 1
            dlc = int(red[2])

            if dlc < 5:
                neprimjenjivo += 1
                continue

            # Zadnje polje je Flag. Peti bajt mora biti ispred njega.
            if len(red) < 9 or not red[7].strip():
                nedostaje += 1
                continue

            vrijednost = int(red[7], 16)
            ucestalosti[vrijednost] += 1

broj_prisutnih = sum(ucestalosti)
if broj_prisutnih == 0:
    raise ValueError("U pregledanim porukama nije pronađen nijedan peti bajt.")

prisutne_vrijednosti = [v for v in range(256) if ucestalosti[v] > 0]
kumulativno = list(accumulate(ucestalosti))


def kvantil(udio):
    # Pronalazi vrijednosti na traženim pozicijama u sortiranom nizu.
    # Tako računamo kvartile bez čuvanja miliona pojedinačnih brojeva.
    pozicija = (broj_prisutnih - 1) * udio
    lijeva = int(pozicija)
    desna = min(lijeva + 1, broj_prisutnih - 1)
    a = bisect_right(kumulativno, lijeva)
    b = bisect_right(kumulativno, desna)
    return a + (pozicija - lijeva) * (b - a)


prosjek = sum(v * ucestalosti[v] for v in prisutne_vrijednosti) / broj_prisutnih
varijansa = sum(
    ucestalosti[v] * (v - prosjek) ** 2 for v in prisutne_vrijednosti
) / broj_prisutnih

q1 = kvantil(0.25)
medijan = kvantil(0.50)
q3 = kvantil(0.75)
iqr = q3 - q1

print("\nPregled poruka")
print(f"Ukupno pregledanih poruka: {ukupno_poruka}")
print(f"DATA[4] prisutan: {broj_prisutnih}")
print(f"DATA[4] neprimjenjiv (DLC < 5): {neprimjenjivo}")
print(f"DATA[4] očekivan, ali nedostaje: {nedostaje}")

print("\nDeskriptivni pokazatelji za prisutne vrijednosti DATA[4]")
print(f"Broj različitih vrijednosti: {len(prisutne_vrijednosti)}")
print(f"Minimum: {min(prisutne_vrijednosti)}")
print(f"Prvi kvartil (Q1): {q1:g}")
print(f"Medijan: {medijan:g}")
print(f"Treći kvartil (Q3): {q3:g}")
print(f"Maksimum: {max(prisutne_vrijednosti)}")
print(f"Interkvartilni raspon (IQR): {iqr:g}")
print(f"Aritmetička sredina: {prosjek:.2f}")
print(f"Standardna devijacija svih prisutnih vrijednosti: {sqrt(varijansa):.2f}")

najcesce = sorted(
    prisutne_vrijednosti, key=lambda v: ucestalosti[v], reverse=True
)[:10]

print("\nDeset najčešćih vrijednosti DATA[4]")
print("HEX\tDecimalno\tBroj poruka\tUdio među prisutnim")
for v in najcesce:
    udio = 100 * ucestalosti[v] / broj_prisutnih
    print(f"{v:02X}\t{v}\t\t{ucestalosti[v]}\t\t{udio:.2f} %")

udjeli = [100 * broj / broj_prisutnih for broj in ucestalosti]

fig, ax = plt.subplots(figsize=(11, 4.5))
ax.bar(range(256), udjeli, width=1, color="#24678a")
ax.set_title("Raspodjela vrijednosti petog bajta CAN poruke")
ax.set_xlabel("Vrijednost DATA[4] u decimalnom zapisu")
ax.set_ylabel("Udio među porukama koje sadrže peti bajt (%)")
ax.set_xlim(-2, 257)
ax.set_xticks([0, 32, 64, 96, 128, 160, 192, 224, 255])
fig.tight_layout()

putanja_grafikona = projekat / "z2_grafikon_1_raspodjela_data4.png"
fig.savefig(putanja_grafikona, dpi=200)
print(f"\nSačuvan grafikon: {putanja_grafikona.name}")
plt.show()