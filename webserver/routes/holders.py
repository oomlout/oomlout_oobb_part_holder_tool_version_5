"""Preview a holder and run the repository's filtered make-all in the background."""
from pathlib import Path
import subprocess
import sys
from threading import Thread

from filelock import FileLock, Timeout
from flask import Blueprint, current_app, jsonify, render_template, request, url_for
import yaml

from holder_catalogue import write_file
from holder_config import declare, definition, plan

holders_blueprint = Blueprint("holders", __name__)


@holders_blueprint.get("/holders/new")
def new():
    return render_template("new_holder.html")


def requested_design():
    values = request.get_json()
    if not isinstance(values, dict):
        raise ValueError("Enter the tool taxonomy and dimensions.")
    return plan(**values)


@holders_blueprint.post("/holders/preview")
def preview():
    try:
        design = requested_design()
    except ValueError as exc:
        return jsonify(error=str(exc)), 400
    from working_project_summary import preview_plate_count
    try:
        design["plate_count"] = preview_plate_count(design["outside_mm"])
    except ValueError as exc:
        return jsonify(error=str(exc), design=design), 400
    return jsonify(design)


def save_definition(root, design):
    identifier = design["oomp_id"]
    directory = root / "config" / identifier
    path = directory / "working.yaml"
    data = definition(design)
    if directory.exists():
        if (not directory.is_symlink() and path.is_file() and not path.is_symlink()
                and yaml.safe_load(path.read_text(encoding="utf-8")) == data):
            return  # Identical submissions can retry a failed build.
        raise ValueError("This holder ID already has a different configuration. Add a variant to the taxonomy.")
    if any((root / stage / identifier).exists() for stage in ("parts", "parts_source")):
        raise ValueError("This holder already exists in the catalogue. Add a variant to the taxonomy.")
    directory.mkdir(parents=True)
    try:
        write_file(path, yaml.safe_dump(data, sort_keys=False))
    except OSError:
        directory.rmdir()
        raise


def build(app, root, identifier, lock, job):
    log = root / "build" / "holder_jobs" / (identifier + ".log")
    try:
        log.parent.mkdir(parents=True, exist_ok=True)
        with log.open("w", encoding="utf-8") as output:
            subprocess.run(
                [sys.executable, "-X", "utf8", "-u", "action_make_all.py", "--filter", identifier],
                cwd=root, stdout=output, stderr=subprocess.STDOUT, check=True,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            )
        part = root / "parts" / identifier
        for filename in ("working.yaml", "3dpr.stl", "working.3mf", "README.md",
                         "assembly/assembly_instructions.pdf", "assembly/validation.json"):
            if not (part / filename).is_file():
                raise RuntimeError(f"Missing build output {filename}")
        app.config["PARTS_CACHE"].reload_changed()
        if app.config["PARTS_CACHE"].get_part(identifier) is None:
            raise RuntimeError("The generated part could not be loaded into Explore.")
        job.update(state="done")
    except Exception as exc:
        app.logger.exception("Holder build failed for %s", identifier)
        reason = str(exc)
        if isinstance(exc, subprocess.CalledProcessError) and log.is_file():
            lines = log.read_text(encoding="utf-8", errors="replace").strip().splitlines()
            if lines:
                reason = lines[-1][:400]
        job.update(state="failed", error=f"{reason} Your configuration is saved. See {log.relative_to(root).as_posix()}.")
    finally:
        lock.release()


@holders_blueprint.post("/holders")
def create():
    from working_project_summary import preview_plate_count
    app = current_app._get_current_object()
    root = Path(app.config["REPO_ROOT"])
    try:
        design = requested_design()
        design["plate_count"] = preview_plate_count(design["outside_mm"])
    except ValueError as exc:
        return jsonify(error=str(exc)), 400
    identifier = design["oomp_id"]
    lock = FileLock(root / "build" / "holder_jobs.lock", thread_local=False)
    try:
        lock.acquire(timeout=0)
    except Timeout:
        return jsonify(error="Another holder is building. Try again when it finishes."), 409
    try:
        save_definition(root, design)
        option, _, _ = declare(design)
        job = {
            "state": "building",
            "design": design,
            "title": option["title"],
            "retry": url_for("holders.new", **{k: design[k] for k in ("taxonomy", "width", "height", "depth", "coverage")}),
            "part": url_for("parts.part_detail", part_id=identifier),
            "print": url_for("parts.part_file", part_id=identifier, relative_path="working.3mf"),
            "guide": url_for("parts.part_file", part_id=identifier, relative_path="assembly/assembly_instructions.pdf"),
        }
        app.extensions.setdefault("holder_jobs", {})[identifier] = job
        Thread(target=build, args=(app, root, identifier, lock, job), daemon=True).start()
    except (ValueError, yaml.YAMLError) as exc:
        lock.release()
        return jsonify(error=str(exc)), 409
    except Exception:
        lock.release()
        raise
    return jsonify(status=url_for("holders.status", identifier=identifier),
                   oomp_id=identifier, part=job["part"]), 202, {"Location": job["part"]}


@holders_blueprint.get("/holders/status/<identifier>")
def status(identifier):
    job = current_app.extensions.get("holder_jobs", {}).get(identifier)
    if not job:
        return jsonify(error="Build status unavailable. Check the catalogue or submit again."), 404
    return jsonify(job)

