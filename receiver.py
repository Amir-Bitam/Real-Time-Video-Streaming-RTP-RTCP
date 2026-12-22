"""MEMBRE B — réception RTP/RTCP, décodage H.264 et mesures réseau."""
from threading import Lock

from config import (
    RTCP_CAPS, RTCP_RR_PORT, RTCP_SR_PORT, RTP_CAPS, RTP_PORT,
    SESSION_ID, Settings, parse_args,
)
from gst_common import run_pipeline


def build_network(settings: Settings) -> str:
    """Simuler des pertes uniquement sur la vidéo, avant le tampon de réception."""
    return (
        f"rtpbin name=session latency={settings.buffer_ms} drop-on-latency=true do-lost=true "
        f'udpsrc address={settings.receiver_ip} port={RTP_PORT} caps="{RTP_CAPS}" ! '
        f"identity drop-probability={settings.drop_percent / 100} ! "
        f"identity name=rtp_in ! session.recv_rtp_sink_{SESSION_ID} "
        f'udpsrc name=rtcp_in address={settings.receiver_ip} port={RTCP_SR_PORT} '
        f'caps="{RTCP_CAPS}" ! session.recv_rtcp_sink_{SESSION_ID} '
        f"session.send_rtcp_src_{SESSION_ID} ! udpsink name=rtcp_out "
        f"host={settings.sender_ip} port={RTCP_RR_PORT} bind-address={settings.receiver_ip} "
        "sync=false async=false"
    )


def build_decoder(settings: Settings) -> str:
    """Attendre une image clé après une perte signalée par le tampon."""
    sink = "fakesink sync=true async=false" if settings.headless else "autovideosink sync=true"
    return (
        "rtph264depay wait-for-keyframe=true ! video/x-h264,alignment=au ! "
        f"h264parse ! avdec_h264 ! videoconvert ! identity name=decoded_frames ! {sink}"
    )


def build_pipeline(settings: Settings) -> str:
    # La sortie RTP dynamique apparaît quand rtpbin identifie la source distante.
    return f"{build_network(settings)} session. ! {build_decoder(settings)}"


def prepare_metrics(pipeline, Gst):
    """Observer les entrées réseau et les images réellement décodées."""
    lock = Lock()
    totals = dict(decoded_frames=0, rtp_packets_total=0, rtp_bytes_total=0,
                  rtcp_sent_total=0, rtcp_received_total=0)
    previous = totals.copy()
    buffer = None
    previous_buffer = None
    previous_lost = 0
    lost_total = 0

    def new_buffer(_session, jitterbuffer, session_id, _ssrc):
        # Un seul émetteur vidéo. Chaque nouveau SSRC possède son propre tampon.
        nonlocal buffer
        if session_id == SESSION_ID:
            with lock:
                buffer = jitterbuffer

    pipeline.get_by_name("session").connect("new-jitterbuffer", new_buffer)

    def count(_pad, info, field):
        size = 0
        if info.type & Gst.PadProbeType.BUFFER_LIST:
            buffers = info.get_buffer_list()
            number = buffers.length()
            if field == "rtp_packets_total":
                size = sum(buffers.get(i).get_size() for i in range(number))
        else:
            number = 1
            if field == "rtp_packets_total":
                size = info.get_buffer().get_size()

        with lock:
            totals[field] += number
            totals["rtp_bytes_total"] += size
        return Gst.PadProbeReturn.OK

    mask = Gst.PadProbeType.BUFFER | Gst.PadProbeType.BUFFER_LIST
    for name, pad, field in (
        ("rtp_in", "src", "rtp_packets_total"),
        ("rtcp_in", "src", "rtcp_received_total"),
        ("rtcp_out", "sink", "rtcp_sent_total"),
        ("decoded_frames", "src", "decoded_frames"),
    ):
        pipeline.get_by_name(name).get_static_pad(pad).add_probe(mask, count, field)

    def sample(interval_s):
        nonlocal previous, previous_buffer, previous_lost, lost_total
        with lock:
            current = totals.copy()
            active_buffer = buffer

        packets = current["rtp_packets_total"] - previous["rtp_packets_total"]
        size = current["rtp_bytes_total"] - previous["rtp_bytes_total"]
        frames = current["decoded_frames"] - previous["decoded_frames"]
        previous = current

        loss = jitter = lost = None
        if active_buffer is not None:
            stats = active_buffer.get_property("stats")
            # GStreamer gère le réordonnancement et le bouclage des séquences.
            # Ne pas ajouter num-late aux pertes déjà déclarées par le tampon.
            missing = stats.get_value("num-lost")
            if active_buffer != previous_buffer or missing < previous_lost:
                previous_lost = 0
            delta = missing - previous_lost
            previous_buffer, previous_lost = active_buffer, missing
            lost_total += delta
            lost = lost_total
            if packets + delta:
                loss = round(100 * delta / (packets + delta), 3)
            if packets and stats.get_value("num-pushed"):
                jitter = stats.get_value("avg-jitter") / Gst.MSECOND

        return {
            "fps_actual": round(frames / interval_s, 2),
            "rtp_packets_total": current["rtp_packets_total"],
            "rtp_bytes_total": current["rtp_bytes_total"],
            "rtp_kbps": round(size * 8 / interval_s / 1000, 2),
            "rtcp_sent_total": current["rtcp_sent_total"],
            "rtcp_received_total": current["rtcp_received_total"],
            "lost_packets_total": lost,
            "loss_interval_percent": loss,
            "jitter_ms": jitter,
            "rtt_ms": None,
        }

    return sample


def main():
    settings = parse_args("receiver")
    run_pipeline(build_pipeline(settings), settings, "receiver", prepare_metrics)


if __name__ == "__main__":
    main()
