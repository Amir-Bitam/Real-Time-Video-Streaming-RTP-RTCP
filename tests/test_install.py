"""Vérifications du démarrage sans installation multimédia ni webcam."""
import contextlib
import io
import unittest
from unittest.mock import MagicMock, patch

import check_env
import reference_peer


class StartupTests(unittest.TestCase):
    @patch("reference_peer.run_pipeline")
    def test_print_only(self, run):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            status = reference_peer.main(["receiver", "--print-only"])
        self.assertEqual(status, 0)
        self.assertIn("rtph264depay", out.getvalue())
        run.assert_not_called()

    @patch("reference_peer.run_pipeline")
    def test_reference_uses_current_python_without_logger(self, run):
        with contextlib.redirect_stdout(io.StringIO()):
            status = reference_peer.main(["sender", "--duration", "15"])
        self.assertEqual(status, 0)
        description, settings, role = run.call_args.args
        self.assertEqual(role, "sender")
        self.assertEqual(settings.duration, 15)
        self.assertIn("x264enc", description)

    @patch("check_env.load_gst")
    def test_missing_plugin(self, load):
        gst = MagicMock()
        load.return_value = (gst, None)
        gst.ElementFactory.find.side_effect = lambda name: None if name == "x264enc" else True
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertFalse(check_env.check_streaming())
        self.assertIn("x264enc", out.getvalue())
        gst.parse_launch.assert_not_called()

    @patch("check_env.load_gst")
    def test_check_parses_both_without_playback(self, load):
        gst = MagicMock()
        load.return_value = (gst, None)
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertTrue(check_env.check_streaming())
        self.assertEqual(gst.parse_launch.call_count, 2)
        for call in gst.parse_launch.return_value.set_state.call_args_list:
            self.assertEqual(call.args, (gst.State.NULL,))


if __name__ == "__main__":
    unittest.main()
