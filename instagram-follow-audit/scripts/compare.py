#!/usr/bin/env python3
"""Compare the follower and following JSON from a single Instagram export."""

import argparse
import csv
from datetime import date
import io
import json
import os
from pathlib import Path, PurePosixPath
import re
import tempfile
from urllib.parse import unquote, urlsplit
from zipfile import BadZipFile, ZipFile

HANDLE = re.compile(r"[a-z0-9._]{1,30}", re.ASCII | re.IGNORECASE)
PART = re.compile(r"(followers|following)(?:_(\d+))?\.json")


def parse_handle(text):
    if not isinstance(text, str) or not HANDLE.fullmatch(text.strip()):
        raise ValueError("Invalid Instagram username in relationship data")
    return text.strip().lower()


def row_handle(row):
    values = set()
    if row.get("title"):
        values.add(parse_handle(row["title"]))
    for entry in row.get("string_list_data", []):
        if entry.get("value"):
            values.add(parse_handle(entry["value"]))
        if entry.get("href"):
            url = urlsplit(entry["href"])
            path = unquote(url.path).strip("/").split("/")
            if (url.hostname not in {"instagram.com", "www.instagram.com"}
                    or len(path) > 2 or (len(path) == 2 and path[0] != "_u")):
                raise ValueError("Unrecognized Instagram profile URL")
            values.add(parse_handle(path[-1]))
    if len(values) != 1:
        raise ValueError("Missing or conflicting usernames in relationship data")
    return values.pop()


def read_relationships(account, archives, as_of):
    sets = {"followers": set(), "following": set()}
    parts = {kind: set() for kind in sets}
    archive_name = re.compile(rf"instagram-{re.escape(account)}-(\d{{4}}-\d{{2}}-\d{{2}})(?:-.+)?\.zip", re.IGNORECASE)
    # Only join parts of the same request after matching their account in the UI.
    for archive in archives:
        name_match = archive_name.fullmatch(archive.name)
        if not name_match:
            raise ValueError(f"Expected the original Instagram ZIP filename for @{account}: {archive.name}")
        service_day = date.fromisoformat(name_match.group(1))
        if abs((service_day - as_of).days) > 1:
            raise ValueError(f"ZIP date {service_day} does not match the verified export date {as_of}")
        with ZipFile(archive) as z:
            for member in z.infolist():
                path = PurePosixPath(member.filename)
                match = PART.fullmatch(path.name)
                if not match or path.parent.name != "followers_and_following":
                    continue
                kind, number = match.groups()
                index = int(number or 1)
                if index in parts[kind]:
                    raise ValueError(f"Duplicate {kind} part {index}. Check the selected ZIPs.")
                parts[kind].add(index)
                with z.open(member) as source:
                    section = json.load(source)
                if isinstance(section, dict):
                    section = section[f"relationships_{kind}"]
                if not isinstance(section, list):
                    raise ValueError(f"Expected a list in {path.name}")
                for row in section:
                    sets[kind].add(row_handle(row))
    for kind, numbers in parts.items():
        if not numbers or min(numbers) != 1 or max(numbers) != len(numbers):
            raise ValueError(f"Missing {kind} JSON or a numbered part. Check all export files.")
    return sets["following"], sets["followers"]


def save_csv(directory, account, as_of, names):
    stream = io.StringIO(newline="")
    writer = csv.writer(stream)
    writer.writerow(("username", "profile_url"))
    writer.writerows((name, f"https://www.instagram.com/{name}/") for name in names)
    data = stream.getvalue().encode("utf-8-sig")
    directory.mkdir(parents=True, exist_ok=True)
    stem = f"{account}-not-following-back-{as_of}"
    # Publish complete files only. A second export on the same date may differ.
    with tempfile.NamedTemporaryFile(dir=directory) as temp:
        temp.write(data)
        temp.flush()
        revision = 1
        while True:
            suffix = "" if revision == 1 else f"-{revision}"
            target = directory / f"{stem}{suffix}.csv"
            try:
                os.link(temp.name, target)
                return target
            except FileExistsError:
                if target.read_bytes() == data:
                    return target
                revision += 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("account", help="Instagram username, with or without @")
    parser.add_argument("archives", nargs="+", type=Path, help="ZIP(s) from one Meta export")
    parser.add_argument("--as-of", type=date.fromisoformat, required=True, help="Verified export date in the user's time zone")
    parser.add_argument("--output-dir", type=Path, help="Defaults to the directory containing the first ZIP")
    args = parser.parse_args()
    try:
        account = parse_handle(args.account.removeprefix("@"))
        following, followers = read_relationships(account, args.archives, args.as_of)
        missing = sorted(following - followers)
        directory = args.output_dir or args.archives[0].parent
        output = save_csv(directory, account, args.as_of, missing)
    except (OSError, BadZipFile, ValueError, KeyError, TypeError, AttributeError) as exc:
        parser.exit(1, f"Cannot compare export: {exc}\n")
    print(json.dumps({
        "account": account, "as_of": str(args.as_of), "following": len(following),
        "followers": len(followers), "mutual": len(following & followers),
        "not_following_back": len(missing), "csv": str(output.resolve()),
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
