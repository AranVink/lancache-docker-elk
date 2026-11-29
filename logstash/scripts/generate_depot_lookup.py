import argparse
import json
import os
import tempfile
import time
from pathlib import Path


def build_lookup(source_path):
    with source_path.open(encoding="utf-8") as source_file:
        source = json.load(source_file)

    lookup = {}
    for depot_id, mapping in source.get("depotMappings", {}).items():
        names = mapping.get("appNames") or []
        app_ids = mapping.get("appIds") or []
        names_by_id = dict(zip(app_ids, names))
        owner_name = names_by_id.get(mapping.get("ownerId"))
        distinct_names = list(dict.fromkeys(name.strip() for name in names if name and name.strip()))
        if not distinct_names:
            continue

        app_name = owner_name if owner_name in distinct_names else distinct_names[0]
        if len(distinct_names) > 1:
            app_name += f" (+{len(distinct_names) - 1} shared apps)"
        lookup[str(depot_id)] = app_name
    return lookup


def write_lookup(destination_path, lookup):
    destination_path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=destination_path.parent,
            delete=False,
        ) as output_file:
            temporary_path = Path(output_file.name)
            json.dump(lookup, output_file, ensure_ascii=False, separators=(",", ":"))
        os.chmod(temporary_path, 0o644)
        os.replace(temporary_path, destination_path)
    finally:
        if temporary_path and temporary_path.exists():
            temporary_path.unlink()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    parser.add_argument("--poll-interval", type=int, default=300)
    args = parser.parse_args()

    last_signature = None
    while True:
        try:
            source_stat = args.source.stat()
            signature = (source_stat.st_mtime_ns, source_stat.st_size)
            if signature != last_signature:
                write_lookup(args.destination, build_lookup(args.source))
                last_signature = signature
                print(f"Updated depot lookup from {args.source}", flush=True)
        except (OSError, json.JSONDecodeError) as error:
            print(f"Unable to update depot lookup: {error}", flush=True)
        time.sleep(args.poll_interval)


if __name__ == "__main__":
    main()