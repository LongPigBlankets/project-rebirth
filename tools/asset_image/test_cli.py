"""Offline tests. Mocked API only; never spend credits or use a real key."""
import base64
import contextlib
import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import urllib.error
import urllib.request

import cli

FAKE_KEY = "test-credential-never-real"
PIXEL = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+aN1cAAAAASUVORK5CYII=")


class WrapperTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.brief = self.root / "brief.md"
        self.brief.write_text("A riveted boiler, 6m by 4m, with a west entry face.")
        self.ref = self.root / "source.png"
        self.ref.write_bytes(PIXEL)
        self.output = self.root / "new.png"
        self.env = patch.dict(os.environ, {"OPENAI_API_KEY": FAKE_KEY})
        self.env.start()
        self.addCleanup(self.env.stop)

    def args(self, *extra):
        return ["generate", "--brief", str(self.brief), "--output", str(self.output), *extra]

    def run_cli(self, args):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            status = cli.main(args)
        self.assertNotIn(FAKE_KEY, out.getvalue() + err.getvalue())
        return status, out.getvalue(), err.getvalue()

    def reply(self):
        return {"data": [{"b64_json": base64.b64encode(PIXEL).decode()}], "usage": {"input_tokens": 12, "output_tokens": 34, "unsafe": FAKE_KEY}}, "req_test"

    def test_dry_run_no_network_no_files_no_key_needed(self):
        with patch.dict(os.environ, {"OPENAI_API_KEY": ""}), patch.object(cli, "api_call") as api:
            status, out, _ = self.run_cli(self.args())
            self.assertEqual(status, 0)
            self.assertEqual(json.loads(out)["status"], "dry_run")
            api.assert_not_called()
            self.assertFalse(self.output.exists())

    def test_generate_pin_usage_and_private_files(self):
        with patch.object(cli, "api_call", return_value=self.reply()) as api:
            status, _, _ = self.run_cli(self.args("--execute"))
        self.assertEqual(status, 0)
        self.assertEqual(api.call_count, 1)
        endpoint, key, body, content = api.call_args.args
        fields = json.loads(body)
        self.assertEqual(endpoint, "/images/generations")
        self.assertEqual(content, "application/json")
        self.assertEqual(fields["model"], "gpt-image-2.5-sunburst-2026-09-08")
        self.assertEqual(fields["n"], 1)
        self.assertEqual(self.output.read_bytes(), PIXEL)
        metadata = Path(str(self.output)+".json")
        data = json.loads(metadata.read_text())
        self.assertEqual(data["status"], "complete")
        self.assertEqual(data["usage"], {"input_tokens": 12, "output_tokens": 34})
        self.assertEqual(data["parameters"]["prompt"], self.brief.read_text())
        self.assertNotIn(FAKE_KEY, metadata.read_text())
        self.assertEqual(self.output.stat().st_mode & 0o777, 0o600)
        self.assertEqual(metadata.stat().st_mode & 0o777, 0o600)

    def test_edit_multipart_and_preserve_original(self):
        args = ["edit", "--image", str(self.ref), "--instructions", str(self.brief), "--output", str(self.output), "--execute"]
        with patch.object(cli, "api_call", return_value=self.reply()) as api:
            status, _, _ = self.run_cli(args)
        self.assertEqual(status, 0)
        endpoint, _, body, content = api.call_args.args
        self.assertEqual(endpoint, "/images/edits")
        self.assertIn("multipart/form-data", content)
        self.assertIn(b'name="image[]"', body)
        self.assertIn(cli.MODEL.encode(), body)
        self.assertIn(PIXEL, body)
        self.assertNotIn(str(self.ref).encode(), body)
        self.assertEqual(self.ref.read_bytes(), PIXEL)
        meta = json.loads(Path(str(self.output)+".json").read_text())
        self.assertEqual(meta["references"][0]["sha256"], cli.digest(PIXEL))

    def test_reference_generation_uses_edit_endpoint(self):
        status, out, _ = self.run_cli(self.args("--reference", str(self.ref)))
        self.assertEqual(status, 0)
        self.assertEqual(json.loads(out)["endpoint"], "/images/edits")

    def test_existing_output_and_metadata_block_before_network(self):
        for candidate in [self.output, Path(str(self.output)+".json")]:
            candidate.write_text("preserve")
            with patch.object(cli, "api_call") as api:
                self.assertEqual(self.run_cli(self.args("--execute"))[0], 1)
                api.assert_not_called()
                self.assertEqual(candidate.read_text(), "preserve")
            candidate.unlink()

    def test_dangling_symlink_refused(self):
        self.output.symlink_to(self.root / "absent")
        self.assertEqual(self.run_cli(self.args())[0], 1)

    def test_missing_key_stops_before_output(self):
        with patch.dict(os.environ, {"OPENAI_API_KEY": ""}), patch.object(cli, "api_call") as api:
            self.assertEqual(self.run_cli(self.args("--execute"))[0], 1)
            api.assert_not_called()
        self.assertFalse(self.output.exists())

    def test_secrets_in_brief_refused(self):
        self.brief.write_text("Key is " + FAKE_KEY)
        self.assertEqual(self.run_cli(self.args())[0], 1)

    def test_no_raw_errors_no_retries(self):
        with patch.object(cli, "api_call", side_effect=RuntimeError(FAKE_KEY)) as api:
            status, _, _ = self.run_cli(self.args("--execute"))
        self.assertEqual(status, 1)
        self.assertEqual(api.call_count, 1)
        meta = json.loads(Path(str(self.output)+".json").read_text())
        self.assertEqual(meta["status"], "failed_or_interrupted")
        self.assertNotIn(FAKE_KEY, json.dumps(meta))

    def test_http_error_redacted_no_fallback(self):
        error = urllib.error.HTTPError(cli.API_ROOT, 403, FAKE_KEY, {}, io.BytesIO(FAKE_KEY.encode()))
        with patch.object(cli.urllib.request, "build_opener") as factory:
            factory.return_value.open.side_effect = error
            with self.assertRaises(cli.UserError) as ctx:
                cli.api_call("/images/generations", FAKE_KEY, b"{}", "application/json")
            self.assertNotIn(FAKE_KEY, str(ctx.exception))
            self.assertIn("403", str(ctx.exception))
            self.assertEqual(factory.return_value.open.call_count, 1)

    def test_redirects_forbidden(self):
        req = urllib.request.Request(cli.API_ROOT)
        self.assertIsNone(cli.NoRedirect().redirect_request(req, None, 302, "", {}, "https://example.com"))

    def test_host_overrides_ignored(self):
        with patch.dict(os.environ, {"OPENAI_BASE_URL": "https://example.com"}), patch.object(cli.urllib.request, "build_opener") as factory:
            response = factory.return_value.open.return_value.__enter__.return_value
            response.read.return_value = b'{}'
            response.headers.get.return_value = "req_test"
            cli.api_call("/models/" + cli.MODEL, FAKE_KEY)
            self.assertEqual(factory.return_value.open.call_args.args[0].full_url, cli.API_ROOT + "/models/" + cli.MODEL)

    def test_wrong_model_and_invalid_output_rejected(self):
        result, _ = self.reply()
        for change in [{"model": "other"}, {"data": []}, {"data": [{"b64_json": "bogus"}]}, {"data": [{"url": "https://example.com"}]}]:
            with self.assertRaises(cli.UserError):
                cli.decode_result(dict(result, **change))

    def test_doctor_does_not_call_api_by_default(self):
        with patch.object(cli, "api_call") as api:
            self.assertEqual(self.run_cli(["doctor"])[0], 0)
            api.assert_not_called()

    def test_doctor_access_exact_model(self):
        with patch.object(cli, "api_call", return_value=({"id": cli.MODEL}, None)) as api:
            self.assertEqual(self.run_cli(["doctor", "--check-access"])[0], 0)
            api.assert_called_once_with("/models/" + cli.MODEL, FAKE_KEY)

    def test_style_and_input_validation(self):
        style = self.root / "style.md"
        style.write_text("Dark weathered iron.")
        prepared = cli.plan(cli.parser().parse_args(self.args("--style", str(style))))
        self.assertTrue(prepared["fields"]["prompt"].startswith("Dark weathered iron."))
        self.ref.write_bytes(b"not an image")
        self.assertEqual(self.run_cli(self.args("--reference", str(self.ref)))[0], 1)
        self.brief.write_text("")
        self.assertEqual(self.run_cli(self.args())[0], 1)

    def test_size_validation(self):
        self.assertEqual(cli.dimensions("1536x1024"), "1536x1024")
        for invalid in ["0x0", "1025x1024", "100x100", "9999x1024", "auto", "3840x512"]:
            with self.assertRaises(Exception):
                cli.dimensions(invalid)

    def test_model_argument_not_supported(self):
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            cli.parser().parse_args(self.args("--model", "other"))


if __name__ == "__main__":
    unittest.main()
