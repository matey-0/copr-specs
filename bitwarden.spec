%global debug_package %{nil}
%global _build_id_links none
%global __os_install_post %{nil}
%global __provides_exclude_from ^/opt/Bitwarden/
%global __requires_exclude ^(libffmpeg\.so|libc\.musl)

Name:           bitwarden
Version:        2026.11.2
Release:        2%{?dist}
Summary:        A secure and free password manager for all of your devices
License:        GPL-3.0-only
URL:            https://bitwarden.com
ExclusiveArch:  x86_64

Source0:        https://github.com/bitwarden/clients/releases/download/desktop-v%{version}/oss-Bitwarden-%{version}-x86_64.rpm
Source1:        https://raw.githubusercontent.com/bitwarden/clients/desktop-v%{version}/LICENSE_GPL.txt

BuildRequires:  desktop-file-utils

Requires:       at-spi2-core
Requires:       gtk3
Requires:       libnotify
Requires:       libXScrnSaver
Requires:       libXtst
Requires:       libuuid
Requires:       nss
Requires:       xdg-utils

%description
Bitwarden is a secure and free password manager for all of your devices.
Store, share and sync logins, cards and identities with end-to-end encryption.

This package re-wraps the upstream prebuilt Linux RPM for Fedora. It is not an
official Bitwarden package.

%prep
%setup -q -c -T

pkg_name="$(rpm -qp --qf '%%{NAME}' %{SOURCE0})"
pkg_ver="$(rpm -qp --qf '%%{VERSION}' %{SOURCE0})"
if [ "${pkg_name}" != "bitwarden" ] || [ "${pkg_ver}" != "%{version}" ]; then
    echo "Unexpected upstream RPM: ${pkg_name}-${pkg_ver} (wanted bitwarden-%{version})" >&2
    exit 1
fi

rpm2cpio %{SOURCE0} | cpio --quiet -idmu
cp -p %{SOURCE1} LICENSE_GPL.txt

for f in opt/Bitwarden/bitwarden \
         usr/share/applications/bitwarden.desktop; do
    test -e "$f" || { echo "Missing expected file: $f" >&2; exit 1; }
done

%build

%install
mkdir -p %{buildroot}
cp -a opt usr %{buildroot}/

rm -rf %{buildroot}/usr/lib/.build-id
rmdir --ignore-fail-on-non-empty %{buildroot}/usr/lib 2>/dev/null || :
rm -f  %{buildroot}/bitwarden.spec

chmod -R u+rwX,go+rX,go-w %{buildroot}/opt/Bitwarden

install -d %{buildroot}%{_bindir}
ln -s /opt/Bitwarden/bitwarden %{buildroot}%{_bindir}/bitwarden

%check
desktop-file-validate %{buildroot}%{_datadir}/applications/bitwarden.desktop
test -x %{buildroot}/opt/Bitwarden/bitwarden

%files
%license LICENSE_GPL.txt
%{_bindir}/bitwarden
/opt/Bitwarden/
%{_datadir}/applications/bitwarden.desktop
%{_datadir}/icons/hicolor/*/apps/bitwarden.png

