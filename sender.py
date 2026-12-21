"""MEMBRE A — émetteur H.264/RTP et retour RTCP."""
from threading import Lock

from config import (
    B_FRAMES, PAYLOAD_TYPE, RTCP_CAPS, RTCP_RR_PORT, RTCP_SR_PORT,
    RTP_CAPS, RTP_MTU, RTP_PORT, SESSION_ID, Settings, parse_args,
)
from gst_common import run_pipeline


def build_capture(settings: Settings) -> str:
    """Normaliser la mire ou la webcam au format I420 demandé."""
    source = "videotestsrc is-live=true pattern=ball"
    if settings.source == "webcam":
        source = "autovideosrc"
    return (
        f"{source} ! videoconvert ! videoscale ! videorate ! "
        f"{settings.raw_caps} ! identity name=raw_frames"
    )


def build_encoder(settings: Settings) -> str:
    """Compresser en H.264 puis répartir les images en paquets RTP."""
    # H.264 code les images I sans référence et prédit les P à partir du passé.
    # Le GOP limite l'écart entre images clés. Sans images B, on évite le
    # délai de réordonnancement. Le débit en kbit/s reste une cible.
    return (
        f"x264enc tune=zerolatency speed-preset=ultrafast bitrate={settings.bitrate_kbps} "
        f"key-int-max={settings.gop} bframes={B_FRAMES} ! "
        # Une unité d'accès (AU) par image, avant la fragmentation RTP.
        "h264parse ! video/x-h264,alignment=au ! identity name=encoded_frames ! "
        # Répéter les paramètres SPS/PPS à chaque IDR pour reprendre le décodage.
        f"rtph264pay pt={PAYLOAD_TYPE} mtu={RTP_MTU} config-interval=-1"
    )


def build_pipeline(settings: Settings) -> str:
    """Envoyer la vidéo et les SR vers B, recevoir les RR sur A."""
    output = f"host={settings.receiver_ip} bind-address={settings.sender_ip} sync=false async=false"
    return (
        "rtpbin name=session "
        f"{build_capture(settings)} ! {build_encoder(settings)} ! "
        f"{RTP_CAPS} ! session.send_rtp_sink_{SESSION_ID} "
        f"session.send_rtp_src_{SESSION_ID} ! udpsink name=rtp_out port={RTP_PORT} {output} "
        f"session.send_rtcp_src_{SESSION_ID} ! udpsink name=rtcp_out port={RTCP_SR_PORT} {output} "
        f'udpsrc name=rtcp_in address={settings.sender_ip} port={RTCP_RR_PORT} '
        f'caps="{RTCP_CAPS}" ! session.recv_rtcp_sink_{SESSION_ID}'
    )


def prepare_metrics(pipeline, Gst):
    """Compter les buffers dans les threads de GStreamer et échantillonner les cumuls."""
    lock = Lock()
    totals = dict(encoded_frames=0, encoded_bytes_total=0, rtp_packets_total=0,
                  rtp_bytes_total=0, rtcp_sent_total=0, rtcp_received_total=0)
    previous = totals.copy()

    def count(_pad, info, name):
        # Une liste RTP peut contenir plusieurs paquets pour la même image.
        if info.type & Gst.PadProbeType.BUFFER_LIST:
            buffers = info.get_buffer_list()
            number = buffers.length()
            size = sum(buffers.get(i).get_size() for i in range(number))
        else:
            number = 1
            size = info.get_buffer().get_size()

        with lock:
            if name == "encoded_frames":
                totals["encoded_frames"] += number
                totals["encoded_bytes_total"] += size
            elif name == "rtp_out":
                totals["rtp_packets_total"] += number
                totals["rtp_bytes_total"] += size
            elif name == "rtcp_out":
                totals["rtcp_sent_total"] += number
            else:
                totals["rtcp_received_total"] += number
        return Gst.PadProbeReturn.OK

    mask = Gst.PadProbeType.BUFFER | Gst.PadProbeType.BUFFER_LIST
    for name, pad in (("encoded_frames", "src"), ("rtp_out", "sink"),
                      ("rtcp_out", "sink"), ("rtcp_in", "src")):
        pipeline.get_by_name(name).get_static_pad(pad).add_probe(mask, count, name)

    def sample(interval_s):
        nonlocal previous
        with lock:
            current = totals.copy()
        frames = current["encoded_frames"] - previous["encoded_frames"]
        encoded_bytes = current["encoded_bytes_total"] - previous["encoded_bytes_total"]
        rtp_bytes = current["rtp_bytes_total"] - previous["rtp_bytes_total"]
        previous = current
        return {
            "fps_actual": round(frames / interval_s, 2),
            "encoded_bytes_total": current["encoded_bytes_total"],
            "encoded_kbps": round(encoded_bytes * 8 / interval_s / 1000, 2),
            "rtp_packets_total": current["rtp_packets_total"],
            "rtp_bytes_total": current["rtp_bytes_total"],
            "rtp_kbps": round(rtp_bytes * 8 / interval_s / 1000, 2),
            "rtcp_sent_total": current["rtcp_sent_total"],
            "rtcp_received_total": current["rtcp_received_total"],
        }

    return sample


def main():
    settings = parse_args("sender")
    run_pipeline(build_pipeline(settings), settings, "sender", prepare_metrics)


if __name__ == "__main__":
    main()
