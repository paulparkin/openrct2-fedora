#!/usr/bin/env python3
"""Bump openrct2.spec to the latest OpenRCT2 GitHub release.

Rewrites the "AUTO-UPDATED" macro block (tag, source version and the asset
URLs/checksums taken from upstream's assets.json), sets Version, resets
Release to 1 and adds a %changelog entry.

Writes `updated=true|false` and `version=<ver>` to $GITHUB_OUTPUT when run
inside GitHub Actions. Uses only the Python standard library.
"""

import datetime
import json
import os
import re
import sys
import urllib.request

UPSTREAM = "OpenRCT2/OpenRCT2"
SPEC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "openrct2.spec")

# assets.json key -> spec macro prefix
ASSETS = {
    "objects": "objects",
    "title-sequences": "title_sequences",
    "opensfx": "opensfx",
    "openmusic": "openmusic",
}

PACKAGER = os.environ.get("PACKAGER", "OpenRCT2 COPR Bot <noreply@github.com>")


def fetch(url: str) -> bytes:
    headers = {"User-Agent": "openrct2-fedora-updater"}
    token = os.environ.get("GITHUB_TOKEN")
    if token and url.startswith("https://api.github.com/"):
        headers["Authorization"] = f"Bearer {token}"
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=60) as r:
        return r.read()


def set_output(**kwargs: str) -> None:
    path = os.environ.get("GITHUB_OUTPUT")
    if path:
        with open(path, "a") as f:
            for k, v in kwargs.items():
                f.write(f"{k}={v}\n")


def main() -> int:
    tag = os.environ.get("OPENRCT2_TAG") or json.loads(
        fetch(f"https://api.github.com/repos/{UPSTREAM}/releases/latest")
    )["tag_name"]
    srcver = tag[1:] if tag.startswith("v") else tag
    # RPM versions may not contain '-'; '~' sorts as a pre-release.
    rpmver = srcver.replace("-", "~")

    with open(SPEC) as f:
        spec = f.read()

    current = re.search(r"^%global tag (\S+)$", spec, re.M).group(1)
    if current == tag:
        print(f"Spec already at {tag}; nothing to do.")
        set_output(updated="false", version=rpmver)
        return 0

    print(f"Updating spec: {current} -> {tag}")
    assets = json.loads(fetch(f"https://raw.githubusercontent.com/{UPSTREAM}/{tag}/assets.json"))

    lines = [f"%global tag {tag}", f"%global srcver {srcver}"]
    for key, macro in ASSETS.items():
        lines.append(f"%global {macro}_url {assets[key]['url']}")
        lines.append(f"%global {macro}_sha256 {assets[key]['sha256']}")
    block = "# BEGIN AUTO-UPDATED\n" + "\n".join(lines) + "\n# END AUTO-UPDATED"

    spec, n = re.subn(r"# BEGIN AUTO-UPDATED\n.*?# END AUTO-UPDATED", block, spec, flags=re.S)
    assert n == 1, "AUTO-UPDATED block not found in spec"
    spec = re.sub(r"^(Version:\s+).*$", rf"\g<1>{rpmver}", spec, count=1, flags=re.M)
    spec = re.sub(r"^(Release:\s+)\d+", r"\g<1>1", spec, count=1, flags=re.M)

    date = datetime.datetime.now(datetime.timezone.utc).strftime("%a %b %d %Y")
    entry = (
        f"* {date} {PACKAGER} - {rpmver}-1\n"
        f"- Update to OpenRCT2 {tag}\n"
        f"  https://github.com/{UPSTREAM}/releases/tag/{tag}\n\n"
    )
    spec = spec.replace("%changelog\n", "%changelog\n" + entry, 1)

    with open(SPEC, "w") as f:
        f.write(spec)

    set_output(updated="true", version=rpmver)
    return 0


if __name__ == "__main__":
    sys.exit(main())
