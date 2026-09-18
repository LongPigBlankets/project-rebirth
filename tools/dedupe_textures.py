#!/usr/bin/env python3
"""Store every building texture once.

Blender packs the shared texture maps into each GLB and Godot extracts them again beside it, so the same
46 images were stored 326 times as PNG files and once more inside 50 model files. This tool makes each GLB
reference its images by relative path instead (glTF external image URIs, which Godot resolves to the
imported texture already in the project), and deletes the extracted duplicates.

Which copy is kept: images are compared by decoded pixels, not by file bytes or by name (the same image name
is used for different pictures, and Godot re-encodes what it extracts). In each group of identical pictures
the kept file is one that code already refers to, otherwise the one with the shortest name. Any file that
code refers to is kept even when its picture duplicates another, so no script, builder or token changes.

    tools/dedupe_textures.py                    report only
    tools/dedupe_textures.py --execute          rewrite the GLBs and delete the duplicates
    tools/dedupe_textures.py --glb FILE --install-dir assets/buildings/power [--execute]
                                                rewrite one new GLB as it is installed (used by asset-promote);
                                                a picture the project does not have yet is written beside it
"""
import argparse, hashlib, io, json, os, struct, sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
ASSET_ROOT = "assets/buildings"
CODE_DIRS = ("scripts", "tests", "tools", "data", "scenes")
CODE_SUFFIXES = (".gd", ".py", ".json", ".tscn", ".tres", ".gdshader")
MAP_SUFFIXES = ("_color", "_normal", "_roughness", "_orm", "_Color", "_Normal", "_Roughness")


def pixel_hash(data):
    from PIL import Image
    image = Image.open(io.BytesIO(data)); image.load()
    return hashlib.md5((image.mode + str(image.size)).encode() + image.tobytes()).hexdigest()


def read_glb(path):
    data = Path(path).read_bytes()
    magic, version, _length = struct.unpack("<4sII", data[:12])
    if magic != b"glTF" or version != 2:
        raise ValueError("%s is not a glTF 2 binary" % path)
    json_length, json_type = struct.unpack("<I4s", data[12:20])
    if json_type != b"JSON":
        raise ValueError("%s: first chunk is not JSON" % path)
    document = json.loads(data[20:20 + json_length])
    offset = 20 + json_length
    binary = b""
    if offset < len(data):
        bin_length, bin_type = struct.unpack("<I4s", data[offset:offset + 8])
        if bin_type != b"BIN\x00":
            raise ValueError("%s: second chunk is not BIN" % path)
        binary = data[offset + 8:offset + 8 + bin_length]
    return document, binary


def write_glb(path, document, binary):
    text = json.dumps(document, separators=(",", ":")).encode()
    text += b" " * (-len(text) % 4)
    binary += b"\x00" * (-len(binary) % 4)
    chunks = struct.pack("<I4s", len(text), b"JSON") + text
    if binary:
        chunks += struct.pack("<I4s", len(binary), b"BIN\x00") + binary
    Path(path).write_bytes(struct.pack("<4sII", b"glTF", 2, 12 + len(chunks)) + chunks)


def embedded_images(document, binary):
    """[(image index, name, bytes)] for every image stored inside the file."""
    found = []
    for index, image in enumerate(document.get("images", [])):
        if "bufferView" in image:
            view = document["bufferViews"][image["bufferView"]]
            start = view.get("byteOffset", 0)
            found.append((index, image.get("name", "image%d" % index), binary[start:start + view["byteLength"]]))
    return found


def externalise(document, binary, uris):
    """Point the images in `uris` ({image index: relative uri}) at files and drop their bytes from the buffer."""
    dropped = set()
    for index, uri in uris.items():
        image = document["images"][index]
        dropped.add(image.pop("bufferView"))
        image.pop("mimeType", None)
        image["uri"] = uri
    views = document.get("bufferViews", [])
    renumber, kept, rebuilt = {}, [], b""
    for old, view in enumerate(views):
        if old in dropped:
            continue
        start = view.get("byteOffset", 0)
        rebuilt += b"\x00" * (-len(rebuilt) % 4)
        copy = dict(view); copy["byteOffset"] = len(rebuilt)
        rebuilt += binary[start:start + view["byteLength"]]
        renumber[old] = len(kept); kept.append(copy)

    def remap(node):
        if isinstance(node, dict):
            for key, value in node.items():
                if key == "bufferView" and isinstance(value, int):
                    node[key] = renumber[value]
                else:
                    remap(value)
        elif isinstance(node, list):
            for value in node:
                remap(value)
    document["bufferViews"] = kept
    for key, value in document.items():
        if key != "bufferViews":
            remap(value)
    if not kept:
        document.pop("bufferViews"); document.pop("buffers", None)
    else:
        document["buffers"] = [{"byteLength": len(rebuilt) + (-len(rebuilt) % 4)}]
    return document, rebuilt


