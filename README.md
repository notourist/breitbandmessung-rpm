# breitbandmessung-installer

**Slopped** RPM that installs the [Festnetz-Check](https://breitbandmessung.de/festnetz/geschwindigkeit)
desktop app of the Breitbandmessung (zafaco GmbH) on RPM-based distributions
such as openSUSE or Fedora.

## Build

```sh
sudo zypper in rpm-build python3      # openSUSE
sudo dnf install rpm-build python3    # Fedora

./build.sh
```

The build needs no network access and produces
`breitbandmessung-installer-<version>.x86_64.rpm`.

## Install / update / remove

```sh
sudo zypper in ./breitbandmessung-installer-*.x86_64.rpm   # or: sudo dnf install ...
```

The download happens at the end of the installation (`%posttrans`), so the
machine must be online. If it fails, the package stays installed and you can
retry with:

```sh
sudo breitbandmessung-update
```

The same command updates the app to the latest upstream version.
`sudo zypper rm breitbandmessung-installer` uninstalls everything.

## Notes

- The app may send the reported OS ("Ubuntu 24.04") along with its
  measurement results.
- The download is verified only by HTTPS and some sanity checks. Upstream
  replaces the file at the same URL for new versions, so a checksum cannot be
  pinned.
- If a new upstream version no longer matches the patch, `breitbandmessung-update`
  stops before touching the installed app. Inspect the module with
  `python3 src/asar.py extract <app.asar> /node_modules/bizzby-lsb-release/lib/lsb-release.js out.js`.
- Physical interfaces still count. For a Messkampagne, the computer must be
  connected by exactly one LAN cable and WLAN must not be connected.
- `.gitignore` excludes `*.deb` and `*.rpm` so vendor files are never committed.
