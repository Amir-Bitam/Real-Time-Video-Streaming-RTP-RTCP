"""Contrat commun v1. Ne pas modifier seul : les deux programmes en dépendent."""
import argparse
import ipaddress
import re
from dataclasses import dataclass
from pathlib import Path

# Le mode local est le défaut : aucun paquet ne quitte le PC.
LOCAL_IP = "127.0.0.1"
SENDER_IP = "192.168.10.1"
RECEIVER_IP = "192.168.10.2"
NETMASK = "255.255.255.0"

# Ports de destination (UDP), pas ports source.
RTP_PORT = 5000       # A -> B
RTCP_SR_PORT = 5001   # A -> B
RTCP_RR_PORT = 5005   # B -> A
SESSION_ID = 0
PAYLOAD_TYPE = 96
CLOCK_RATE = 90000
RTP_MTU = 1200       # Octets, en-tête RTP inclus (hors UDP/IP).
RTP_CAPS = (
    f"application/x-rtp,media=video,encoding-name=H264,"
    f"clock-rate=(int){CLOCK_RATE},payload=(int){PAYLOAD_TYPE}"
)
RTCP_CAPS = "application/x-rtcp"

WIDTH, HEIGHT, FPS = 640, 480, 30
BITRATE_KBPS = 1000     # Cible, pas débit garanti.
GOP = 30               # Intervalle maximal entre images clés.
B_FRAMES = 0
BUFFER_MS = 50
SAMPLE_SECONDS = 1
DURATION_SECONDS = 60  # 0 signifie jusqu'à Ctrl+C.
RESULTS_DIR = Path(__file__).resolve().parent / "results"


@dataclass(frozen=True)
class Settings:
    mode: str
    sender_ip: str
    receiver_ip: str
    width: int
    height: int
    fps: int
    bitrate_kbps: int
    gop: int
    buffer_ms: int
    drop_percent: float
    source: str
    duration: int
    headless: bool
    run_id: str
    output_dir: Path

    @property
    def raw_caps(self) -> str:
        return (f"video/x-raw,format=I420,width={self.width},"
                f"height={self.height},framerate={self.fps}/1")


def parse_args(role: str, argv=None) -> Settings:
    """Même CLI pour le programme étudiant et le pair de référence."""
    p = argparse.ArgumentParser(description=f"CM — {role}")
    p.add_argument("--mode", choices=("local", "ethernet"), default="local")
    p.add_argument("--sender-ip", help="IPv4 de A (mode ethernet uniquement)")
    p.add_argument("--receiver-ip", help="IPv4 de B (mode ethernet uniquement)")
    p.add_argument("--width", type=int, default=WIDTH)
    p.add_argument("--height", type=int, default=HEIGHT)
    p.add_argument("--fps", type=int, default=FPS)
    p.add_argument("--bitrate", type=int, default=BITRATE_KBPS, help="kbit/s cible")
    p.add_argument("--gop", type=int, default=GOP)
    p.add_argument("--buffer-ms", type=int, default=BUFFER_MS)
    p.add_argument("--drop-percent", type=float, default=0.0, help="Pertes RTP simulées côté B")
    p.add_argument("--source", choices=("test", "webcam"), default="test",
                   help="Source de A; test = mire synthétique, webcam = caméra réelle")
    p.add_argument("--duration", type=int, default=DURATION_SECONDS, help="secondes; 0 = continu")
    p.add_argument("--headless", action="store_true", help="Côté B : décoder sans fenêtre")
    p.add_argument("--run-id", default="baseline", help="Même identifiant sur A et B")
    p.add_argument("--output-dir", type=Path, default=RESULTS_DIR)
    a = p.parse_args(argv)

    if a.mode == "local":
        if a.sender_ip or a.receiver_ip:
            p.error("Les adresses personnalisées nécessitent --mode ethernet.")
        sender_ip = receiver_ip = LOCAL_IP
    else:
        try:
            sender_ip = str(ipaddress.IPv4Address(a.sender_ip or SENDER_IP))
            receiver_ip = str(ipaddress.IPv4Address(a.receiver_ip or RECEIVER_IP))
        except ValueError:
            p.error("Adresses IPv4 invalides.")
        network = ipaddress.IPv4Network(f"{sender_ip}/24", strict=False)
        if (sender_ip == receiver_ip or ipaddress.IPv4Address(receiver_ip) not in network
                or any(ipaddress.IPv4Address(ip) in (network.network_address, network.broadcast_address)
                       or ipaddress.IPv4Address(ip).is_loopback
                       or ipaddress.IPv4Address(ip).is_multicast
                       or ipaddress.IPv4Address(ip).is_unspecified
                       for ip in (sender_ip, receiver_ip))):
            p.error("Choisir deux adresses unicast distinctes du même sous-réseau /24.")
    if min(a.width, a.height, a.fps, a.bitrate, a.gop) <= 0:
        p.error("Dimensions, FPS, débit et GOP doivent être positifs.")
    if a.width % 2 or a.height % 2:
        p.error("I420 exige des dimensions paires.")
    if min(a.duration, a.buffer_ms) < 0 or not 0 <= a.drop_percent <= 100:
        p.error("Durée et buffer >= 0; perte entre 0 et 100 %.")
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", a.run_id):
        p.error("run-id : lettres, chiffres, tirets ou underscores (64 caractères max).")
    return Settings(a.mode, sender_ip, receiver_ip, a.width, a.height, a.fps,
                    a.bitrate, a.gop, a.buffer_ms, a.drop_percent, a.source,
                    a.duration, a.headless, a.run_id, a.output_dir)
