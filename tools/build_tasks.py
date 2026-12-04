#!/usr/bin/env python3
"""Materialize Harbor tasks using local assets only; never download anything."""
import argparse
import hashlib
import json
import math
import os
import re
import shutil
import sys
import tempfile
from pathlib import Path, PurePosixPath

from verifier import grade_answer, strict_json_loads, validate_expected


DEFAULT_BASE_IMAGE = "python:3.11.9-slim-bookworm@sha256:8fb099199b9f2d70342674bd9dbccd3ed03a258f26bbd1d556822c6dfc60c317"
PROVIDER_HOSTS = ["api.anthropic.com", "codex.sidereus-ai.com", "api.openai.com"]
OWNER_FILE = ".generated_by_build_tasks"


def safe_relative(value):
    if not isinstance(value, str) or not value or "\\" in value or any(ord(c) < 32 for c in value):
        raise ValueError("unsafe relative path")
    path = PurePosixPath(value)
    if path.is_absolute() or any(part in ("", ".", "..") for part in value.split("/")):
        raise ValueError("unsafe relative path: " + value)
    return Path(*path.parts)


def _json(value):
    return json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n"


def prepare_tasks(document, repo_root, allow_missing):
    tasks = document.get("tasks") if isinstance(document, dict) else document
    if not isinstance(tasks, list) or not tasks:
        raise ValueError("spec must contain a nonempty tasks list")
    prepared = []
    ids = set()
    for task in tasks:
        if not isinstance(task, dict):
            raise ValueError("task must be an object")
        task_id = task.get("id", "")
        if not isinstance(task_id, str) or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", task_id):
            raise ValueError("unsafe task id")
        if task_id in ids:
            raise ValueError("duplicate task id: " + task_id)
        ids.add(task_id)
        for field in ("title", "category", "instruction"):
            if not isinstance(task.get(field), str) or not task[field].strip():
                raise ValueError(task_id + ": missing " + field)
        if task.get("modality") not in ("text", "image"):
            raise ValueError(task_id + ": modality must be text or image")
        expected = validate_expected(task.get("expected"))
        schema = task.get("answer_schema")
        if not isinstance(schema, dict) or schema.keys() != expected.keys():
            raise ValueError(task_id + ": answer_schema keys must equal expected keys")
        oracle_grade = grade_answer(expected, task.get("oracle_answer"))
        if oracle_grade["reward"] != 1.0:
            raise ValueError(task_id + ": oracle_answer does not earn full credit")
        materials = task.get("materials", [])
        if not isinstance(materials, list):
            raise ValueError("materials must be a list")
        material_paths = set()
        for material in materials:
            if not isinstance(material, dict) or not isinstance(material.get("content"), str):
                raise ValueError("material requires path and text content")
            path = safe_relative(material.get("path"))
            if path in material_paths:
                raise ValueError("duplicate material path")
            if path.name == ".gitkeep":
                raise ValueError("unsafe reserved material path")
            material_paths.add(path)
        assets = task.get("image_assets", [])
        if not isinstance(assets, list):
            raise ValueError("image_assets must be a list")
        if task["modality"] == "image" and not assets:
            raise ValueError(task_id + ": image task is missing declared assets")
        filenames = set()
        asset_plan = []
        for asset in assets:
            if not isinstance(asset, dict):
                raise ValueError("image asset must be an object")
            filename = asset.get("filename", "")
            if not isinstance(filename, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", filename):
                raise ValueError("unsafe asset filename")
            if filename in filenames:
                raise ValueError("duplicate asset filename")
            filenames.add(filename)
            source_value = asset.get("path")
            if source_value is None:
                source_value = "assets/cache/" + str(asset.get("source_id", "")) + "/" + filename
            relative = safe_relative(source_value)
            source = (repo_root / relative).resolve()
            try:
                source.relative_to(repo_root)
            except ValueError:
                raise ValueError("unsafe asset source outside repository")
            if not source.is_file():
                if not allow_missing:
                    raise ValueError(task_id + ": missing local asset " + str(relative))
                asset_plan.append({"filename": filename, "source": source, "sha256": None, "missing": True})
                continue
            digest = hashlib.sha256(source.read_bytes()).hexdigest()
            declared = asset.get("sha256")
            if declared is not None and (not isinstance(declared, str) or declared.lower() != digest):
                raise ValueError(task_id + ": sha256 mismatch for " + filename)
            asset_plan.append({"filename": filename, "source": source, "sha256": digest, "missing": False})
        prepared.append((task, asset_plan))
    return prepared


def render_task(destination, task, assets, base_image, network_profile, agent_timeout_sec=300.0):
    for directory in ("environment/materials", "environment/assets", "tests", "solution"):
        (destination / directory).mkdir(parents=True, exist_ok=True)
    (destination / OWNER_FILE).write_text("guwanbench-build-tasks-v1\n", encoding="utf-8")
    for directory in ("materials", "assets"):
        (destination / "environment" / directory / ".gitkeep").write_text("", encoding="utf-8")
    for material in task.get("materials", []):
        target = destination / "environment/materials" / safe_relative(material["path"])
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(material["content"], encoding="utf-8")
    missing = []
    for asset in assets:
        if asset["missing"]:
            missing.append(asset["filename"])
        else:
            target = destination / "environment/assets" / asset["filename"]
            shutil.copyfile(asset["source"], target)
            if hashlib.sha256(target.read_bytes()).hexdigest() != asset["sha256"]:
                raise ValueError("sha256 changed during asset copy")
    public_paths = ["/app/materials/" + x["path"] for x in task.get("materials", [])]
    public_paths.extend("/app/assets/" + x["filename"] for x in assets)
    instruction = "# " + task["title"] + "\n\n" + task["instruction"].strip() + "\n\n"
    instruction += "## Input files\n\n" + ("\n".join("- `" + path + "`" for path in public_paths) or "No input files.") + "\n\n"
    instruction += "## Answer contract\n\nWrite one UTF-8 JSON object to `/app/output/answer.json`.\n"
    instruction += "Use exactly the following top-level fields; do not add fields.\n\n```json\n" + _json(task["answer_schema"]) + "```\n\n"
    instruction += "Strings are compared after surrounding-whitespace removal and Unicode NFC normalization. "
    instruction += "No fuzzy matching or type coercion is applied. Arrays preserve order. "
    instruction += "Missing fields earn no credit; malformed JSON, duplicate keys, non-finite numbers, unknown fields and wrong types invalidate the answer.\n"
    instruction += "\n## Scoring weights\n\nEach correct field earns the weight below; the maximum score is 1.\n\n| Field | Weight |\n|---|---|\n"
    instruction += "\n".join("| `" + name + "` | " + format(rule["weight"], ".12g") + " |" for name, rule in task["expected"].items()) + "\n"
    if missing:
        instruction = "> INCOMPLETE TASK: required images have not been materialized; do not evaluate this task.\n\n" + instruction
    (destination / "instruction.md").write_text(instruction, encoding="utf-8")
    toml = 'version = "1.0"\nartifacts = ["/app/output/answer.json"]\n\n'
    toml += "[metadata]\n" + "name = " + json.dumps(task["title"], ensure_ascii=False) + "\n"
    toml += "category = " + json.dumps(task["category"], ensure_ascii=False) + "\n"
    toml += "tags = " + json.dumps(["numisbench", "prototype", task["modality"]]) + "\n\n"
    if network_profile == "provider-allowlist":
        toml += '[agent]\ntimeout_sec = ' + str(float(agent_timeout_sec)) + '\nnetwork_mode = "allowlist"\n'
        toml += "allowed_hosts = " + json.dumps(PROVIDER_HOSTS) + "\n\n"
        toml += '[verifier]\ntimeout_sec = 60.0\nenvironment_mode = "separate"\nnetwork_mode = "no-network"\n\n'
    else:
        toml += '# Static Docker Compose isolation is used where declared; see docker-compose.yaml.\n'
        toml += '# Harbor dynamic policy stays public because some Docker kernels lack NFT_FIB_INET.\n'
        toml += '[agent]\ntimeout_sec = ' + str(float(agent_timeout_sec)) + '\nnetwork_mode = "public"\n\n'
        toml += '[verifier]\ntimeout_sec = 60.0\nenvironment_mode = "separate"\nnetwork_mode = "public"\n\n'
    toml += '[environment]\nbuild_timeout_sec = 300.0\ncpus = 1\nmemory_mb = 1024\nstorage_mb = 2048\n'
    (destination / "task.toml").write_text(toml, encoding="utf-8")
    docker = "FROM " + base_image + "\nWORKDIR /app\nCOPY materials/ /app/materials/\nCOPY assets/ /app/assets/\nRUN mkdir -p /app/output\n"
    for asset in assets:
        docker += 'RUN test -f "/app/assets/' + asset["filename"] + '"\n'
    (destination / "environment/Dockerfile").write_text(docker, encoding="utf-8")
    verifier_docker = "FROM " + base_image + "\nWORKDIR /tests\nCOPY verifier.py expected.json test.sh /tests/\nRUN mkdir -p /logs/verifier /app/output\n"
    (destination / "tests/Dockerfile").write_text(verifier_docker, encoding="utf-8")
    if network_profile != "provider-allowlist":
        # Stock Docker's static network namespace does not require nftables.
        offline_compose = 'services:\n  main:\n    network_mode: "none"\n'
        (destination / "tests/docker-compose.yaml").write_text(offline_compose, encoding="utf-8")
        if network_profile == "offline":
            (destination / "environment/docker-compose.yaml").write_text(offline_compose, encoding="utf-8")
    (destination / "tests/expected.json").write_text(_json(task["expected"]), encoding="utf-8")
    shutil.copyfile(Path(__file__).with_name("verifier.py"), destination / "tests/verifier.py")
    (destination / "tests/test.sh").write_text('#!/bin/sh\nset -eu\npython /tests/verifier.py --expected /tests/expected.json --answer /app/output/answer.json --out /logs/verifier\n', encoding="utf-8")
    (destination / "solution/answer.json").write_text(_json(task["oracle_answer"]), encoding="utf-8")
    (destination / "solution/solve.sh").write_text('#!/bin/sh\nset -eu\nmkdir -p /app/output\ncp /solution/answer.json /app/output/answer.json\n', encoding="utf-8")
    for script in ("tests/test.sh", "solution/solve.sh"):
        (destination / script).chmod(0o755)
    return {"id": task["id"], "modality": task["modality"], "status": "incomplete" if missing else "ready",
            "missing_assets": missing, "assets": [{"filename": a["filename"], "sha256": a["sha256"]} for a in assets]}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--spec", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--repo-root", type=Path, help="defaults to parent of spec's data directory")
    parser.add_argument("--base-image", default=DEFAULT_BASE_IMAGE)
    parser.add_argument("--agent-timeout-sec", type=float, default=300.0,
                        help="positive finite agent timeout in seconds (default: 300)")
    parser.add_argument("--network-profile", choices=("public-agent", "offline", "provider-allowlist"),
                        default="public-agent", help="public-agent allows model APIs but cannot enforce closed-book access; offline uses Docker network_mode:none")
    parser.add_argument("--allow-missing-assets", action="store_true")
    args = parser.parse_args(argv)
    try:
        if not math.isfinite(args.agent_timeout_sec) or args.agent_timeout_sec <= 0:
            raise ValueError("--agent-timeout-sec must be a positive finite number")
        if not re.fullmatch(r"python(?::[A-Za-z0-9_.-]+)?(?:@sha256:[0-9a-f]{64})?", args.base_image) or args.base_image in ("python", "python:latest"):
            raise ValueError("base image must be an explicit official python version or digest")
        spec = args.spec.resolve()
        repo_root = (args.repo_root or (spec.parent.parent if spec.parent.name == "data" else spec.parent)).resolve()
        prepared = prepare_tasks(strict_json_loads(spec.read_text(encoding="utf-8")), repo_root, args.allow_missing_assets)
        out = args.out.resolve()
        for task, _ in prepared:
            existing = out / task["id"]
            if existing.is_symlink() or (existing.exists() and not (existing / OWNER_FILE).is_file()):
                raise ValueError("refusing to overwrite unowned task directory: " + task["id"])
        out.mkdir(parents=True, exist_ok=True)
        manifest = {"generator": "guwanbench-build-tasks-v1", "base_image": args.base_image,
                    "network_profile": args.network_profile, "tasks": []}
        for task, assets in prepared:
            stage = Path(tempfile.mkdtemp(prefix=".build-", dir=str(out)))
            try:
                entry = render_task(stage, task, assets, args.base_image, args.network_profile,
                                    args.agent_timeout_sec)
                target = out / task["id"]
                if target.exists():
                    shutil.rmtree(target)
                os.replace(stage, target)
                manifest["tasks"].append(entry)
            finally:
                if stage.exists():
                    shutil.rmtree(stage)
        (out / "build_manifest.json").write_text(_json(manifest), encoding="utf-8")
        print(_json({"generated": len(manifest["tasks"]), "ready": sum(x["status"] == "ready" for x in manifest["tasks"]), "out": str(out)}), end="")
        return 0
    except (OSError, ValueError, TypeError, KeyError, RecursionError) as error:
        print("build_tasks: " + str(error), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
