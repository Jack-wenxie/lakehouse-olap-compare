from __future__ import annotations

import argparse
from pathlib import Path
from typing import Any

from .common import read_json, relative, sha256_file, write_json
from .docker_manifest import REQUIRED_IMAGES


ARTIFACT_GLOBS = [
    "benchmarks/baseline.json",
    "benchmarks/query-result.json",
    "manifests/docker-images.json",
    "dataset-cards/*.md",
    "eval-cards/*.md",
    "docs/*.md",
    "docs/adr/*.md",
    "scripts/verify.ps1",
    "src/lakehouse_olap_compare/*.py",
    "tests/golden/*.json",
    "README.md",
    "pyproject.toml",
]


def _assert_equal(actual: Any, expected: Any, label: str) -> None:
    if actual != expected:
        raise AssertionError(f"{label}: expected {expected!r}, got {actual!r}")


def _assert_true(condition: bool, label: str) -> None:
    if not condition:
        raise AssertionError(label)


def build_artifact_manifest(root: Path) -> dict[str, Any]:
    files: list[dict[str, str]] = []
    seen: set[str] = set()
    for pattern in ARTIFACT_GLOBS:
        for path in sorted(root.glob(pattern)):
            if not path.is_file():
                continue
            rel = relative(path, root)
            if rel in seen:
                continue
            seen.add(rel)
            files.append({"path": rel, "sha256": sha256_file(path)})
    manifest = {
        "manifest_type": "day1_artifact_manifest",
        "file_count": len(files),
        "files": files,
    }
    write_json(root / "manifests" / "artifact-manifest.json", manifest)
    return manifest


def verify(root: Path) -> None:
    golden = read_json(root / "tests" / "golden" / "expected-baseline.json")
    baseline = read_json(root / "benchmarks" / "baseline.json")
    query_result = read_json(root / "benchmarks" / "query-result.json")
    raw_run = read_json(root / "benchmarks" / "raw" / "latest-query-benchmark.json")
    docker_manifest = read_json(root / "manifests" / "docker-images.json")

    _assert_equal(baseline["workload"]["orders_rows"], golden["orders_rows"], "orders_rows")
    _assert_equal(baseline["workload"]["lineitem_rows"], golden["lineitem_rows"], "lineitem_rows")
    _assert_equal(baseline["query_result_rows"], golden["query_result_rows"], "query_result_rows")
    _assert_equal(baseline["query_result_hash"], golden["query_result_hash"], "query_result_hash")
    _assert_equal(query_result["query_result_hash"], golden["query_result_hash"], "query_result query_result_hash")
    _assert_equal(query_result["query_result_rows"], golden["query_result_rows"], "query_result_rows")
    _assert_equal(raw_run["query_result_hash"], golden["query_result_hash"], "raw query_result_hash")
    _assert_equal(
        [column["name"] for column in baseline["result_schema"]],
        golden["result_schema_names"],
        "result_schema_names",
    )

    _assert_true(raw_run["latency_ms_best"] > 0, "latency_ms_best must be positive")
    _assert_true(raw_run["latency_ms_median"] >= raw_run["latency_ms_best"], "median latency sanity")

    for name, tag in REQUIRED_IMAGES.items():
        image = docker_manifest["images"].get(name)
        _assert_true(image is not None, f"missing docker manifest entry: {name}")
        _assert_equal(image["requested_tag"], tag, f"requested_tag for {name}")
        _assert_true(image["id"], f"missing docker image id for {name}")

    required_evidence = [
        "data/generated/orders.parquet",
        "data/generated/lineitem.parquet",
        "benchmarks/baseline.json",
        "benchmarks/query-result.json",
        "benchmarks/raw/latest-query-benchmark.json",
        "manifests/docker-images.json",
        "dataset-cards/workload-card.md",
        "eval-cards/day1-eval-card.md",
        "docs/adr/0001-day1-engine-scope.md",
        "docs/rca.md",
        "docs/evidence-matrix.md",
        "scripts/verify.ps1",
    ]
    for rel_path in required_evidence:
        _assert_true((root / rel_path).exists(), f"missing required evidence file: {rel_path}")

    artifact_manifest = build_artifact_manifest(root)
    manifest_paths = {entry["path"] for entry in artifact_manifest["files"]}
    volatile_evidence = {
        "benchmarks/raw/latest-query-benchmark.json",
        "data/generated/orders.parquet",
        "data/generated/lineitem.parquet",
    }
    stable_manifest_evidence = [path for path in required_evidence if path not in volatile_evidence]
    stable_manifest_evidence.extend(
        [
            "src/lakehouse_olap_compare/benchmark.py",
            "src/lakehouse_olap_compare/common.py",
            "src/lakehouse_olap_compare/docker_manifest.py",
            "src/lakehouse_olap_compare/verify_outputs.py",
            "src/lakehouse_olap_compare/workload.py",
            "src/lakehouse_olap_compare/__init__.py",
            "tests/golden/expected-baseline.json",
        ]
    )
    for rel_path in stable_manifest_evidence:
        _assert_true(rel_path in manifest_paths, f"artifact manifest missing: {rel_path}")
    for rel_path in volatile_evidence:
        _assert_true(
            rel_path not in manifest_paths,
            f"volatile/generated evidence must not be part of the stable artifact manifest: {rel_path}",
        )

    print(f"assertions ok: artifact_files={artifact_manifest['file_count']}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path.cwd())
    args = parser.parse_args()
    verify(args.root.resolve())


if __name__ == "__main__":
    main()
