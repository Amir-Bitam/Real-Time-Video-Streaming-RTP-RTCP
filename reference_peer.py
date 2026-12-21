"""Outil de test indépendant (pas le code étudiant à remettre).
Lance le pair de référence GStreamer par CLI, même sans PyGObject.
Architecture adaptée de la documentation officielle rtpbin.
"""
import shlex
import shutil
import subprocess
import sys

from config import (
    B_FRAMES, PAYLOAD_TYPE, RTP_CAPS, RTP_MTU, RTP_PORT, RTCP_CAPS,
    RTCP_RR_PORT, RTCP_SR_PORT, Settings, parse_args,
)


def reference_sender(s: Settings) -> str:
    source = "videotestsrc is-live=true pattern=ball" if s.source == "test" else "autovideosrc"
    return (
        f"rtpbin name=session "
        f"{source} ! videoconvert ! videoscale ! videorate ! {s.raw_caps} ! "
        f"x264enc tune=zerolatency speed-preset=ultrafast bitrate={s.bitrate_kbps} "
        f"key-int-max={s.gop} bframes={B_FRAMES} ! h264parse ! "
        f"rtph264pay pt={PAYLOAD_TYPE} mtu={RTP_MTU} config-interval=-1 ! session.send_rtp_sink_0 "
        f"session.send_rtp_src_0 ! udpsink host={s.receiver_ip} port={RTP_PORT} "
        f"bind-address={s.sender_ip} sync=false async=false "
        f"session.send_rtcp_src_0 ! udpsink host={s.receiver_ip} port={RTCP_SR_PORT} "
        f"bind-address={s.sender_ip} sync=false async=false "
        f'udpsrc address={s.sender_ip} port={RTCP_RR_PORT} caps="{RTCP_CAPS}" ! session.recv_rtcp_sink_0'
    )


def reference_receiver(s: Settings) -> str:
    sink = "fakesink sync=true async=false" if s.headless else "autovideosink sync=true"
    return (
        f"rtpbin name=session latency={s.buffer_ms} drop-on-latency=true "
        f'udpsrc address={s.receiver_ip} port={RTP_PORT} caps="{RTP_CAPS}" ! '
        f"identity drop-probability={s.drop_percent / 100:.6f} ! session.recv_rtp_sink_0 "
        f"session. ! rtph264depay ! h264parse ! avdec_h264 ! videoconvert ! {sink} "
        f'udpsrc address={s.receiver_ip} port={RTCP_SR_PORT} caps="{RTCP_CAPS}" ! session.recv_rtcp_sink_0 '
        f"session.send_rtcp_src_0 ! udpsink host={s.sender_ip} port={RTCP_RR_PORT} "
        f"bind-address={s.receiver_ip} sync=false async=false"
    )


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    if not args or args[0] not in ("sender", "receiver"):
        print("Utilisation : python reference_peer.py sender|receiver [options] [--print-only]")
        return 0 if args == ["--help"] else 2
    role = args.pop(0)
    print_only = "--print-only" in args
    if print_only:
        args.remove("--print-only")
    settings = parse_args(f"reference {role}", args)
    desc = reference_sender(settings) if role == "sender" else reference_receiver(settings)
    print(desc, flush=True)
    if print_only:
        return 0
    executable = shutil.which("gst-launch-1.0")
    if executable is None:
        print("gst-launch-1.0 introuvable. Voir docs/INSTALLATION.md.", file=sys.stderr)
        return 1
    try:
        return subprocess.run([executable, "-e", *shlex.split(desc)],
                              timeout=settings.duration or None, check=False).returncode
    except subprocess.TimeoutExpired:
        print("Durée atteinte. Pair de référence arrêté.")
        return 0
    except KeyboardInterrupt:
        print("Pair de référence arrêté.")
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
