"""Publish the reviewed project-summary BOM in the main and per-design formats."""
import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "components/print_profiles"))
from print_projects import publish_print_projects, slice_print_projects
from working_project_summary import TEMPLATE, build_plates, write_makerworld_summary


def main(**kwargs):
    kwargs.setdefault("filter", "")
    kwargs.setdefault("slice_profiles", False)
    kwargs.setdefault("publish_readme", True)
    full_catalogue = not kwargs["filter"]
    plates = build_plates(filter=kwargs["filter"])
    indexes = publish_print_projects(
        plates=plates, template=TEMPLATE, repo_root=ROOT, title="OOBB tool holders",
        full_catalogue=full_catalogue,
    )
    if full_catalogue:
        write_makerworld_summary(plates)
    if kwargs["slice_profiles"]:
        slice_print_projects(indexes)
    if kwargs["publish_readme"]:
        from holder_navigation import publish_catalogue
        publish_catalogue()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--filter", default="")
    parser.add_argument("--slice", action="store_true", dest="slice_profiles")
    main(**vars(parser.parse_args()))
