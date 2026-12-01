import csv
from collections import Counter, defaultdict
from pathlib import Path

import matplotlib.pyplot as plt


projekat = Path(__file__).resolve().parent
folder = projekat / "Car-Hacking Dataset"

datoteke = [
    "DoS_dataset.csv",
    "Fuzzy_dataset.csv",
    "gear_dataset.csv",
    "RPM_dataset.csv",
]

# Za svaki CAN ID brojimo koliko se puta pojavila svaka vrijednost DATA[4].
vrijednosti_po_id = defaultdict(Counter)

for naziv in datoteke:
    print(f"Čitam {naziv}...", flush=True)

    with (folder / naziv).open(encoding="utf-8-sig", newline="") as ulaz:
        for red in csv.reader(ulaz):
            dlc = int(red[2])
            if dlc < 5:
                continue

            can_id = red[1].strip().lower()
            vrijednost = int(red[7], 16)
            vrijednosti_po_id[can_id][vrijednost] += 1

broj_poruka_po_id = {
    can_id: sum(brojac.values())
    for can_id, brojac in vrijednosti_po_id.items()
}

ukupno_prisutnih = sum(broj_poruka_po_id.values())
ukupno_nula = sum(brojac[0] for brojac in vrijednosti_po_id.values())
ukupni_udio_nula = 100 * ukupno_nula / ukupno_prisutnih

# Prvi pregled: biramo ID-eve s najviše poruka koje sadrže peti bajt.
najcesci_id = sorted(
    broj_poruka_po_id,
    key=lambda can_id: (-broj_poruka_po_id[can_id], can_id),
)[:10]

print("\nKontrola ukupnih rezultata")
print(f"Poruke sa prisutnim DATA[4]: {ukupno_prisutnih}")
print(f"Poruke u kojima je DATA[4] = 00: {ukupno_nula}")
print(f"Udio nula među prisutnim vrijednostima: {ukupni_udio_nula:.2f} %")

print("\nDeset najčešćih CAN ID-eva među porukama koje sadrže DATA[4]")
print("CAN ID | Broj poruka | Različitih vrijednosti | Mod (HEX) | Udio moda | Udio nula")

udjeli_nula = []

for can_id in najcesci_id:
    brojac = vrijednosti_po_id[can_id]
    broj_poruka = broj_poruka_po_id[can_id]
    mod, broj_pojavljivanja_moda = brojac.most_common(1)[0]

    udio_moda = 100 * broj_pojavljivanja_moda / broj_poruka
    udio_nula = 100 * brojac[0] / broj_poruka
    udjeli_nula.append(udio_nula)

    print(
        f"{can_id:>6} | {broj_poruka:>11} | {len(brojac):>21} | "
        f"{mod:>9X} | {udio_moda:>8.2f}% | {udio_nula:>8.2f}%"
    )

# Drugi pregled: među svim ID-evima izdvajamo one s najviše nula.
najvise_nula = sorted(
    (can_id for can_id, brojac in vrijednosti_po_id.items() if brojac[0] > 0),
    key=lambda can_id: (-vrijednosti_po_id[can_id][0], can_id),
)[:5]

print("\nPet CAN ID-eva s najvećim brojem zabilježenih nula")
print("CAN ID | Broj nula | Udio u svim nulama")

zbir_nula_prvih_pet = 0

for can_id in najvise_nula:
    broj_nula = vrijednosti_po_id[can_id][0]
    zbir_nula_prvih_pet += broj_nula
    doprinos = 100 * broj_nula / ukupno_nula
    print(f"{can_id:>6} | {broj_nula:>9} | {doprinos:>17.2f}%")

print(
    f"Zajedno prvih pet: {zbir_nula_prvih_pet} nula "
    f"({100 * zbir_nula_prvih_pet / ukupno_nula:.2f}% svih nula)"
)

fig, ax = plt.subplots(figsize=(10, 5))
stubovi = ax.barh(najcesci_id, udjeli_nula, color="#24678a")
ax.invert_yaxis()
ax.axvline(
    ukupni_udio_nula,
    color="#a33a26",
    linestyle="--",
    label=f"Svi ID-evi ({ukupni_udio_nula:.2f} %)",
)
ax.bar_label(stubovi, fmt="%.1f %%", padding=4)
ax.set_xlim(0, 112)
ax.set_xticks(range(0, 101, 20))
ax.set_xlabel("Udio vrijednosti 00 među prisutnim petim bajtovima (%)")
ax.set_ylabel("CAN ID")
ax.set_title("Koliko često peti bajt ima vrijednost 00 kod deset najčešćih ID-eva?")
ax.legend(loc="lower center", bbox_to_anchor=(0.5, -0.32))
fig.tight_layout()

putanja = projekat / "z2_grafikon_2_data4_po_can_id.png"
fig.savefig(putanja, dpi=200, bbox_inches="tight")
print(f"\nSačuvan grafikon: {putanja.name}")
plt.show()