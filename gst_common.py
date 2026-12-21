"""Infrastructure GStreamer partagée : initialisation, bus et arrêt propre."""
import os
import sys
import time
from pathlib import Path

from config import SAMPLE_SECONDS, Settings
from metrics import MetricsLog


def load_gst():
    # Sous Windows, le bundle 1.28.9 omet le dossier de pxbackend-1.0.dll
    # du PATH utilisé par GIO pour charger giolibproxy.
    if sys.platform == "win32":
        proxy = Path(sys.prefix) / "Lib/site-packages/gstreamer_plugins_libs/lib/libproxy"
        if (proxy / "pxbackend-1.0.dll").is_file() and str(proxy) not in os.get_exec_path():
            os.environ["PATH"] = str(proxy) + os.pathsep + os.environ.get("PATH", "")

    try:
        import gi
        gi.require_version("Gst", "1.0")
        from gi.repository import Gst, GLib
    except (ImportError, ValueError, OSError) as exc:
        raise RuntimeError(f"Chargement de GStreamer impossible ({exc}). Voir docs/INSTALLATION.md.") from exc
    Gst.init(None)
    return Gst, GLib


def run_pipeline(description: str, settings: Settings, role: str, prepare_metrics=None):
    """Sans callback de mesure, le pair de référence ne crée aucun CSV."""
    Gst, GLib = load_gst()
    pipeline = Gst.parse_launch(description)
    loop = GLib.MainLoop()
    bus = pipeline.get_bus()
    bus.add_signal_watch()
    sources = []
    error = None
    log = None

    def on_message(_bus, message):
        nonlocal error
        if message.type == Gst.MessageType.ERROR:
            err, debug = message.parse_error()
            error = RuntimeError(f"{err}: {debug}")
            loop.quit()
        elif message.type == Gst.MessageType.EOS:
            loop.quit()

    handler = bus.connect("message", on_message)
    try:
        if prepare_metrics is not None:
            sample = prepare_metrics(pipeline, Gst)
            log = MetricsLog(settings, role)
            print(f"Résultats : {log.path}")
        start = previous = time.monotonic()

        def on_sample():
            nonlocal error, previous
            now = time.monotonic()
            try:
                values = sample(now - previous)
                log.write(now - start, now - previous, values)
                print(f"{now-start:.1f}s | {values}")
                previous = now
            except Exception as exc:
                error = exc
                loop.quit()
            return True  # Retiré dans finally.

        def stop():
            loop.quit()
            return True

        if log is not None:
            sources.append(GLib.timeout_add_seconds(SAMPLE_SECONDS, on_sample))
        if settings.duration:
            sources.append(GLib.timeout_add(settings.duration * 1000, stop))
        if pipeline.set_state(Gst.State.PLAYING) == Gst.StateChangeReturn.FAILURE:
            raise RuntimeError("Impossible de démarrer le pipeline; vérifier les plugins et IP.")
        print("Transmission en cours. Ctrl+C pour arrêter.")
        loop.run()
    except KeyboardInterrupt:
        print("Arrêt demandé.")
    finally:
        for source_id in sources:
            GLib.source_remove(source_id)
        pipeline.set_state(Gst.State.NULL)
        bus.disconnect(handler)
        bus.remove_signal_watch()
        if log is not None:
            log.close()
    if error is not None:
        raise error
