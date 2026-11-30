"""Stage the released 2026 report collection for GitHub Pages."""

import argparse
from pathlib import Path
from shutil import copyfile, copyfileobj
from zipfile import ZipFile

VERSION = "v3.0.0"
FRAMEWORKS = (
    "cgal", "composyx", "feelpp", "freefempp", "funtides", "hawen", "hpddm",
    "mmg-parmmg", "samurai", "scimba", "trust-platform", "uranie", "zellij",
)
REPORTS = (
    "exa-ma-deliverables.pdf",
    "exa-ma-d02.pdf",
    "exa-ma-exadi-demonstrators.pdf",
    *(f"exa-ma-wp{wp}.pdf" for wp in range(1, 8)),
)
WORKPACKAGE_ARCHIVE = f"exa-ma-workpackages-{VERSION}.zip"
FRAMEWORK_ARCHIVE = f"exa-ma-frameworks-{VERSION}.zip"


def stage(release_assets: Path, site_root: Path) -> None:
    assets = (*REPORTS, WORKPACKAGE_ARCHIVE, FRAMEWORK_ARCHIVE)
    missing = [name for name in assets if not (release_assets / name).is_file()]
    if missing:
        raise ValueError(f"Missing {VERSION} release assets: {', '.join(missing)}")

    framework_pdfs = {
        f"exa-ma-framework-{framework}-{VERSION}.pdf": f"exa-ma-framework-{framework}.pdf"
        for framework in FRAMEWORKS
    }
    target = site_root / "_attachments" / "deliverables" / VERSION
    with ZipFile(release_assets / FRAMEWORK_ARCHIVE) as bundle:
        missing = framework_pdfs.keys() - set(bundle.namelist())
        if missing:
            missing_names = ", ".join(sorted(missing))
            raise ValueError(f"Missing framework PDFs in {FRAMEWORK_ARCHIVE}: {missing_names}")

        target.mkdir(parents=True, exist_ok=True)
        for name in assets:
            copyfile(release_assets / name, target / name)
        for member, name in framework_pdfs.items():
            with bundle.open(member) as source, (target / name).open("wb") as destination:
                copyfileobj(source, destination)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("release_assets", type=Path)
    parser.add_argument("site_root", type=Path)
    args = parser.parse_args()
    stage(args.release_assets, args.site_root)


if __name__ == "__main__":
    main()
