# openrct2-fedora

Fedora RPM packaging for [OpenRCT2](https://github.com/OpenRCT2/OpenRCT2), built
automatically on [COPR](https://copr.fedorainfracloud.org) for the two newest
Fedora releases and Rawhide.

## Install

```sh
sudo dnf copr enable <copr-username>/openrct2
sudo dnf install openrct2
```

You need the data files from a legal copy of RollerCoaster Tycoon 2 (or RCT
Classic). OpenRCT2 asks where they are on first launch.

## How it works

`.github/workflows/copr.yml` runs daily, on manual dispatch, and whenever
`openrct2.spec` is pushed to `main`:

1. `scripts/update-spec.py` checks the latest upstream GitHub release. If it is
   newer than the spec, it updates the version and the pinned objects, title
   sequences, sound and music assets (URLs and SHA-256 checksums from upstream's
   `assets.json`) and adds a changelog entry.
2. `scripts/copr-chroots.py` asks Bodhi for the current Fedora releases and
   picks the newest two plus Rawhide, for each arch in `COPR_ARCHES`.
3. The COPR project is created if missing, and its chroot list is set to
   those chroots, so old Fedora releases drop out as new ones arrive.
4. An SRPM is built (all sources are bundled, so the COPR build needs no
   network) and submitted with `copr-cli build`, which waits for the result.
5. If a new release was packaged and the build succeeded, the updated spec is
   committed back to `main`. If the build fails, nothing is committed and the
   next scheduled run tries again.

## Setup

1. Log in at <https://copr.fedorainfracloud.org/api/> and copy the generated
   config (the contents of `~/.config/copr`).
2. In this GitHub repo go to **Settings → Secrets and variables → Actions** and
   add a repository **secret** named `COPR_CONFIG` with that content.
3. Optional repository **variables**:
   - `COPR_PROJECT`: COPR project name (default `openrct2`)
   - `COPR_ARCHES`: space-separated arches (default `x86_64 aarch64`)
   - `PACKAGER`: name and email for auto-generated changelog entries
4. Run the workflow once from the **Actions** tab ("Run workflow").

COPR API tokens expire after 180 days. When builds start failing with an
authentication error, regenerate the token and update the `COPR_CONFIG` secret.

## Packaging changes

Edit `openrct2.spec` below the `AUTO-UPDATED` block, bump `Release`, add a
`%changelog` entry and push to `main`. The workflow rebuilds it.
