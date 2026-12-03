# The macros in this block are rewritten automatically by
# scripts/update-spec.py (run by .github/workflows/copr.yml) whenever a
# new upstream release appears. Edit anything below the block freely.
# BEGIN AUTO-UPDATED
%global tag v0.5.7
%global srcver 0.5.7
%global objects_url https://github.com/OpenRCT2/objects/releases/download/v1.8.0/objects.zip
%global objects_sha256 949bee5cac9e941be63bb923b792738a507c155a6fea73edab0b23bede21d302
%global title_sequences_url https://github.com/OpenRCT2/title-sequences/releases/download/v0.5.6/title-sequences.zip
%global title_sequences_sha256 37ac28985baf183bae27af72710613595f683dc24892c05989fb6bfd016bdb5d
%global opensfx_url https://github.com/OpenRCT2/OpenSoundEffects/releases/download/v1.0.6/opensound.zip
%global opensfx_sha256 06b90f3e19c216752df441d551b26a9e3e1ba7755bdd2102504b73bf993608be
%global openmusic_url https://github.com/OpenRCT2/OpenMusic/releases/download/v1.6.1/openmusic.zip
%global openmusic_sha256 994b350d3b180ee1cb9619fe27f7ebae3a1a5232840c4bd47a89f33fa89de1a1
# END AUTO-UPDATED

Name:           openrct2
Version:        0.5.7
Release:        1%{?dist}
Summary:        Open source re-implementation of RollerCoaster Tycoon 2

# OpenRCT2 itself is GPLv3+; bundled quickjs-ng and other thirdparty headers
# are MIT; the downloaded objects, title sequences, sounds and music are
# Creative Commons licensed.
License:        GPL-3.0-or-later AND MIT AND CC-BY-4.0 AND CC-BY-SA-4.0
URL:            https://openrct2.io
Source0:        https://github.com/OpenRCT2/OpenRCT2/archive/%{tag}/OpenRCT2-%{srcver}.tar.gz
Source1:        %{objects_url}
Source2:        %{title_sequences_url}
Source3:        %{opensfx_url}
Source4:        %{openmusic_url}

# Upstream only supports little-endian 64-bit targets in practice.
ExclusiveArch:  x86_64 aarch64

BuildRequires:  cmake
BuildRequires:  gcc-c++
BuildRequires:  make
BuildRequires:  unzip
BuildRequires:  desktop-file-utils
BuildRequires:  libappstream-glib
BuildRequires:  cmake(nlohmann_json)
BuildRequires:  pkgconfig(flac)
BuildRequires:  pkgconfig(fontconfig)
BuildRequires:  pkgconfig(freetype2)
BuildRequires:  pkgconfig(gl)
BuildRequires:  pkgconfig(icu-uc)
BuildRequires:  pkgconfig(libcurl)
BuildRequires:  pkgconfig(libpng)
BuildRequires:  pkgconfig(libzip)
BuildRequires:  pkgconfig(libzstd)
BuildRequires:  pkgconfig(ogg)
BuildRequires:  pkgconfig(openssl)
BuildRequires:  pkgconfig(sdl2)
BuildRequires:  pkgconfig(vorbisfile)
BuildRequires:  pkgconfig(zlib)

Requires:       hicolor-icon-theme

%description
OpenRCT2 is an open-source re-implementation of RollerCoaster Tycoon 2 (RCT2),
expanding the game with new features, fixing bugs and raising game limits.

You need a legal copy of RollerCoaster Tycoon 2 (or RollerCoaster Tycoon
Classic) to play; the game data is not included in this package.

%prep
%autosetup -n OpenRCT2-%{srcver} -p1

# Don't let new compiler warnings (e.g. on Rawhide's GCC) fail the build
sed -i 's/ -Werror / /' CMakeLists.txt

# Verify the extra assets against the checksums pinned in upstream's assets.json
sha256sum -c - <<EOF
%{objects_sha256}  %{SOURCE1}
%{title_sequences_sha256}  %{SOURCE2}
%{opensfx_sha256}  %{SOURCE3}
%{openmusic_sha256}  %{SOURCE4}
EOF

# Pre-populate data/ so the build does not need network access. Upstream's
# install step copies data/ verbatim into %%{_datadir}/openrct2.
mkdir -p data/object data/sequence
unzip -q -o %{SOURCE1} -d data/object
unzip -q -o %{SOURCE2} -d data/sequence
unzip -q -o %{SOURCE3} -d data
unzip -q -o %{SOURCE4} -d data

%build
# Upstream builds with -fno-char8_t, which breaks the std::filesystem helpers
# in newer system nlohmann-json (3.12+). OpenRCT2 doesn't use them, so turn
# them off.
export CXXFLAGS="%{build_cxxflags} -DJSON_HAS_FILESYSTEM=0 -DJSON_HAS_EXPERIMENTAL_FILESYSTEM=0"
%cmake \
    -DOPENRCT2_USE_CCACHE=OFF \
    -DDISABLE_DISCORD_RPC=ON \
    -DWITH_TESTS=OFF \
    -DDOWNLOAD_OBJECTS=OFF \
    -DDOWNLOAD_TITLE_SEQUENCES=OFF \
    -DDOWNLOAD_OPENSFX=OFF \
    -DDOWNLOAD_OPENMUSIC=OFF \
    -DDOWNLOAD_REPLAYS=OFF
%cmake_build

%install
%cmake_install

%check
desktop-file-validate %{buildroot}%{_datadir}/applications/*.desktop
appstream-util validate-relax --nonet %{buildroot}%{_metainfodir}/*.xml || :

%files
%license licence.txt
# Installed by upstream's CMake; the game reads files from here (DOCDIR)
%{_docdir}/%{name}/
%{_bindir}/openrct2
%{_bindir}/openrct2-cli
%{_libdir}/libopenrct2.so
%{_datadir}/openrct2/
%{_datadir}/applications/io.openrct2.*.desktop
%{_datadir}/icons/hicolor/*/apps/openrct2.png
%{_datadir}/icons/hicolor/scalable/apps/openrct2.svg
%{_datadir}/mime/packages/openrct2.xml
%{_metainfodir}/io.openrct2.openrct2.appdata.xml
%{_mandir}/man6/openrct2*.6*

%changelog
* Thu Dec 03 2026 Paul Parkin <paul@paulparkin.org> - 0.5.7-1
- Initial package of OpenRCT2 v0.5.7
