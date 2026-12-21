# Installer et vérifier le projet

## Windows x64 avec Python 3.12 et PowerShell

Chaque membre clone le dépôt sur son PC, ouvre sa racine dans VS Code
et lance PowerShell dans ce dossier. Vérifiez que `requirements.txt` et
`constraints-windows.txt` sont présents. Utilisez le Python 3.12 x64 standard de
[python.org](https://www.python.org/downloads/windows/).

### 1. Créer l’environnement et installer les dépendances

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
```

Si `py` est introuvable, vérifiez `python --version`. Si le résultat est
Python 3.12, utilisez `python -m venv .venv` pour la première commande.
Si vous aviez déjà un environnement créé avec un autre Python, conservez-le
à part et créez un environnement vierge pour ce projet.

Une fois le venv activé, la commande `python -m pip install -r requirements.txt`
suffit pour installer les dépendances. L’option `-c` dans `requirements.txt`
charge automatiquement [constraints-windows.txt](../constraints-windows.txt).
Sous Windows, ce fichier fixe les onze distributions GStreamer à 1.28.9,
y compris le bundle, les bibliothèques, les plugins et les liaisons Python.
Le bundle seul permettrait à pip de choisir des correctifs plus récents.
NumPy, OpenCV et Matplotlib conservent leurs plages de versions.

Le clone contient tout le nécessaire pour cette installation. Ne copiez
ni `.venv` ni `.vscode` depuis l’autre PC. Évitez de mélanger les DLL
du bundle avec celles d’une autre installation de GStreamer.

### 2. Sélectionner Python dans VS Code

Ouvrez la palette avec Ctrl+Maj+P, choisissez **Python: Select Interpreter**
puis `.venv\Scripts\python.exe` dans le dossier du projet. Ouvrez un nouveau
terminal. Les exemples Windows ci-dessous utilisent le chemin explicite de
Python. Ils fonctionnent aussi si PowerShell bloque l'activation du venv.

### 3. Contrôler le démarrage

```powershell
.\.venv\Scripts\python.exe check_env.py
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Le diagnostic affiche le chemin du Python, la version de GStreamer,
les plugins manquants et l'état des modules d'analyse. Il construit
les deux pipelines sans lancer la caméra ni envoyer de trafic. Le code
de sortie vaut 1 si GStreamer ou un composant de streaming manque.
Un module d'analyse manquant déclenche un avertissement. Les tests unitaires
vérifient le contrat et le démarrage simulé. Passez ensuite à l'essai vidéo.

### 4. Tester la mire sur un seul PC

Dans deux terminaux ouverts à la racine du projet, lancez d'abord le
récepteur puis, dans les quelques secondes qui suivent, l'émetteur.

**Terminal 1 — réception**

```powershell
.\.venv\Scripts\python.exe reference_peer.py receiver --duration 40
```

**Terminal 2 — émission**

```powershell
.\.venv\Scripts\python.exe reference_peer.py sender --duration 20
```

Une balle en mouvement doit apparaître dans une fenêtre pendant l'envoi.
Chaque membre peut réaliser ce test seul. Les programmes de référence
fonctionnent indépendamment des TODO de `sender.py` et `receiver.py`.
Ils utilisent l'API Python de GStreamer et n'ont besoin d'aucun exécutable
GStreamer dans le PATH. Pour confirmer les rapports SR et RR, voir
[le guide d’intégration](INTEGRATION.md). L'image seule valide le chemin vidéo.

### Dépannage rapide

| Symptôme | Action |
|---|---|
| `No matching distribution` | Vérifier Python 3.12 x64 standard et la version de pip. Relancer la commande d'installation dans le venv. |
| `No module named gi` | Comparer l'interpréteur de VS Code à celui indiqué par le diagnostic. Vérifier le bundle avec `.\.venv\Scripts\python.exe -m pip show gstreamer-bundle`. |
| DLL ou plugin introuvable | Ouvrir un PowerShell standard sans variables personnalisées GST_PLUGIN_PATH ou GI_TYPELIB_PATH héritées. Vérifier le venv avec `pip check` via son Python. |
| `x264enc`, `avdec_h264` ou `rtpbin` absent | Vérifier le bundle complet dans un venv propre. Conserver la sortie de `check_env.py` si l'erreur persiste. |
| Pas de fenêtre | Démarrer B avant A, retirer `--headless`, vérifier que les deux terminaux visent le même dossier et fermer les anciens pairs. |

Si vous utilisez déjà une installation fonctionnelle, vous pouvez la garder
et vérifier les deux pipelines avec `check_env.py`. Ne versionnez pas le dossier
`.venv`. Il est exclu par le fichier `.gitignore`.

## Ubuntu et Debian

Le bundle et ses contraintes Windows sont ignorés sous Linux. Utilisez les paquets de votre
distribution pour GStreamer et son interface Python.

```sh
sudo apt update
sudo apt install python3 python3-venv python3-gi python3-gst-1.0 gir1.2-gstreamer-1.0 gstreamer1.0-plugins-base gstreamer1.0-plugins-good gstreamer1.0-plugins-bad gstreamer1.0-plugins-ugly gstreamer1.0-libav gstreamer1.0-x
sudo apt install python3-numpy python3-opencv python3-matplotlib
/usr/bin/python3 check_env.py
/usr/bin/python3 -m unittest discover -s tests -v
```

Pour les deux commandes de la mire, remplacez le chemin Windows par
`/usr/bin/python3`. Si vous souhaitez isoler les dépendances Python, utilisez
`/usr/bin/python3 -m venv --system-site-packages .venv` afin de garder l'accès
aux modules système, puis lancez les scripts avec `.venv/bin/python`.

## Références

- [GStreamer pour Windows et installation avec pip](https://gstreamer.freedesktop.org/download/)
- [Distribution Python officielle de GStreamer 1.28.9](https://pypi.org/project/gstreamer-bundle/1.28.9/)
- [Documentation PyGObject](https://pygobject.gnome.org/getting_started.html)
- [Wireshark pour la vérification sur Ethernet](https://www.wireshark.org/)
