"""Vérifie l'environnement du projet sans ouvrir de caméra ni de socket."""
import importlib
import sys
from importlib import metadata

from config import parse_args
from gst_common import load_gst
from reference_peer import reference_receiver, reference_sender

REQUIRED_PLUGINS = (
    "videotestsrc", "autovideosrc", "videoconvert", "videoscale", "videorate",
    "x264enc", "h264parse", "rtph264pay", "rtpbin", "udpsrc", "udpsink",
    "identity", "rtph264depay", "avdec_h264", "autovideosink", "fakesink",
)


def check_streaming():
    try:
        Gst, _ = load_gst()
    except RuntimeError as exc:
        print(exc)
        return False
    print(Gst.version_string())
    missing = [name for name in REQUIRED_PLUGINS if Gst.ElementFactory.find(name) is None]
    if missing:
        print("Éléments manquants —", ", ".join(missing))
        return False
    # Construire puis libérer les deux chaînes en état NULL, sans lecture vidéo.
    settings = parse_args("diagnostic", [])
    for build in (reference_receiver, reference_sender):
        try:
            pipeline = Gst.parse_launch(build(settings))
            pipeline.set_state(Gst.State.NULL)
        except Exception as exc:
            print(f"Erreur dans {build.__name__} — {exc}")
            return False
    print("Éléments et construction des deux pipelines OK.")
    return True


def main():
    print("Python", sys.version.split()[0], sys.executable)
    if sys.platform == "win32":
        try:
            print("gstreamer-bundle", metadata.version("gstreamer-bundle"))
        except metadata.PackageNotFoundError:
            print("Bundle pip non détecté. Vérification de GStreamer par import direct.")
    streaming_ok = check_streaming()
    for module in ("numpy", "cv2", "matplotlib"):
        try:
            print(module, importlib.import_module(module).__version__)
        except (ImportError, OSError, AttributeError) as exc:
            print(f"Analyse facultative indisponible pour {module} ({exc}).")
    if not streaming_ok:
        print("Vérifier l’interpréteur affiché et suivre docs/INSTALLATION.md.")
        return 1
    print("Prêt pour l’essai local. La caméra et le réseau restent à tester.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
