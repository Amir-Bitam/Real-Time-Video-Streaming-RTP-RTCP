# Installation commune — à faire le premier jour

Les deux membres utilisent une version compatible de GStreamer 1.x
et les mêmes éléments : x264enc, rtph264pay, rtpbin, rtph264depay,
avdec_h264. Ne mélangez pas l'installation GStreamer MSVC avec le
Python UCRT64 de MSYS2. Notez les versions réelles des deux postes.

## Windows 64 bits (proposition : MSYS2 UCRT64)

1. Installer MSYS2 depuis https://www.msys2.org/ et ouvrir le terminal
   **MSYS2 UCRT64**, pas le terminal MSYS ni PowerShell pour les commandes pacman.
2. Mettre à jour avec `pacman -Syu`. Si MSYS2 demande de fermer la fenêtre,
   la rouvrir et relancer la mise à jour jusqu'à ce qu'elle soit terminée.
3. Installer les paquets de base dans ce même terminal :

```sh
pacman -S --needed mingw-w64-ucrt-x86_64-python mingw-w64-ucrt-x86_64-python-gobject mingw-w64-ucrt-x86_64-gstreamer mingw-w64-ucrt-x86_64-gst-plugins-base mingw-w64-ucrt-x86_64-gst-plugins-good mingw-w64-ucrt-x86_64-gst-plugins-bad mingw-w64-ucrt-x86_64-gst-plugins-ugly mingw-w64-ucrt-x86_64-gst-libav mingw-w64-ucrt-x86_64-gst-python
```

Pour l'analyse (optionnelle pour le streaming) :

```sh
pacman -S --needed mingw-w64-ucrt-x86_64-python-numpy mingw-w64-ucrt-x86_64-python-opencv mingw-w64-ucrt-x86_64-python-matplotlib
```

Si un nom de paquet change, vérifier avec `pacman -Ss <nom>` et la
documentation MSYS2. Ces dépendances se gèrent avec pacman, pas pip.
Dans VS Code, sélectionner le Python de UCRT64, typiquement
`C:\msys64\ucrt64\bin\python.exe`, et garder l'environnement UCRT64
pour exécuter le projet. Si la caméra ne s'ouvre pas, tester d'abord
la mire et vérifier les permissions caméra et le plugin de capture.

## Ubuntu / Debian

```sh
sudo apt update
sudo apt install python3 python3-gi python3-gst-1.0 gir1.2-gstreamer-1.0 gstreamer1.0-tools gstreamer1.0-plugins-base gstreamer1.0-plugins-good gstreamer1.0-plugins-bad gstreamer1.0-plugins-ugly gstreamer1.0-libav
sudo apt install python3-numpy python3-opencv python3-matplotlib
```

Utiliser le Python système (`python3` au lieu de `python` dans les exemples).
Si vous choisissez un venv, le créer avec le Python système et
`--system-site-packages` pour conserver gi. N'installez pas gi avec pip
au hasard. Dans le venv uniquement, les dépendances d'analyse peuvent
être installées avec `python -m pip install -r requirements.txt`.

## Vérification

```sh
python check_env.py
python -m unittest discover -s tests -v
python reference_peer.py sender --print-only
python reference_peer.py receiver --print-only
```

Puis démarrer le récepteur de référence et l'émetteur de référence
dans deux terminaux selon le README. Si une installation échoue,
résoudre le problème dès J1 ; ne pas repousser à l'intégration Ethernet.
Installer Wireshark depuis https://www.wireshark.org/ pour les captures
autorisées sur votre propre liaison de test.

Sources d'installation : https://pygobject.gnome.org/getting_started.html ,
https://gstreamer.freedesktop.org/download/ et https://packages.msys2.org/ .
Les instructions Windows/Linux sont proposées, pas validées sur vos PC.
