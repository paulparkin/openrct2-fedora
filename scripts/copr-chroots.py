#!/usr/bin/env python3
"""Print the COPR chroots to build for: the two newest stable Fedora releases
plus Rawhide, for each architecture in $COPR_ARCHES (default "x86_64 aarch64").

Stable releases come from Bodhi; each candidate is checked against
`copr-cli list-chroots` so a chroot COPR doesn't offer is never requested.
Output is space-separated, e.g. "fedora-44-x86_64 fedora-45-x86_64 ...".
"""

import json
import os
import re
import subprocess
import sys
import urllib.request

BODHI = "https://bodhi.fedoraproject.org/releases/?state=current&rows_per_page=100"
NUM_STABLE = int(os.environ.get("NUM_STABLE", "2"))


def main() -> int:
    arches = os.environ.get("COPR_ARCHES", "x86_64 aarch64").split()

    req = urllib.request.Request(BODHI, headers={"User-Agent": "openrct2-fedora-updater"})
    with urllib.request.urlopen(req, timeout=60) as r:
        releases = json.load(r)["releases"]
    versions = sorted(
        {int(m.group(1)) for rel in releases
         if rel["id_prefix"] == "FEDORA" and (m := re.fullmatch(r"F(\d+)", rel["name"]))},
        reverse=True,
    )[:NUM_STABLE]
    if len(versions) < NUM_STABLE:
        print(f"Only found Fedora releases {versions} in Bodhi", file=sys.stderr)
        return 1

    available = set(subprocess.run(
        ["copr-cli", "list-chroots"], check=True, capture_output=True, text=True
    ).stdout.split())

    chroots = []
    for release in [str(v) for v in sorted(versions)] + ["rawhide"]:
        for arch in arches:
            name = f"fedora-{release}-{arch}"
            if name in available:
                chroots.append(name)
            else:
                print(f"warning: COPR does not offer {name}; skipping", file=sys.stderr)

    if not chroots:
        print("No usable chroots found", file=sys.stderr)
        return 1
    print(" ".join(chroots))
    return 0


if __name__ == "__main__":
    sys.exit(main())
