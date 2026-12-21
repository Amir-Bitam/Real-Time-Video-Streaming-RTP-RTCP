# Rendez-vous d'intégration

## Matériel et préparation

- Deux PC, câble RJ45, adaptateur USB-Ethernet si nécessaire,
  alimentation, webcam fonctionnelle (filmer uniquement avec consentement).
- Mise à jour des deux branches, fusion dans main et même commit sur les PC.
- Vérifier `python check_env.py` et les tests de contrat sur les deux PC.
- Arrêter les anciens pairs de référence avant les scripts définitifs.

## Test progressif

1. Relier physiquement les deux PC par Ethernet. Relever les interfaces.
   Attribuer A 192.168.10.1 et B 192.168.10.2 avec masque 255.255.255.0.
   Pas de passerelle ni DNS nécessaires sur cette interface isolée.
   Si le sous-réseau est déjà utilisé, choisir un autre /24 commun et
   transmettre les deux adresses à chaque programme.
2. Vérifier le lien et `ping 192.168.10.2` depuis A (inverse depuis B).
   Un ping bloqué par le pare-feu n'est pas une preuve définitive de panne.
   Vérifier les routes et les règles de pare-feu entrantes UDP : 5000
   et 5001 sur B, 5005 sur A, limitées à la liaison / au pair.
   Ne pas désactiver le pare-feu global.
3. Démarrer Wireshark sur l'interface Ethernet (pas Wi-Fi). Filtre affichage :
   `udp.port == 5000 || udp.port == 5001 || udp.port == 5005`.
   Au besoin, Decode As RTP sur 5000 et RTCP sur 5001/5005.
4. Démarrer B en premier (90 s) puis A (60 s) sur la mire. Même run_id
   et mêmes métadonnées des deux côtés.
5. Vérifier vidéo fluide et paquets RTP A→B ; attendre plusieurs rapports
   périodiques RTCP, vérifier SR A→B et RR B→A. Si le RTP marche sans RTCP,
   inspecter les branches de session et le port 5005, ne pas inventer les stats.
6. Arrêter A puis B. Copier les CSV en conservant leurs fichiers distincts.
7. Refaire avec `--source webcam` (sur A ET B comme métadonnée) après
   consentement des personnes filmées. Réserver la caméra à un programme.
8. Effectuer le tableau d'expériences et sauvegarder des résultats réels.
9. Restaurer le réglage réseau précédent après l'essai si nécessaire.

## Diagnostic

| Symptôme | Vérification |
|---|---|
| Pas de réseau | câble, interface, IPv4/mask, routes, règles entrantes |
| Pas de vidéo | démarrer B d'abord, plugin/codec, caps RTP, port 5000, SPS/PPS |
| Pas de RR | session rtpbin, ports 5001 et 5005, caps RTCP, attendre rapports |
| Image figée après perte | comparer durée de récupération/GOP ; tester perte 0 |
| Échec du chargement de GStreamer | vérifier le Python du venv et le bundle Windows dans [le guide](INSTALLATION.md) |
| GI absent | Python sélectionné dans l'environnement compatible |
| Address already in use | ancien processus sur le même port local |
| FPS bas | commencer 320×240, source test, relever CPU et config réelle |

Si la fusion échoue : vérifier séparément A avec B de référence, puis B
avec A de référence, y compris sur Ethernet. Cela isole le côté en faute.
Ne pas conclure à un test final réussi sur localhost.
