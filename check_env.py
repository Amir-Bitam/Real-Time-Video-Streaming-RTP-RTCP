"""Vérifications réelles de l'environnement, sans caméra ni trafic réseau."""
import shutil
import subprocess
import sys

from gst_common import load_gst

REQUIRED_PLUGINS = (
    "videotestsrc", "autovideosrc", "videoconvert", "videoscale", "videorate",
    "x264enc", "h264parse", "rtph264pay", "rtpbin", "udpsrc", "udpsink",
    "identity", "rtph264depay", "avdec_h264", "autovideosink", "fakesink",
)


def main():
    print("Python :", sys.executable, sys.version.split()[0])
    ok = True
    for tool in ("gst-launch-1.0", "gst-inspect-1.0"):
        path = shutil.which(tool)
        print(tool, ":", path or "ABSENT")
        ok &= bool(path)
    try:
        Gst, _ = load_gst()
        print(Gst.version_string())
        for plugin in REQUIRED_PLUGINS:
            found = Gst.ElementFactory.find(plugin) is not None
            print(plugin, "OK" if found else "ABSENT")
            ok &= found
    except RuntimeError as exc:
        print(exc)
        ok = False
        inspector = shutil.which("gst-inspect-1.0")
        if inspector:
            for plugin in REQUIRED_PLUGINS:
                found = subprocess.run([inspector, plugin], stdout=subprocess.DEVNULL,
                                       stderr=subprocess.DEVNULL).returncode == 0
                print(plugin, "OK CLI" if found else "ABSENT")
    print("Prêt pour les scripts Python." if ok else "Installation incomplète.")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
