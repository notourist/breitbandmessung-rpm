# Installer package for the Festnetz-Check (Breitbandmessung) desktop app.
#
# The vendor's .deb is NOT included (unclear license). On installation the
# package downloads it from download.breitbandmessung.de, patches the OS check
# (the app then believes it runs on Ubuntu 24.04) and the LAN detection
# (iproute2 instead of net-tools, virtual interfaces ignored) and installs the
# app to /opt/Festnetz-Check. Uninstalling the package removes the app again.

Name:           breitbandmessung-installer
Version:        1.1
Release:        1
Summary:        Downloads and installs the Festnetz-Check (Breitbandmessung) app
License:        MIT
URL:            https://breitbandmessung.de/festnetz/geschwindigkeit
Source0:        breitbandmessung-update
Source1:        asar.py
Source2:        lsb-release-ubuntu.patch
Source3:        network-linux-iproute.patch
# The downloaded app is x86_64 only.
ExclusiveArch:  x86_64
BuildRequires:  python3

Requires:       /usr/bin/ar
Requires:       /usr/bin/curl
Requires:       /usr/bin/patch
Requires:       /usr/bin/python3
Requires:       /usr/bin/tar
Requires:       /usr/bin/xz
Requires:       /usr/bin/unshare
Requires:       /usr/bin/ip
Recommends:     libappindicator3-1
Requires(posttrans): /usr/bin/ar /usr/bin/curl /usr/bin/patch /usr/bin/python3 /usr/bin/tar /usr/bin/xz
# Replaces the earlier repackaged-.deb RPM.
Obsoletes:      breitbandmessung <= 3.13.0-1062

%global debug_package %{nil}

%description
Downloads the official Festnetz-Check .deb from the Breitbandmessung website
during installation, patches it and installs it to /opt/Festnetz-Check:
- the bundled lsb-release module reports Ubuntu 24.04 (the app only
  accepts an allowlist of distributions),
- LAN detection uses iproute2 instead of netstat/ifconfig and ignores
  virtual interfaces (Docker, bridges, VPN tunnels).

The app is not contained in this package. Run "breitbandmessung-update" as
root to update it to the latest upstream version.

%prep
%setup -q -c -T
cp %{SOURCE0} %{SOURCE1} %{SOURCE2} %{SOURCE3} .
python3 -m py_compile asar.py

%build

%install
install -D -m 0755 breitbandmessung-update %{buildroot}%{_sbindir}/breitbandmessung-update
install -D -m 0644 asar.py %{buildroot}%{_datadir}/%{name}/asar.py
install -D -m 0644 lsb-release-ubuntu.patch %{buildroot}%{_datadir}/%{name}/lsb-release-ubuntu.patch
install -D -m 0644 network-linux-iproute.patch %{buildroot}%{_datadir}/%{name}/network-linux-iproute.patch
mkdir -p %{buildroot}/opt/Festnetz-Check %{buildroot}%{_sharedstatedir}/%{name}

# posttrans: runs after the whole transaction, so files of an obsoleted
# package are already gone and cannot clobber the freshly installed app.
%posttrans
if ! %{_sbindir}/breitbandmessung-update; then
    echo "breitbandmessung: installation of the app failed (see above)." >&2
    echo "breitbandmessung: retry with: sudo breitbandmessung-update" >&2
fi
exit 0

# preun: remove the app (and its alternative) before rpm deletes anything.
%preun
if [ "$1" -eq 0 ]; then
    %{_sbindir}/breitbandmessung-update --remove || true
fi
exit 0

%files
%{_sbindir}/breitbandmessung-update
%{_datadir}/%{name}
%ghost %dir /opt/Festnetz-Check
%ghost %dir %{_sharedstatedir}/%{name}
