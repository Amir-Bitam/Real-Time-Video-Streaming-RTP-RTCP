# Protocole d'expérimentation et trame du rapport

Les valeurs proposées sont des conditions de test, non des consignes
chiffrées ou résultats du professeur. Le PDF impose l'évaluation de
la performance, de la compression et du comportement réseau dégradé.

## Minimum expérimental

Utiliser la même mire animée reproductible (ou scène aussi constante que
possible), 640×480/30 FPS, 50 ms de tampon, GOP max 30, débit cible 1000
kbit/s. Démarrer le récepteur d'abord, enregistrer environ 60 secondes
de flux stable par scénario. Exclure la période sans flux et documenter
le démarrage. Refaire au moins deux fois les essais principaux si possible.
Changer un facteur à la fois. Utiliser un run_id unique par répétition.

| ID exemple | Variations | Mesures attendues |
|---|---|---|
| baseline_r1 | Configuration de départ | FPS, débit, pertes, jitter, RTCP |
| bitrate250_r1 / bitrate2000_r1 | 250 / 2000 kbit/s | FPS, débit réel, qualité visible |
| gop5_r1 / gop60_r1 | GOP 5 / 60 | débit, fréquence des IDR, récupération |
| loss1_r1 / loss5_r1 | 1 / 5 % pertes RTP | pertes mesurées, fluidité, jitter, récupération |
| buffer20_r1 / buffer100_r1 | jitter buffer 20 / 100 ms | fluidité, compromis latence |
| webcam_r1 | Webcam (démonstration) | stabilité pendant l'essai |

Le paramètre drop-percent perd aléatoirement des paquets RTP **avant
rtpbin côté B**. C'est une simulation contrôlée, pas une dégradation
physique de tout Ethernet, ni de RTCP. Ne pas perturber un réseau tiers.
Les pertes réellement observées varient autour de la cible.

Débit H.264 réel = delta octets encodés × 8 / intervalle / 1000.
Débit brut théorique I420 = largeur × hauteur × 12 × FPS / 1000 kbit/s
(12 bits/pixel sans padding ; indiquer cette convention).
Gain (%) = 100 × (1 - débit compressé / débit brut).
Un débit cible n'est jamais un débit mesuré. Une capture Wireshark des
rapports SR/RR permet de compléter ou vérifier les statistiques incomplètes.
Ne pas présenter les CSV provisoires sans mesures comme des résultats.
Pour latence de bout en bout : filmer un chronomètre et comparer son
affichage simultanément sur la source et B (incertitude à documenter).
Le RTT RTCP n'est pas cette latence. PSNR facultatif sur frames appariées.

## Rapport : trame à compléter après tests

1. Introduction : objectif, topologie et périmètre.
2. Étude des protocoles : Ethernet, UDP, RTP (en-tête, timestamp, numéro
   de séquence, SSRC), RTCP (SR, RR, perte, jitter, RTT).
3. Compression : MPEG/H.264, I/P/B, GOP, mouvement et résidu TP5/6,
   compression spatiale TP4, justification du codec, limites de réutilisation.
4. Architecture : schéma A/B, ports, caps, étapes de chaque pipeline ;
   ce que GStreamer fait et ce que vos scripts implémentent.
5. Résultats : matériels/versions, conditions, métriques, tableaux,
   captures Wireshark et graphiques avec unités ; interprétation.
6. Limites et améliorations : latence, qualité, perte, éventuelle
   adaptation automatique, comparaison du GOP.
7. Conclusion, bibliographie, lien GitHub et commandes de reproduction.

Aucune limite de pages chiffrée n'a été donnée au Meet (10:55).
Le sujet n'impose pas de durée minimum/maximum chiffrée.
La démonstration réelle sur Ethernet et la justification des choix sont
essentielles. Les dates exactes restent à confirmer avec les enseignants.
