# Contrat partagé v1 — à figer avant les branches

## Réseau et format

| Propriété | Valeur |
|---|---|
| Topologie | A émet, B reçoit, RTCP dans les deux sens |
| Mode local | A = B = 127.0.0.1 |
| Mode Ethernet | A = 192.168.10.1, B = 192.168.10.2, /24 |
| Destination RTP | B UDP 5000 |
| Destination RTCP de A | B UDP 5001 |
| Destination RTCP de B | A UDP 5005 |
| Session rtpbin | 0 |
| Codec / format | H.264 AVC, RTP RFC 6184 |
| Payload type | 96 (dynamique ; même mapping aux deux bouts) |
| Horloge RTP | 90 000 Hz |
| MTU RTP | 1200 octets (en-tête RTP inclus) |
| SPS/PPS | Réinsérer à chaque IDR (config-interval=-1) |
| Source initiale | Mire test, webcam seulement sur demande |
| Format initial | I420, 640 × 480, 30 FPS |
| Débit x264 | 1000 kbit/s cible, non garanti |
| GOP | key-int-max=30 (intervalle maximal, pas strictement fixe) |
| B-frames | 0 pour le mode faible latence |
| Jitter buffer | 50 ms initialement |

La source des paquets UDP peut utiliser un port éphémère.
Les ports indiqués sont les ports d'écoute/de destination.
RTP et RTCP sont gérés par GStreamer, sans en-têtes JSON ou
protocole spécifique ajouté. Le même `config.py` reste la référence.

## Interfaces Python

- `config.parse_args(role, argv=None) -> Settings` : parsing commun.
- `build_pipeline(settings) -> str` : description GStreamer du rôle.
- `prepare_metrics(pipeline, Gst) -> sample` : branchement des probes avant PLAYING.
- `sample(interval_s) -> dict` : seulement les clés de `metrics.METRIC_FIELDS`.
- `gst_common.run_pipeline(...)` : exécute, appelle sample et écrit les mesures.
- Les noms d'éléments définis dans les docstrings de sender/receiver
  servent à récupérer les pads via get_by_name. Choisir `identity name=...`
  comme point de mesure lorsque nécessaire.

### A : connexions de session

- Capture -> x264enc -> h264parse -> rtph264pay -> session.send_rtp_sink_0.
- session.send_rtp_src_0 -> UDP vers B:5000.
- session.send_rtcp_src_0 -> UDP vers B:5001.
- UDP A:5005 (application/x-rtcp) -> session.recv_rtcp_sink_0.

### B : connexions de session

- UDP B:5000 (caps RTP de config.py) -> identity perte -> session.recv_rtp_sink_0.
- Sortie dynamique RTP de session -> rtph264depay -> h264parse
  -> avdec_h264 -> videoconvert -> sink.
- UDP B:5001 (application/x-rtcp) -> session.recv_rtcp_sink_0.
- session.send_rtcp_src_0 -> UDP vers A:5005.

Les rapports RTCP sont créés périodiquement par rtpbin (SR/RR et autres
types tels que SDES ; ce ne sont pas tous des SR/RR). Les sorties RTCP
utilisent sync=false async=false. Le pair de référence montre les liens
avec un pipeline minimal, que chacun doit comprendre et adapter.

## CSV commun

Chaque exécution écrit un fichier distinct dans results/, avec le même
run_id sur les deux PC et un suffixe UTC pour éviter les écrasements.
Le script logge toutes les secondes à partir d'une horloge monotone locale.
Les paramètres cibles doivent être passés identiques aux deux programmes
pour les essais comparés (répéter --source, --bitrate, etc. même si l'autre
rôle ne les utilise que pour les métadonnées).

| Champ de mesure | Définition |
|---|---|
| fps_actual | A : frames encodées/s ; B : frames décodées/s |
| rtp_packets_total | Compteur depuis démarrage, A envoi / B après simulation |
| rtp_bytes_total | Octets RTP (en-tête RTP compris, hors UDP/IP/Ethernet) |
| rtp_kbps | Delta rtp_bytes_total × 8 / interval_s / 1000 |
| encoded_bytes_total | A : octets H.264 avant paquetisation ; B : vide |
| encoded_kbps | Débit H.264 réellement mesuré ; B : vide |
| rtcp_sent_total / rtcp_received_total | Nombre de datagrammes RTCP (chaque datagramme peut contenir plusieurs rapports) |
| lost_packets_total | Valeur cumulative issue de la session RTP / rapport réel |
| loss_interval_percent | Pourcentage estimé sur un intervalle de réception, pas taux cible |
| jitter_ms | Jitter de réception RTP, unités converties en ms selon la source |
| rtt_ms | RTT calculé depuis RTCP quand disponible ; jamais latence vidéo |

Compter les buffers avec des probes positionnées après la perte simulée
côté B et avant le sink UDP côté A. Compter aussi chaque buffer d'une
éventuelle Gst.BufferList (pas seulement BUFFER). L'utilisation d'un
Lock évite les incohérences entre thread de streaming et échantillonnage.

FPS A : imposer un alignement H.264 AU après h264parse avant le probe.
Jitter RTCP exprimé en ticks RTP : ticks × 1000 / 90000.
Attention : certaines statistiques de jitterbuffer sont en nanosecondes,
vérifier la propriété utilisée. Consulter les stats de l'élément/session
dans votre version. Ne pas déduire la perte réseau d'un simple écart
entre deux numéros de séquence ; la réception peut être réordonnée.

Une métrique indisponible (y compris avant le premier rapport RTCP) reste
vide via None. Zéro signifie une mesure réelle de zéro. Ne jamais calculer
un temps de trajet à partir d'horloges de deux PC non synchronisées.
Voir les références dans le README et les définitions RFC 3550/6184.

Pendant le développement, les callbacks de mesure des squelettes retournent
un dictionnaire vide (avertissement explicite) pour permettre le premier
test de flux avant A4/B4. Ne pas présenter ces CSV comme des résultats.