def code_text(project):
    parts = []
    for folder in CODE_DIRS:
        for root, _dirs, files in os.walk(project / folder):
            for name in files:
                if name.endswith(CODE_SUFFIXES) and name != Path(__file__).name:
                    try:
                        parts.append((Path(root) / name).read_text(errors="ignore"))
                    except OSError:
                        pass
    return "\n".join(parts)


def referenced(path, text):
    """True when code names this file: by its full path, or by directory/stem with the map suffix added in code."""
    relative = path.as_posix()
    stem = path.stem
    for suffix in MAP_SUFFIXES:
        if stem.endswith(suffix):
            stem = stem[:-len(suffix)]
            break
    return relative in text or path.name in text or (path.parent.name + "/" + stem) in text


def survey(project):
    text = code_text(project)
    groups = {}
    for root, _dirs, files in os.walk(project / ASSET_ROOT):
        for name in sorted(files):
            if name.endswith(".png"):
                path = (Path(root) / name).relative_to(project)
                groups.setdefault(pixel_hash((project / path).read_bytes()), []).append(path)
    keep, canonical = set(), {}
    for digest, paths in groups.items():
        named = [p for p in paths if referenced(p, text)]
        keep.update(named)
        canonical[digest] = sorted(named or paths, key=lambda p: (len(p.name), p.as_posix()))[0]
        keep.add(canonical[digest])
    glbs = sorted(Path(root, name).relative_to(project) for root, _d, files in os.walk(project / ASSET_ROOT) for name in files if name.endswith(".glb"))
    return groups, canonical, keep, glbs


def relative_uri(target, folder):
    return Path(os.path.relpath(target.as_posix(), folder.as_posix())).as_posix()


def rewrite(project, glb, canonical, install_dir=None, execute=False, write_new_into=None):
    """Returns (bytes before, bytes after, [new picture files written])."""
    source = project / glb if not Path(glb).is_absolute() else Path(glb)
    document, binary = read_glb(source)
    folder = Path(install_dir) if install_dir else Path(glb).parent
    uris, created = {}, []
    for index, name, data in embedded_images(document, binary):
        digest = pixel_hash(data)
        if digest not in canonical:
            if write_new_into is None:
                raise ValueError("%s: image %s matches no texture in the project" % (glb, name))
            target = Path(write_new_into) / (Path(glb).stem + "_" + name + ".png")
            if execute:
                (project / target).write_bytes(data)
            canonical[digest] = target; created.append(target)
        uris[index] = relative_uri(canonical[digest], folder)
    before = source.stat().st_size
    if not uris:
        return before, before, created
    document, binary = externalise(document, binary, uris)
    if execute:
        write_glb(source, document, binary)
        return before, source.stat().st_size, created
    return before, before - sum(len(d) for _i, _n, d in embedded_images(*read_glb(source))), created


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--project", default=str(PROJECT))
    parser.add_argument("--glb", help="Rewrite this one GLB (a staged build being installed).")
    parser.add_argument("--install-dir", help="Project-relative folder the GLB will live in; image paths are made relative to it.")
    parser.add_argument("--execute", action="store_true")
    args = parser.parse_args(argv)
    project = Path(args.project)
    groups, canonical, keep, glbs = survey(project)
    if args.glb:
        if not args.install_dir:
            parser.error("--glb needs --install-dir")
        before, after, created = rewrite(project, args.glb, canonical, args.install_dir, args.execute, write_new_into=args.install_dir)
        print(json.dumps({"glb": args.glb, "bytes_before": before, "bytes_after": after, "new_textures": [p.as_posix() for p in created], "executed": args.execute}, indent=2))
        return 0
    total_before = total_after = 0
    for glb in glbs:
        before, after, _created = rewrite(project, glb, canonical, execute=args.execute)
        total_before += before; total_after += after
    duplicates = sorted(p for paths in groups.values() for p in paths if p not in keep)
    freed = sum((project / p).stat().st_size for p in duplicates)
    if args.execute:
        for path in duplicates:
            (project / path).unlink()
            sidecar = project / (path.as_posix() + ".import")
            if sidecar.exists():
                sidecar.unlink()
    print(json.dumps({"models": len(glbs), "model_bytes_before": total_before, "model_bytes_after": total_after,
                      "pictures": sum(len(p) for p in groups.values()), "distinct_pictures": len(groups), "kept_files": len(keep),
                      "duplicate_files": len(duplicates), "duplicate_bytes": freed, "executed": args.execute}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
