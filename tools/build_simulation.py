"""Build and install the host's Rust simulation extension into the Godot project."""
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
NATIVE = ROOT / "native"
OUTPUT = ROOT / "simulation_bin"


def install(source, destination):
    temporary = destination.with_suffix(destination.suffix + ".tmp")
    shutil.copy2(source, temporary)
    os.replace(temporary, destination)


def main():
    arch = platform.machine().lower()
    arch = {"amd64": "x86_64", "aarch64": "arm64"}.get(arch, arch)
    if arch not in ("arm64", "x86_64") or (sys.platform == "win32" and arch != "x86_64"):
        raise SystemExit(f"Unsupported host architecture {arch}")
    library = {"darwin": "librebirth_sim.dylib", "linux": "librebirth_sim.so",
               "win32": "rebirth_sim.dll"}[sys.platform]
    target = NATIVE / "target"
    subprocess.run(["cargo", "build", "--release", "--locked", "--target-dir", str(target)],
                   cwd=NATIVE, check=True)
    OUTPUT.mkdir(exist_ok=True)
    source = target / "release" / library
    install(source, OUTPUT / f"{source.stem}.{arch}{source.suffix}")
    install(NATIVE / "rebirth.gdextension.in", OUTPUT / "rebirth.gdextension")


if __name__ == "__main__":
    main()
