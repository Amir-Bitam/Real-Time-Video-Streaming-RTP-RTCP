# Répartition du binôme

## Membre A — Émission + compression (branche feature/sender)

**Fichiers sous ta responsabilité : sender.py, quality.py.**

1. A1 — Capture : mire, puis webcam, conversion I420 et FPS/résolution.
   Comprendre pourquoi le format brut doit être adapté au codec.
2. A2 — Compression H.264 : x264enc, h264parse, rtph264pay ; contrôler
   débit, GOP et B-frames ; expliquer I/P/B, prédiction et résidu (TP5/6).
   Mesurer le débit réel, le FPS encodé et, si possible, les tailles des AU.
3. A3 — Emission RTP et RTCP : pipeline complet A, envoi vers B et
   réception du RR, en utilisant la session rtpbin fournie par GStreamer.
4. A4 — Statistiques : probes, compteur RTP/RTCP, débit vidéo réel et
   écriture CSV avec les champs communs. Contrôler l'existence des RR.
5. A5 — Analyse compression : reproduire les essais de débits et GOP
   contre le récepteur de référence. Option : MSE/PSNR sur deux images
   réellement appariées (quality.py) ou visualisation de résidu TP6.
6. Rapport : MPEG/H.264, GOP, détails du pipeline A, choix du codec et
   analyse des expériences de compression.

**Critère avant rendez-vous :** le récepteur de référence affiche une
mire puis la webcam de ton émetteur, sans le receiver.py de B, avec
des paramètres modifiables et des statistiques mesurées.

## Membre B — Réception + réseau (branche feature/receiver)

**Fichiers sous ta responsabilité : receiver.py, analyze_results.py.**

1. B1 — Réception : caps RTP H.264 de config, rtpbin, jitter buffer,
   RTCP SR entrant et RR sortant ; pertes simulées uniquement sur le
   flux de test RTP reçu.
2. B2 — Dépaquetisation/décodage : relier la sortie RTP dynamique,
   décoder en H.264 et afficher (ou fakesink pour mode headless).
3. B3 — Assemblage : pipeline B complet, gestion d'un démarrage avant A
   et reprise à la prochaine IDR si des paquets importants ont disparu.
4. B4 — Statistiques : FPS décodé, débit, compteurs RTP/RTCP,
   perte et jitter (utiliser statistiques GStreamer/RTCP).
5. B5/B6 — Analyse des CSV : regroupements et graphiques. Commencer
   avec les fichiers de tests/fixtures (fictifs), puis CSV du récepteur
   contre la mire de référence. Les vraies données A seront ajoutées J3.
6. Rapport : RTP/RTCP/UDP, Ethernet, pipeline B, métriques réseau et
   résultats de pertes/jitter buffer.

**Critère avant rendez-vous :** ton récepteur lit une mire H.264 du
reference_peer.py sans le sender.py de A, produit son CSV et émet des
rapports RTCP. La perte simulée est configurable.

## Commun : figer, puis ne plus toucher seul

config.py, metrics.py, gst_common.py, reference_peer.py, check_env.py,
requirements.txt et tests/test_contract.py définissent le socle commun.
Toute modification de leurs interfaces doit être validée par les deux,
puis fusionnée avant de continuer. Ne pas modifier les fichiers de l'autre.

Créer un dépôt GitHub à partir du contenu de l'archive (hors fichiers
privés et résultats locaux). Un membre crée le dépôt et ajoute l'autre.
À partir du même commit initial, chacun crée sa branche :
```sh
# Membre A
git switch -c feature/sender
# Membre B, dans SON clone
git switch -c feature/receiver
```
Chacun commit uniquement ses fichiers puis pousse sa branche.
Prévoir deux pull requests vers main ; ne pas fusionner du code en erreur.
Aucun compte ni dépôt GitHub n'est créé automatiquement par cette archive.

## Planning (rendez-vous dans trois jours)

| | A | B | Vérification commune |
|---|---|---|---|
| J1 | Installer, faire capture + encodage, tester mire | Installer, analyser rtpbin, décoder mire de référence | check_env OK chez les deux ; pair de référence local |
| J2 | A3 transport + A4 compteurs, essai GOP/débit | B1-B4 réception, RTCP, perte et CSV | Chacun teste contre le pair de référence, transmet son état |
| J3 (rendez-vous) | Fusion A, préparer webcam et contrôle | Fusion B, préparer Wireshark et analyse | Test Ethernet, vérifier SR/RR, recueillir mesures |

Prioriser A1-A4 et B1-B4. PSNR, graphiques sophistiqués et modes
pédagogiques sont secondaires tant que le flux et RTCP ne fonctionnent pas.
Le soir de J2, chacun fournit : commit, commande de lancement testée,
capture de preuve locale et liste des problèmes restants.
