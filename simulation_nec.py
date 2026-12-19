"""Simulation d'une trame NEC classique, sans matériel."""
import argparse
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np

# Durées du protocole, en microsecondes.
SALVE = 562.5
SILENCE_0 = 562.5
SILENCE_1 = 1687.5
FREQ = 38_000


def bits_lsb(octet):
    return [(octet >> i) & 1 for i in range(8)]


def encoder(adresse, commande):
    octets = [adresse, adresse ^ 0xFF, commande, commande ^ 0xFF]
    bits = [bit for octet in octets for bit in bits_lsb(octet)]
    trame = [(1, 9000), (0, 4500)]
    for bit in bits:
        trame += [(1, SALVE), (0, SILENCE_1 if bit else SILENCE_0)]
    return trame + [(1, SALVE)]


def proche(duree, cible):
    return abs(duree - cible) <= 0.20 * cible


def decoder(trame):
    if len(trame) != 67 or not (
        trame[0][0] == 1 and proche(trame[0][1], 9000)
        and trame[1][0] == 0 and proche(trame[1][1], 4500)
        and trame[-1][0] == 1 and proche(trame[-1][1], SALVE)
    ):
        raise ValueError("Préambule ou fin invalide")

    bits = []
    for i in range(2, 66, 2):
        niveau, duree = trame[i]
        niveau_silence, silence = trame[i + 1]
        if niveau != 1 or niveau_silence != 0 or not proche(duree, SALVE):
            raise ValueError("Salve invalide")
        if proche(silence, SILENCE_0):
            bits.append(0)
        elif proche(silence, SILENCE_1):
            bits.append(1)
        else:
            raise ValueError("Silence invalide")

    octets = [
        sum(bits[k + i] << i for i in range(8))
        for k in range(0, 32, 8)
    ]
    if octets[0] ^ octets[1] != 0xFF or octets[2] ^ octets[3] != 0xFF:
        raise ValueError("Compléments incohérents")
    return octets, bits


def tracer(ax, segments, div=1000):
    t = np.r_[0, np.cumsum([duree for _, duree in segments])] / div
    niveaux = [niveau for niveau, _ in segments]
    ax.stairs(niveaux, t, baseline=None, color="#007f83", linewidth=1.8)
    ax.set_xlim(t[0], t[-1])
    ax.set_ylim(-0.18, 1.30)
    ax.set_yticks([0, 1])
    ax.set_yticklabels(["0", "1"])
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="x", alpha=.22)
    return t


def visualiser(trame, octets, bits):
    fig = plt.figure(figsize=(12, 4.65), facecolor="white")
    gs = fig.add_gridspec(2, 2, width_ratios=[2.2, 1], hspace=.66, wspace=.31)
    ax1 = fig.add_subplot(gs[0, :])
    t = tracer(ax1, trame)
    bornes = [0, 2, 18, 34, 50, 66, 67]
    noms = ["Préambule", f"Adresse 0x{octets[0]:02X}", f"~Adr. 0x{octets[1]:02X}",
            f"Cmd. 0x{octets[2]:02X}", f"~Cmd. 0x{octets[3]:02X}", ""]
    for idx, nom in enumerate(noms):
        a, b = t[bornes[idx]], t[bornes[idx + 1]]
        ax1.axvline(a, color="#536879", lw=.8, alpha=.65)
        ax1.text((a + b) / 2, 1.12, nom, ha="center", va="bottom", fontsize=11)
    ax1.axvspan(t[34], t[50], color="#ffbf69", alpha=.22)
    ax1.set_title("Trame complète : enveloppe OOK", loc="left", fontsize=13, weight="bold")
    ax1.set_xlabel("Temps (ms)", labelpad=1)

    ax2 = fig.add_subplot(gs[1, 0])
    commande = trame[34:50]
    t2 = tracer(ax2, commande)
    for i, bit in enumerate(bits[16:24]):
        a, b = t2[2*i], t2[2*i+2]
        ax2.axvspan(a, b, color="#ffbf69" if bit else "#d8efed", alpha=.28)
        ax2.text((a+b)/2, 1.12, str(bit), ha="center", va="bottom", weight="bold", fontsize=12)
    ax2.set_title("Zoom commande (LSB en premier)", loc="left", fontsize=13, weight="bold")
    ax2.set_xlabel("Temps relatif (ms)", labelpad=1)

    ax3 = fig.add_subplot(gs[1, 1])
    # Porteuse carrée pendant une salve (rapport cyclique illustratif 50 %).
    t3 = np.arange(0, 130, .1)
    porteuse = ((t3 * FREQ / 1e6) % 1 < .5).astype(int)
    ax3.plot(t3, porteuse, drawstyle="steps-post", color="#007f83", lw=1.6)
    ax3.set_title("Zoom porteuse : 38 kHz", loc="left", fontsize=13, weight="bold")
    ax3.set(xlabel="Temps (µs)", yticks=[0, 1], ylim=(-.18, 1.3), xlim=(0, 130))
    ax3.spines[["top", "right"]].set_visible(False)
    ax3.grid(axis="x", alpha=.22)
    fig.subplots_adjust(left=.055, right=.975, top=.91, bottom=.12)
    return fig


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--adresse", type=lambda s: int(s, 0), default=0x10)
    parser.add_argument("--commande", type=lambda s: int(s, 0), default=0x04)
    parser.add_argument("--sans-fenetre", action="store_true")
    args = parser.parse_args()
    if not all(0 <= x <= 255 for x in (args.adresse, args.commande)):
        parser.error("Les octets doivent être compris entre 0 et 255.")
    trame = encoder(args.adresse, args.commande)
    octets, bits = decoder(trame)
    print(f"Adresse décodée    : 0x{octets[0]:02X}")
    print(f"Commande décodée   : 0x{octets[2]:02X} ({octets[2]:08b})")
    print(f"Complément commande: 0x{octets[3]:02X}")
    print("Contrôle : trame valide")
    # Simuler une erreur sur le premier bit de la commande, sans changer son complément.
    perturbee = trame.copy()
    perturbee[35] = (0, SILENCE_0 if perturbee[35][1] == SILENCE_1 else SILENCE_1)
    try:
        decoder(perturbee)
    except ValueError as erreur:
        print(f"Test d'erreur : trame rejetée ({erreur})")
    else:
        raise RuntimeError("Le test d'intégrité a échoué")
    fig = visualiser(trame, octets, bits)
    sortie = Path(__file__).with_name("resultat_nec.png")
    fig.savefig(sortie, dpi=160)
    print(f"Graphique enregistré : {sortie.name}")
    if not args.sans_fenetre:
        plt.show()
    plt.close(fig)


if __name__ == "__main__":
    main()
