from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path
from typing import Any

from .common import write_json


REQUIRED_IMAGES = {
    "clickhouse": "clickhouse/clickhouse-server:26.5.1.882-alpine",
    "starrocks": "starrocks/allin1-ubuntu:4.1.1",
    "spark": "apache/spark:4.1.2-scala2.13-java17-python3-ubuntu",
    "kafka": "apache/kafka:4.2.1",
}


def inspect_image(image: str) -> dict[str, Any]:
    result = subprocess.run(
        ["docker", "image", "inspect", image],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    if result.returncode != 0:
        stderr = result.stderr.strip() or result.stdout.strip()
        raise RuntimeError(f"docker image inspect failed for {image}: {stderr}")
    payload = json.loads(result.stdout)
    if not payload:
        raise RuntimeError(f"docker image inspect returned empty payload for {image}")
    item = payload[0]
    return {
        "requested_tag": image,
        "id": item.get("Id"),
        "repo_tags": item.get("RepoTags") or [],
        "repo_digests": item.get("RepoDigests") or [],
        "created": item.get("Created"),
        "size_bytes": item.get("Size"),
        "os": item.get("Os"),
        "architecture": item.get("Architecture"),
    }


def capture_manifest(root: Path) -> dict[str, Any]:
    images = {name: inspect_image(tag) for name, tag in REQUIRED_IMAGES.items()}
    manifest = {
        "manifest_type": "docker_image_ledger",
        "required_images": REQUIRED_IMAGES,
        "images": images,
        "claim_boundary": "Image presence only; service startup and engine-specific query benchmarking are later checkpoints.",
    }
    write_json(root / "manifests" / "docker-images.json", manifest)
    return manifest


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path.cwd())
    args = parser.parse_args()
    manifest = capture_manifest(args.root.resolve())
    print("docker manifest ok: " + ", ".join(manifest["images"].keys()))


if __name__ == "__main__":
    main()

