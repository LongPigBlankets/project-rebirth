"""Sunburst-only asset concepts; Python 3.9+ standard library, no SDK required."""
import argparse
import base64
import binascii
import hashlib
import json
import os
from pathlib import Path
import re
import socket
import sys
from datetime import datetime, timezone
import urllib.error
import urllib.request
import uuid

MODEL = "gpt-image-2.5-sunburst-2026-09-08"
API_ROOT = "https://api.openai.com/v1"
MAX_IMAGE = 20 * 1024 * 1024
MAX_TOTAL_IMAGES = 40 * 1024 * 1024
MAX_RESPONSE = 40 * 1024 * 1024
PNG = b"\x89PNG\r\n\x1a\n"


class UserError(Exception):
    """Only messages authored here may be shown to users; no raw HTTP errors."""


def digest(data):
    return hashlib.sha256(data).hexdigest()


def utc_now():
    return datetime.now(timezone.utc).isoformat()


def get_key():
    key = os.environ.get("OPENAI_API_KEY", "").strip()
    if not key:
        raise UserError("OPENAI_API_KEY is not exported. Run from a terminal that loads your private .zshrc; never paste the key into a command argument.")
    if any(c.isspace() for c in key) or not key.isascii():
        raise UserError("OPENAI_API_KEY has invalid whitespace or encoding. Check it locally; do not share it.")
    return key


def read_limited(path, limit):
    try:
        with Path(path).open("rb") as stream:
            data = stream.read(limit + 1)
    except OSError:
        raise UserError("Cannot read an input file. Check the supplied paths and permissions.") from None
    if len(data) > limit:
        raise UserError("An input file exceeds the wrapper's size limit.")
    return data


def read_text(path):
    try:
        text = read_limited(path, 65536).decode("utf-8").strip()
    except UnicodeError:
        raise UserError("Briefs, styles and instructions must be UTF-8 text.") from None
    if not text:
        raise UserError("The brief/style/instructions file is empty.")
    return text


def image_type(data):
    if data.startswith(PNG):
        return "image/png", "png"
    if data.startswith(b"\xff\xd8\xff"):
        return "image/jpeg", "jpg"
    if data.startswith(b"RIFF") and data[8:12] == b"WEBP":
        return "image/webp", "webp"
    raise UserError("Reference images must be PNG, JPEG or WebP (verified by file signature).")


def dimensions(value):
    if not re.fullmatch(r"\d{3,4}x\d{3,4}", value):
        raise argparse.ArgumentTypeError("Use explicit WIDTHxHEIGHT, for example 1536x1024.")
    w, h = map(int, value.split("x"))
    if w % 16 or h % 16 or max(w, h) > 3840 or max(w, h) > 3 * min(w, h) or not 655360 <= w*h <= 8294400:
        raise argparse.ArgumentTypeError("Dimensions must be multiples of 16, aspect ratio at most 3:1, edges <=3840, total pixels 655360–8294400.")
    return value


def plan(args):
    prompt = read_text(args.brief if args.command == "generate" else args.instructions)
    if args.style:
        prompt = read_text(args.style) + "\n\nASSET REQUEST:\n" + prompt
    if len(prompt) > 32000:
        raise UserError("Combined prompt exceeds 32,000 characters.")
    key = os.environ.get("OPENAI_API_KEY", "").strip()
    if (key and key in prompt) or re.search(r"\bsk-[A-Za-z0-9_-]{16,}", prompt):
        raise UserError("Possible API credential in the prompt: refusing to upload or record it.")
    paths = args.reference if args.command == "generate" else args.image
    if len(paths) > 8:
        raise UserError("At most eight reference images per request.")
    images = []
    for path in paths:
        data = read_limited(path, MAX_IMAGE)
        mime, ext = image_type(data)
        images.append({"path": str(Path(path).resolve()), "sha256": digest(data), "data": data, "mime": mime, "ext": ext})
    if sum(len(i["data"]) for i in images) > MAX_TOTAL_IMAGES:
        raise UserError("Combined reference images exceed 40 MiB.")
    output = Path(args.output).absolute()
    if output.suffix.lower() != ".png":
        raise UserError("Output must have a .png extension.")
    metadata = Path(str(output) + ".json")
    for path in [output, metadata]:
        if path.exists() or path.is_symlink():
            raise UserError("Output image or its .json record already exists. Choose a new version; overwriting is disabled.")
    fields = {"model": MODEL, "prompt": prompt, "n": 1, "size": args.size,
              "quality": args.quality, "output_format": "png", "background": args.background}
    return {"fields": fields, "images": images, "output": output, "metadata": metadata,
            "endpoint": "/images/edits" if images else "/images/generations"}


