# Outil de dimensionnement GSM

Projet d'Ingénierie des réseaux (Master 2 SRT, ESP / UCAD), encadré par le Dr FALL.

Cet outil estime les ressources nécessaires pour déployer un réseau GSM sur une zone donnée : nombre de sites, canaux de trafic et émetteurs-récepteurs (TRX). Il se lance dans le navigateur avec une interface simple : on saisit les paramètres, on clique sur **Calculer**, et on obtient les résultats, des graphiques et un export CSV.

## Ce que fait l'outil

Le dimensionnement répond à deux questions :

1. **Couverture** : combien de sites faut-il pour que le signal couvre toute la zone ?
2. **Capacité** : combien de sites faut-il pour écouler le trafic de tous les abonnés ?

Le nombre final de sites est le **plus grand des deux** résultats. L'outil indique aussi si le réseau est limité par la couverture ou par la capacité.

### Méthode de calcul

| Étape | Méthode |
|---|---|
| Bilan de liaison | MAPL montant et descendant, le plus faible est retenu |
| Propagation | Okumura-Hata (GSM 900), COST 231-Hata (GSM 1800), corrections urbain / suburbain / rural |
| Rayon de cellule | Obtenu en inversant le modèle de propagation à partir du MAPL |
| Surface d'un site | 1,95 R² (3 secteurs) ou 2,6 R² (1 secteur) |
| Trafic | Abonnés × trafic par abonné (en Erlang) |
| Canaux | 8 intervalles par TRX, moins le BCCH et le SDCCH |
| Capacité d'un secteur | Formule d'Erlang B, inversée par dichotomie |
| Fréquences | Porteuses de 200 kHz, réparties selon le motif de réutilisation K |

## Paramètres à saisir

- **Zone et abonnés** : surface (km²), population, taux de pénétration, trafic par abonné, type de zone (urbain, suburbain, rural).
- **Radio** : fréquence (900 ou 1800 MHz), hauteurs d'antenne, puissances, gains, pertes, sensibilités et marges du bilan de liaison.
- **Fréquences et capacité** : bande allouée (MHz), motif de réutilisation K, nombre de secteurs, taux de blocage (GoS), slots de signalisation.

## Résultats fournis

MAPL, rayon de cellule, surface d'un site, nombre de sites pour la couverture et pour la capacité, nombre final de sites, TRX par secteur et au total. Deux graphiques sont affichés (courbes d'Erlang B, comparaison couverture / capacité) et les résultats peuvent être exportés en CSV.

## Exemple

Avec les valeurs par défaut (200 km², 100 000 habitants, pénétration 60 %, 25 mErl par abonné, GSM 900, bande de 5 MHz, K = 12, 3 secteurs, GoS 2 %) :

| Résultat | Valeur |
|---|---|
| MAPL retenu | 128 dB |
| Rayon de cellule | 1,11 km |
| Sites (couverture) | 84 |
| Sites (capacité) | 61 |
| Sites finaux | 84 (limité par la couverture) |
| TRX au total | 504 |

## Structure du projet

```
projet_gsm/
  gsm_calc.py          moteur de calcul (formules)
  app.py               interface Streamlit
  test_gsm_calc.py     tests unitaires
  requirements.txt     bibliothèques à installer
```

Le moteur de calcul est séparé de l'interface : on peut tester les formules sans ouvrir l'application.

## Installation

Il faut Python 3.10 ou plus. Dans un terminal, dans le dossier du projet :

```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

Sous Linux ou macOS, l'activation se fait avec `source venv/bin/activate`.

## Lancement

```
python -m streamlit run app.py
```

L'application s'ouvre dans le navigateur sur http://localhost:8501. Tout se passe sur l'ordinateur, rien n'est envoyé sur Internet.

## Tests

```
pytest -v
```

Les 4 tests vérifient la formule d'Erlang B, la capacité d'un secteur, le nombre de canaux nécessaires et le calcul des canaux de trafic.

## Limites

- Le modèle de Hata est empirique (quelques dB d'écart avec la réalité) et fiable surtout au-delà de 1 km de rayon.
- Le trafic est supposé uniforme sur toute la zone.
- Seule la voix est dimensionnée (pas de GPRS / EDGE).
- Les liaisons entre stations de base et contrôleur ne sont pas dimensionnées.

## Auteur

Mame Bousso Diene - Master 2 SRT ESP / UCAD 2026/2027