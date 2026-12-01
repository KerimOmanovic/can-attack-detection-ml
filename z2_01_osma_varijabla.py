import csv
from pathlib import Path

folder = Path(__file__).parent / "Car-Hacking Dataset"
datoteka = folder / "DoS_dataset.csv"

with datoteka.open(encoding="utf-8-sig", newline="") as ulaz:
    poruka = next(csv.reader(ulaz))

dlc = int(poruka[2])
nazivi_polja = ["Timestamp", "CAN ID", "DLC"]
nazivi_polja.extend(f"DATA[{i}]" for i in range(dlc))
nazivi_polja.append("Flag")

print("Prva CAN poruka iz datoteke DoS_dataset.csv")
print(f"{'Pozicija':<10}{'Polje':<12}{'Vrijednost'}")

for pozicija, (naziv, vrijednost) in enumerate(
        zip(nazivi_polja, poruka, strict=True), start=1
):
    print(f"{pozicija:<10}{naziv:<12}{vrijednost}")