def request_body(prepared):
    if not prepared["images"]:
        return json.dumps(prepared["fields"]).encode(), "application/json"
    boundary = "asset-image-" + uuid.uuid4().hex
    chunks = []
    for name, value in prepared["fields"].items():
        chunks.append((f'--{boundary}\r\nContent-Disposition: form-data; name="{name}"\r\n\r\n{value}\r\n').encode())
    for index, entry in enumerate(prepared["images"]):
        # Synthetic names: never inject user paths into multipart headers.
        chunks.append((f'--{boundary}\r\nContent-Disposition: form-data; name="image[]"; filename="reference-{index}.{entry["ext"]}"\r\nContent-Type: {entry["mime"]}\r\n\r\n').encode())
        chunks.extend([entry["data"], b"\r\n"])
    chunks.append(f"--{boundary}--\r\n".encode())
    return b"".join(chunks), "multipart/form-data; boundary=" + boundary


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def api_call(endpoint, key, body=None, content_type=None):
    # No configurable host, ambient proxy, redirect, SDK retry, or model fallback.
    allowed = ("/images/generations", "/images/edits", "/models/" + MODEL)
    if endpoint not in allowed:
        raise UserError("Unsupported API endpoint.")
    headers = {"Authorization": "Bearer " + key, "User-Agent": "rebirth-asset-image/1"}
    if content_type:
        headers["Content-Type"] = content_type
    req = urllib.request.Request(API_ROOT + endpoint, data=body, headers=headers)
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect())
    try:
        with opener.open(req, timeout=300) as response:
            payload = response.read(MAX_RESPONSE + 1)
            if len(payload) > MAX_RESPONSE:
                raise UserError("API response exceeds 40 MiB. No retry was attempted; inspect API usage before retrying.")
            result = json.loads(payload)
            request_id = response.headers.get("x-request-id", "")
            if not re.fullmatch(r"[A-Za-z0-9_-]{1,128}", request_id) or key in request_id:
                request_id = None
            return result, request_id
    except urllib.error.HTTPError as exc:
        hints = {401: "Check API key validity.", 403: "Check project permissions and organisation verification.",
                 404: "The pinned Sunburst snapshot or endpoint is unavailable to this project. No model fallback.",
                 429: "Check rate limits, quota and billing.", 400: "Check supported parameters and the model's access requirements."}
        raise UserError("OpenAI HTTP %d. %s No automatic retry; response text is withheld to protect credentials." % (exc.code, hints.get(exc.code, "Request failed."))) from None
    except (urllib.error.URLError, TimeoutError, socket.timeout, ConnectionError):
        raise UserError("Network/TLS error or timeout. The request may have been processed and charged. No retry was attempted; check API usage before retrying.") from None
    except (ValueError, UnicodeError):
        raise UserError("Invalid API response. No retry was attempted; check API usage before retrying.") from None


def numeric_usage(value):
    """Only retain numeric accounting fields, never arbitrary response strings."""
    if not isinstance(value, dict):
        return {}
    return {k: numeric_usage(v) if isinstance(v, dict) else v
            for k, v in value.items() if isinstance(k, str) and re.fullmatch(r"[a-z_]{1,60}", k)
            and (isinstance(v, dict) or type(v) in (int, float))}


def decode_result(result):
    try:
        if result.get("model", MODEL) != MODEL:
            raise UserError("API reported a different model. Refusing the result; no fallback is allowed.")
        data = result["data"]
        if len(data) != 1:
            raise ValueError()
        image = base64.b64decode(data[0]["b64_json"], validate=True)
        if not image.startswith(PNG):
            raise ValueError()
        return image
    except (AttributeError, KeyError, IndexError, TypeError, ValueError, binascii.Error):
        raise UserError("API did not return one base64 PNG. No retry was attempted; check API usage before retrying.") from None


def save_record(stream, record):
    stream.seek(0)
    json.dump(record, stream, indent=2, ensure_ascii=False)
    stream.write("\n")
    stream.truncate()
    stream.flush()
    os.fsync(stream.fileno())


