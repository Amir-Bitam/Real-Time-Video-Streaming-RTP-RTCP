# CM RTP Streaming

Transmission vidéo en direct de deux ordinateurs reliés par Ethernet,
avec H.264, RTP/UDP et RTCP. Projet Python / GStreamer.

> **État : base de travail pour un binôme.** La configuration, le contrat,
> le logger CSV, le lancement GStreamer, les tests du contrat et le pair de
> référence sont fournis. Les scripts étudiant `sender.py`, `receiver.py`,
> `quality.py` et `analyze_results.py` contiennent des TODO explicites.
> Ils ne constituent pas encore le projet final.

## Architecture

```text
Machine A : capture -> H.264 -> RTP/UDP --------> Machine B : RTP -> H.264 -> affichage
                              RTP : 5000
                              RTCP SR : 5001 -------->
                              RTCP RR : 5005 <--------
```

- Python : pilotage, métriques et expériences.
- GStreamer / PyGObject : capture, codec H.264, session RTP/RTCP, décodage.
- NumPy / OpenCV / Matplotlib : analyse complémentaire.
- Wireshark : vérification du réseau Ethernet et des vrais rapports RTCP.

Le flux vidéo est unidirectionnel ; RTCP circule dans les deux sens.
Le mode local utilise 127.0.0.1 et une mire synthétique par défaut.
La démonstration finale nécessite deux PC et un câble Ethernet.

## Installation sous Windows

Après avoir cloné le dépôt, ouvrez PowerShell à sa racine. Chaque membre
crée son environnement local avec CPython 3.12 x64 standard.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe check_env.py
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Sous Windows, `python -m pip install -r requirements.txt` dans le venv
lit automatiquement [constraints-windows.txt](constraints-windows.txt).
Ce fichier fixe le bundle officiel et ses dix composants à la version
1.28.9. Aucun fichier de `.vscode` n’est nécessaire.

Dans VS Code, sélectionnez
`.venv\Scripts\python.exe` dans VS Code. Dans les exemples ci-dessous,
`python` désigne ce même interpréteur. Si le venv est inactif, remplacez
`python` par `.\.venv\Scripts\python.exe` dans chaque terminal.

Le [guide d'installation](docs/INSTALLATION.md) détaille les essais Windows,
le dépannage et l'installation Ubuntu/Debian via les paquets système.

## Démarrer sans attendre son binôme

Dans deux terminaux séparés, démarrer d'abord le récepteur de référence :

```sh
python reference_peer.py receiver --duration 90
python reference_peer.py sender --duration 60
```

Une mire animée doit apparaître. Utiliser `--headless` sur le récepteur
pour décoder sans fenêtre. `--print-only` affiche la chaîne GStreamer
sans lancer de vidéo ni ouvrir de socket. Aucun CSV de mesures n'est
produit par le pair de référence. Une fois les étapes réseau implémentées,
les scripts peuvent être testés avant les métriques ; leurs callbacks
provisoires affichent un avertissement et laissent les mesures vides.

**A — développer l'émetteur :**

```sh
# Terminal 1
python reference_peer.py receiver --duration 90
# Terminal 2 (après avoir implémenté les TODO de sender.py)
python sender.py --duration 60 --run-id A_local
```

**B — développer le récepteur :**

```sh
# Terminal 1 (après avoir implémenté les TODO de receiver.py)
python receiver.py --duration 90 --run-id B_local
# Terminal 2
python reference_peer.py sender --duration 60
```

Pour éviter les conflits de ports, lancez un seul programme par rôle sur chaque PC.
Utiliser Ctrl+C pour une durée de 0 (continu) ou arrêter plus tôt.

## Test Ethernet (après implémentation)

Configurer A et B en 192.168.10.1/24 et 192.168.10.2/24 respectivement.
Voir [INTEGRATION.md](docs/INTEGRATION.md).

Sur B, d'abord :

```sh
python receiver.py --mode ethernet --source webcam --duration 90 --run-id ethernet_baseline
```

Sur A :

```sh
python sender.py --mode ethernet --source webcam --duration 60 --run-id ethernet_baseline
```

Pour un essai de perte de 5 %, ajouter `--drop-percent 5` à B (et aussi
à A pour consigner le même scénario, sans que A ne simule la perte).
Exécuter `python sender.py --help` et `python receiver.py --help` pour les options.

## Structure

| Fichier | Responsabilité |
|---|---|
| config.py | Paramètres / ports / caps / CLI communs |
| gst_common.py | Boucle et gestion GStreamer communes |
| metrics.py | Schéma et écriture CSV communs |
| sender.py | Capture, compression, envoi et statistiques (A) |
| receiver.py | Réception, décompression, affichage et statistiques (B) |
| quality.py | Analyse qualitative complémentaire (A) |
| analyze_results.py | Synthèse et graphiques (B) |
| reference_peer.py | Pair de test indépendant (commun, pas la solution finale) |
| check_env.py | Diagnostic des outils et plugins |
| tests/ | Tests du contrat et fixtures synthétiques |
| results/ | Résultats réels générés localement |
| docs/ | Répartition, contrat, installation, intégration et trame du rapport |

## Documentation

- [Répartition des tâches et planning](docs/REPARTITION.md)
- [Contrat technique](docs/CONTRAT.md)
- [Protocole d'expérience et rapport](docs/EXPERIENCES.md)
- [Intégration Ethernet](docs/INTEGRATION.md)

## Références

- [RFC 3550 : RTP et RTCP](https://www.rfc-editor.org/rfc/rfc3550)
- [RFC 6184 : RTP pour H.264](https://www.rfc-editor.org/rfc/rfc6184)
- [GStreamer rtpbin](https://gstreamer.freedesktop.org/documentation/rtpmanager/rtpbin.html)
- [GStreamer x264enc](https://gstreamer.freedesktop.org/documentation/x264/index.html)
- [GStreamer rtph264pay](https://gstreamer.freedesktop.org/documentation/rtp/rtph264pay.html)
- [GStreamer identity](https://gstreamer.freedesktop.org/documentation/coreelements/identity.html)
- [GStreamer pour Python](https://pypi.org/project/gstreamer-bundle/1.28.9/)
- [PyGObject](https://pygobject.gnome.org/getting_started.html)
- [OpenCV](https://docs.opencv.org/) · [NumPy](https://numpy.org/doc/) · [Matplotlib](https://matplotlib.org/stable/)
- Sujet officiel CM 2026/2027, TP4 JPEG, TP5 mouvement et TP6 résidu.

Le pair de référence s'inspire de l'exemple d'architecture RTP/RTCP de
la documentation rtpbin. Les étudiants doivent citer leurs outils et
comprendre chaque brique ; déclarer l'assistance reçue conformément à
la politique de l'établissement. Ne pas inclure de captures privées
ou de mesures fictives dans le dépôt public.
