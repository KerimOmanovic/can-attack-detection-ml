from pathlib import Path

import matplotlib.pyplot as plt


projekat = Path(__file__).resolve().parent if "__file__" in globals() else Path.cwd()

# Vrijednosti iz Tabele 22 u Z1: (prvi kvartil, medijan, treći kvartil), u ms.
razmaci = {
    "DoS": {
        "R": (0.238, 0.244, 0.258),
        "T": (0.245, 0.247, 0.492),
    },
    "Fuzzy": {
        "R": (0.237, 0.243, 0.261),
        "T": (0.224, 0.402, 0.892),
    },
    "Gear": {
        "R": (0.237, 0.243, 0.254),
        "T": (0.232, 0.329, 1.109),
    },
    "RPM": {
        "R": (0.238, 0.243, 0.253),
        "T": (0.226, 0.315, 1.058),
    },
}

fig, ax = plt.subplots(figsize=(9, 4.8))

for oznaka, naziv, boja, pomak in [
    ("R", "Redovne (R)", "#24678a", -0.13),
    ("T", "Ubačene (T)", "#b55225", 0.13),
]:
    for i, (snimak, grupe) in enumerate(razmaci.items()):
        q1, medijan, q3 = grupe[oznaka]
        y = i + pomak

        ax.hlines(y, q1, q3, color=boja, linewidth=3)
        ax.plot(
            medijan, y, marker="o", color=boja,
            label=naziv if i == 0 else None,
        )

ax.set_yticks(range(len(razmaci)), labels=list(razmaci))
ax.invert_yaxis()
ax.set_xlim(0, 1.2)
ax.set_xlabel("Vremenski razmak od prethodne poruke (ms)")
ax.set_title("Medijan i srednjih 50 % vremenskih razmaka prema oznaci poruke")
ax.grid(axis="x", alpha=0.25)
ax.legend()
fig.tight_layout()

putanja = projekat / "z2_grafikon_6_vremenski_razmak_i_flag.png"
fig.savefig(putanja, dpi=200, bbox_inches="tight")
print(f"Sačuvan grafikon: {putanja.name}")
plt.show()