def execute(args, prepared):
    key = get_key()
    body, content_type = request_body(prepared)
    output, metadata = prepared["output"], prepared["metadata"]
    output.parent.mkdir(parents=True, exist_ok=True)
    # Reserve both files before making a paid request; exclusive creation prevents races.
    image_fd = os.open(str(output), os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        record_fd = os.open(str(metadata), os.O_RDWR | os.O_CREAT | os.O_EXCL, 0o600)
    except BaseException:
        os.close(image_fd)
        output.unlink()  # Our newly-created empty reservation only.
        raise
    record = {"version": 1, "status": "requesting", "started_at": utc_now(),
              "command": args.command, "endpoint": prepared["endpoint"], "requested_model": MODEL,
              "parameters": prepared["fields"], "output": str(output),
              "prompt_sha256": digest(prepared["fields"]["prompt"].encode()),
              "references": [{k: v for k, v in i.items() if k in ("path", "sha256", "mime")} for i in prepared["images"]],
              "automatic_retries": 0}
    with os.fdopen(image_fd, "wb") as image_file, os.fdopen(record_fd, "w+", encoding="utf-8") as record_file:
        try:
            save_record(record_file, record)
            result, request_id = api_call(prepared["endpoint"], key, body, content_type)
            image = decode_result(result)
            image_file.write(image)
            image_file.flush()
            os.fsync(image_file.fileno())
            record.update(status="complete", finished_at=utc_now(), image_sha256=digest(image),
                          usage=numeric_usage(result.get("usage")), request_id=request_id)
            save_record(record_file, record)
        except BaseException:
            # Preserve partial outputs and the journal after uncertain paid requests.
            # Never auto-delete, retry or repeat a request on the user's behalf.
            record.update(status="failed_or_interrupted", finished_at=utc_now())
            try:
                save_record(record_file, record)
            except OSError:
                pass
            raise
    print(json.dumps({"status": "complete", "model": MODEL, "output": str(output), "record": str(metadata), "usage": record["usage"]}, indent=2))


def parser():
    root = argparse.ArgumentParser(description="Sunburst 2.5 only. Dry run by default; --execute makes ONE paid image request.")
    commands = root.add_subparsers(dest="command", required=True)
    doctor = commands.add_parser("doctor", help="Check exported key without revealing it.")
    doctor.add_argument("--check-access", action="store_true", help="Read-only model lookup; no image generation charge.")
    for name in ("generate", "edit"):
        sub = commands.add_parser(name)
        if name == "generate":
            sub.add_argument("--brief", required=True, help="UTF-8 prompt file.")
            sub.add_argument("--reference", action="append", default=[], help="Optional style/reference image; repeat up to eight times.")
        else:
            sub.add_argument("--image", action="append", required=True, help="Existing image to edit; repeat for extra references.")
            sub.add_argument("--instructions", required=True, help="UTF-8 revision instructions.")
        sub.add_argument("--style", help="Optional UTF-8 style guide prepended to the prompt.")
        sub.add_argument("--output", required=True, help="NEW .png path; existing files are never overwritten.")
        sub.add_argument("--size", type=dimensions, default="1536x1024")
        sub.add_argument("--quality", choices=["low", "medium", "high", "xhigh", "max"], default="medium")
        sub.add_argument("--background", choices=["opaque", "transparent", "auto"], default="opaque")
        action = sub.add_mutually_exclusive_group()
        action.add_argument("--execute", action="store_true", help="Make one paid API request, with no automatic retry.")
        action.add_argument("--dry-run", action="store_true", help="Validate only (the default): no API request or file writes.")
    return root


def main(argv=None):
    args = parser().parse_args(argv)
    try:
        if args.command == "doctor":
            key = get_key()
            result = {"model": MODEL, "key": "present (value not displayed)", "access": "not checked"}
            if args.check_access:
                response, _ = api_call("/models/" + MODEL, key)
                if not isinstance(response, dict) or response.get("id") != MODEL:
                    raise UserError("Model lookup did not confirm the exact pinned snapshot.")
                result["access"] = "model visible; actual generation/verification/quota not tested"
            print(json.dumps(result, indent=2))
            return 0
        prepared = plan(args)
        if not args.execute:
            print(json.dumps({"status": "dry_run", "model": MODEL, "endpoint": prepared["endpoint"],
                              "output": str(prepared["output"]), "prompt_characters": len(prepared["fields"]["prompt"]),
                              "reference_count": len(prepared["images"]), "size": args.size, "quality": args.quality,
                              "message": "No files written, no API call. Add --execute to make ONE paid request."}, indent=2))
        else:
            execute(args, prepared)
        return 0
    except UserError as exc:
        print("asset-image: " + str(exc), file=sys.stderr)
        return 1
    except OSError:
        print("asset-image: File operation failed. Check permissions and existing outputs. No raw error details displayed.", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("asset-image: Interrupted. Check output record and API usage before retrying.", file=sys.stderr)
        return 130
    except Exception:
        print("asset-image: Unexpected failure; raw diagnostics withheld to protect credentials. Check the request record before retrying.", file=sys.stderr)
        return 1
