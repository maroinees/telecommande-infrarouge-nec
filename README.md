# Télécommande infrarouge : simulation du protocole NEC

Mini-projet de transmission numérique, ENSA Safi, GTR4  
Yasser BENNAS et Marouane ESSABIR

Le programme construit une trame NEC classique de 32 bits, décode les durées de son enveloppe et contrôle les deux octets complémentaires. Le graphique montre la trame, les huit bits de la commande et une vue de la porteuse à 38 kHz. Aucun matériel infrarouge n'est nécessaire.

![Trame NEC, commande 0x04 et porteuse](resultat_nec.png)

## Exécution

Avec Python 3.10 ou plus récent, ouvrir un terminal dans le dossier du projet.

```bash
python -m pip install -r requirements.txt
python simulation_nec.py
```

Sous Windows, remplacer au besoin `python` par `py`. Pour exécuter sans fenêtre graphique ou changer les octets (0 à 255) :

```bash
python simulation_nec.py --adresse 0x10 --commande 0x04 --sans-fenetre
```

Chaque exécution remplace `resultat_nec.png` dans le dossier du script.

## Exemple et interprétation

L'adresse 0x10 et la commande 0x04 donnent les quatre octets 10 EF 04 FB en hexadécimal. Les bits de chaque octet partent du poids faible. Pour 0x04, le troisième silence est long. La commande est un exemple sans affectation universelle à une touche.

Le décodeur accepte un écart de ±20 % autour des durées nominales. Il lit une liste de couples (niveau de l'enveloppe, durée en microsecondes). La porteuse est tracée séparément. Le programme ne pilote pas de diode et ne mesure pas de signal physique.

## Tests

```bash
python -m unittest -v
```

Les six tests vérifient l'exemple, les 65 536 couples adresse-commande, les erreurs isolées à chacune des 32 positions pour la trame exemple, une double erreur non détectée, les durées et la synchronisation. La validation des compléments détecte une erreur isolée mais laisse passer deux inversions au même rang dans deux octets complémentaires.

## Références

- [Vishay, Data Formats for IR Remote Control](https://www.vishay.com/docs/80071/dataform.pdf)
- [Arduino-IRremote, implémentation du protocole NEC](https://github.com/Arduino-IRremote/Arduino-IRremote/blob/master/src/ir_NEC.hpp)
