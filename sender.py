"""MEMBRE A — émetteur H.264/RTP et retour RTCP. Squelette à compléter."""
from config import Settings, parse_args
from gst_common import run_pipeline


def build_capture(settings: Settings) -> str:
    """TODO A1 : source test ou webcam, conversion I420, taille et FPS.
    Nommer un point de mesure 'raw_frames' après les caps.
    """
    raise NotImplementedError("A1 : capture et prétraitement")


def build_encoder(settings: Settings) -> str:
    """TODO A2 : x264enc (bitrate, key-int-max, bframes=0, faible latence),
    h264parse (alignment=au), point de mesure 'encoded_frames', rtph264pay.
    Ajouter le payload type/MTU de config et SPS/PPS à chaque IDR.
    """
    raise NotImplementedError("A2 : encodage et paquetisation")


def build_pipeline(settings: Settings) -> str:
    """TODO A3 : assembler A1 et A2, rtpbin name=session, session 0.
    RTP et RTCP SR vers B, RTCP RR entrant sur A. Voir docs/CONTRAT.md.
    Nommer les points de mesure 'rtp_out', 'rtcp_out', 'rtcp_in'.
    """
    raise NotImplementedError("A3 : transport RTP/RTCP")


def prepare_metrics(pipeline, Gst):
    """TODO A4 : installer des pad probes avant PLAYING; utiliser un Lock.
    Retourner sample(interval_s) -> dict avec clés de metrics.METRIC_FIELDS.
    FPS encodés, octets H264, octets/paquets RTP et RTCP cumulés.
    Facultatif : extraire du vrai RR le RTT et la perte; sinon None.
    """
    print("ATTENTION : A4 non implémenté — CSV sans mesures réelles.")
    return lambda interval_s: {}


def main():
    settings = parse_args("sender")
    try:
        run_pipeline(build_pipeline(settings), settings, "sender", prepare_metrics)
    except NotImplementedError as exc:
        raise SystemExit(f"Squelette non terminé : {exc}")


if __name__ == "__main__":
    main()
