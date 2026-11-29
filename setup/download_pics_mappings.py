#!/usr/bin/env python3

import json
import os
import sys
import tempfile
from pathlib import Path
from urllib.request import Request, urlopen


RELEASES_URL = "https://api.github.com/repos/regix1/lancache-pics/releases/latest"
ASSET_NAME = "pics_depot_mappings.json"
USER_AGENT = "lancache-docker-elk-pics-updater"


def get_json(url):
    request = Request(url, headers={"Accept": "application/vnd.github+json", "User-Agent": USER_AGENT})
    with urlopen(request, timeout=60) as response:
        return json.load(response)


def download_latest(destination):
    release = get_json(RELEASES_URL)
    asset = next((item for item in release.get("assets", []) if item.get("name") == ASSET_NAME), None)
    if asset is None:
        raise RuntimeError(f"Latest release {release.get('tag_name', '<unknown>')} has no {ASSET_NAME} asset")

    request = Request(asset["browser_download_url"], headers={"User-Agent": USER_AGENT})
    with urlopen(request, timeout=300) as response:
        payload = response.read()

    mapping = json.loads(payload)
    if not isinstance(mapping.get("depotMappings"), dict):
        raise ValueError(f"Downloaded {ASSET_NAME} does not contain a depotMappings object")

    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = None
    try:
        with tempfile.NamedTemporaryFile(dir=destination.parent, delete=False) as temporary_file:
            temporary_path = Path(temporary_file.name)
            temporary_file.write(payload)
        os.replace(temporary_path, destination)
    finally:
        if temporary_path and temporary_path.exists():
            temporary_path.unlink()

    print(f"Installed {ASSET_NAME} from latest GitHub release {release.get('tag_name', '<unknown>')}", flush=True)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(f"Usage: {Path(sys.argv[0]).name} <destination>")
    download_latest(Path(sys.argv[1]))