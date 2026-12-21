"""MEMBRE B — récepteur RTP, H.264, affichage et RTCP. Squelette à compléter."""
from config import Settings, parse_args
from gst_common import run_pipeline


def build_network(settings: Settings) -> str:
    """TODO B1 : rtpbin name=session (latency en ms), UDP RTP et SR sur B,
    RR vers A. Avant rtpbin, identity drop-probability (drop_percent / 100).
    Nommer 'rtp_in' APRÈS la perte simulée, 'rtcp_in' et 'rtcp_out'.
    """
    raise NotImplementedError("B1 : réception RTP/RTCP et pertes")


def build_decoder(settings: Settings) -> str:
    """TODO B2 : sortie dynamique de rtpbin session 0 vers rtph264depay,
    h264parse, avdec_h264, videoconvert puis affichage.
    Nommer 'decoded_frames' avant le sink; fakesink si --headless.
    """
    raise NotImplementedError("B2 : dépaquetisation et décodage")


def build_pipeline(settings: Settings) -> str:
    """TODO B3 : assembler B1 et B2. Attention aux caps RTP de config.
    rtpbin. permet le lien différé avec la sortie RTP dynamique.
    """
    raise NotImplementedError("B3 : assemblage du pipeline")


def prepare_metrics(pipeline, Gst):
    """TODO B4 : probes RTP, RTCP et images décodées avant PLAYING.
    Retourner sample(interval_s) -> dict avec clés de metrics.METRIC_FIELDS.
    FPS décodés, paquets/octets RTP reçus, RTCP envoyés/reçus.
    Lire les statistiques réelles rtpbin (perte, jitter), gérer démarrage,
    wrap-around et réordonnancement via la bibliothèque; None si indisponible.
    """
    print("ATTENTION : B4 non implémenté — CSV sans mesures réelles.")
    return lambda interval_s: {}


def main():
    settings = parse_args("receiver")
    try:
        run_pipeline(build_pipeline(settings), settings, "receiver", prepare_metrics)
    except NotImplementedError as exc:
        raise SystemExit(f"Squelette non terminé : {exc}")


if __name__ == "__main__":
    main()
