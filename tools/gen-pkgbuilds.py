#!/usr/bin/env python3
"""Generate the PKGBUILDs under packages/ from the table below.

The table follows the Debian packaging of the same project (build and runtime
dependencies), translated to Arch package names. Run from the repository root:
    python3 -I tools/gen-pkgbuilds.py
"""
import os, textwrap

ORG = 'https://github.com/dot-linux'
TOOLKIT_DEPS = ['orbital-toolkit']

# name: (repo, description, license, depends, makedepends, extra cmake flags, kind)
# kind: cmake (default) | any (architecture independent) | special
P = {}
def pkg(name, repo, desc, lic, depends, make=(), flags='', kind='cmake', **kw):
    P[name] = dict(repo=repo, desc=desc, lic=lic, depends=list(depends), make=list(make), flags=flags, kind=kind, **kw)

BSD = 'BSD-3-Clause'
GL = ['libglvnd', 'wayland', 'libxkbcommon', 'systemd-libs', 'fontconfig', 'freetype2', 'harfbuzz', 'icu']

pkg('orbital-toolkit', 'orbital-toolkit', 'Orbital UI toolkit: a Wayland client toolkit drawing with Skia on GLES', BSD,
    GL + ['libpng', 'libjpeg-turbo', 'zlib', 'expat', 'libwebp', 'libtiff', 'libheif', 'libjxl'],
    ['cmake', 'clang', 'gn', 'ninja', 'python', 'pkgconf', 'wayland-protocols', 'git'],
    kind='toolkit')
pkg('orbital-framework', 'orbital-framework', 'Orbital system clients and services libraries (audio, network, Bluetooth, power, PDF)', BSD,
    ['orbital-toolkit', 'abseil-cpp', 'fontconfig', 'freetype2', 'harfbuzz', 'highway', 'icu', 'libjpeg-turbo', 'lcms2',
     'openjpeg2', 'libpng', 'systemd-libs', 'pipewire', 'zlib', 'bluez', 'gnome-keyring', 'networkmanager',
     'pipewire-pulse', 'upower', 'wireplumber'],
    ['cmake', 'pkgconf', 'git', 'python', 'clang', 'ninja'], kind='framework')
pkg('orbital-qt-plugins', 'qt-plugins', 'Qt 6 platform plugins that make Qt applications look right on Orbital', BSD,
    ['qt6-base', 'qt6-declarative', 'libheif', 'libjxl', 'librsvg', 'wayland'],
    ['cmake', 'pkgconf', 'wayland-protocols', 'git', 'vulkan-headers'],
    '-DBUILD_TESTING=OFF -DQT_PATHS_EXECUTABLE=/usr/lib/qt6/bin/qtpaths6')
pkg('orbital-icon-theme', 'icons', 'The Orbital icon theme', 'GPL-3.0-only', [], ['cmake', 'gtk-update-icon-cache', 'git'], kind='any',
    install='icon-theme')
pkg('orbital-wallpapers', 'wallpapers', 'Orbital wallpapers and account pictures', 'LicenseRef-Unsplash', [], ['cmake', 'git'], kind='any')
pkg('orbital-plymouth-theme', 'plymouth-theme', 'Orbital boot splash (Plymouth) and boot menu (GRUB) themes', ['GPL-3.0-only', 'GPL-2.0-or-later'],
    ['plymouth'], ['git'], kind='plymouth')
pkg('orbital-core', 'orbital-core', 'Orbital core services: appearance, sessions, policies, screen recording', BSD,
    ['orbital-toolkit', 'orbital-framework', 'accountsservice', 'acl', 'orbital-update', 'polkit', 'gsettings-desktop-schemas', 'wayland',
     'ffmpeg', 'libva', 'libdrm', 'mesa', 'systemd-libs', 'fontconfig', 'icu', 'pipewire'],
    ['cmake', 'pkgconf', 'wayland-protocols', 'git'], '-DBUILD_TESTING=OFF',
    opt=['libva-mesa-driver: hardware video decoding'], tmpfiles='orbital-core')
pkg('orbital-dm', 'orbital-dm', 'Orbital display manager: login screen and session start', BSD,
    ['orbital-toolkit', 'orbital-compositor', 'pam', 'systemd-libs', 'libdrm'], ['cmake', 'pkgconf', 'git'], '-DBUILD_TESTING=OFF',
    sysusers='orbital-dm', install='dm')
pkg('lzfse', 'lzfse', 'LZFSE compression library and command line tool (Apple, BSD-3-Clause)', BSD, [], ['cmake', 'ninja'], kind='lzfse')
pkg('orbital-filemanager', 'filemanager', 'Orbital file manager', BSD,
    ['orbital-toolkit', 'orbital-framework', 'udisks2', 'util-linux', 'fuse3', 'libarchive', 'bzip2', 'icu', 'lzfse', 'xz', 'libmtp',
     'smbclient', 'libssh', 'systemd-libs', 'libzip', 'zlib'],
    ['cmake', 'pkgconf', 'git'], '-DBUILD_TESTING=OFF')
pkg('orbital-ghostty-vt', 'orbital-ghostty-vt', 'libghostty-vt as a static library for building orbital-terminal', 'MIT', [], ['curl'],
    kind='ghostty')
pkg('orbital-terminal', 'terminal', 'Orbital terminal emulator', 'MIT', ['orbital-toolkit', 'pcre2', 'libxkbcommon'],
    ['cmake', 'pkgconf', 'orbital-ghostty-vt', 'git'], '-DBUILD_TESTING=OFF')
pkg('xdg-desktop-portal-orbital', 'xdg-desktop-portal-orbital', 'xdg-desktop-portal backend for Orbital', BSD,
    ['xdg-desktop-portal', 'orbital-toolkit', 'wayland', 'libdrm', 'mesa', 'pipewire', 'systemd-libs'],
    ['cmake', 'pkgconf', 'wayland-protocols', 'git'], '-DBUILD_TESTING=OFF', opt=['orbital-compositor: the screen to share'])
pkg('orbital-settings', 'settings', 'Orbital settings', BSD,
    ['orbital-toolkit', 'orbital-framework', 'orbital-wallpapers', 'power-profiles-daemon', 'icu', 'libxcrypt', 'expat', 'fontconfig',
     'pipewire', 'systemd-libs', 'libxcursor', 'libxkbcommon'],
    ['cmake', 'pkgconf', 'git'], '-DBUILD_TESTING=OFF')
pkg('orbital-system-monitor', 'system-monitor', 'Orbital system monitor', BSD, ['orbital-toolkit', 'icu'], ['cmake', 'pkgconf', 'git'],
    '-DBUILD_TESTING=OFF')
pkg('orbital-disk-utility', 'disk-utility', 'Orbital disk utility', BSD,
    ['orbital-toolkit', 'btrfs-progs', 'dosfstools', 'e2fsprogs', 'exfatprogs', 'ntfs-3g', 'polkit', 'udisks2', 'xfsprogs'],
    ['cmake', 'git'], '-DBUILD_TESTING=OFF')
pkg('orbital-clock', 'clock', 'Orbital clock: world clocks, alarms, timer, stopwatch', BSD, ['orbital-toolkit', 'tzdata', 'icu', 'pipewire'],
    ['cmake', 'pkgconf', 'git'], '-DBUILD_TESTING=OFF')
pkg('orbital-text-editor', 'text-editor', 'Orbital text editor', BSD, ['orbital-toolkit', 'icu', 'pcre2'], ['cmake', 'pkgconf', 'git'],
    '-DBUILD_TESTING=OFF')
pkg('orbital-video-player', 'video-player', 'Orbital video player', BSD, ['orbital-toolkit', 'icu', 'mpv'], ['cmake', 'pkgconf', 'git'],
    '-DBUILD_TESTING=OFF')
pkg('orbital-calendar', 'calendar', 'Orbital calendar', BSD, ['orbital-toolkit', 'curl', 'libical', 'icu'], ['cmake', 'pkgconf', 'git'],
    '-DBUILD_TESTING=OFF')
pkg('orbital-calculator', 'calculator', 'Orbital calculator', BSD, ['orbital-toolkit'], ['cmake', 'git'], '-DBUILD_TESTING=OFF')
pkg('orbital-preview', 'preview', 'Orbital image and PDF viewer', BSD, ['orbital-toolkit', 'orbital-framework', 'libpng'],
    ['cmake', 'gettext', 'pkgconf', 'git'], '-DBUILD_TESTING=OFF')
pkg('orbital-compositor', 'orbital-compositor', 'Orbital Wayland compositor and desktop shell', ['BSD-3-Clause', 'APSL-2.0'],
    ['orbital-toolkit', 'orbital-framework', 'wayland', 'seatd', 'libdrm', 'mesa', 'libglvnd', 'libxkbcommon', 'libinput',
     'systemd-libs', 'pam', 'pipewire', 'harfbuzz', 'freetype2', 'fontconfig', 'icu', 'libxcb', 'xcb-util', 'xcb-util-wm',
     'xorg-xwayland', 'pipewire'],
    ['cmake', 'pkgconf', 'wayland-protocols', 'git'], '-DBUILD_TESTING=OFF -DDOT_ENABLE_XWAYLAND=ON',
    opt=['appmenu-gtk-module: menus of GTK applications in the menu bar'])
pkg('orbital-computer-use', 'orbital-computer-use', 'Lets MCP agents see and drive the Orbital desktop through the compositor', BSD,
    ['orbital-compositor'], ['cargo', 'git'], kind='cargo')
pkg('orbital-installer', 'orbital-installer', 'Orbital installer', BSD,
    ['orbital-toolkit', 'orbital-install', 'polkit', 'util-linux'], ['cmake', 'pkgconf', 'git'], '-DBUILD_TESTING=OFF')

pkg('orbital-immutable', None, 'Read-only system for Orbital: orbital-lock, orbital-unlock, snapshots and a pacman wrapper that opens and closes it', BSD,
    ['btrfs-progs', 'util-linux', 'pacman', 'polkit'], [], kind='immutable')

pkg('orbital-update', None, 'Update tool of Orbital: lists and installs updates and software for the desktop (replaces PackageKit)', BSD,
    ['pacman', 'pacman-contrib', 'polkit'], [], kind='update')

pkg('orbital-install', None, 'Installs Orbital on a disk or into an image: GPT, btrfs subvolumes of ADR 0002, GRUB for BIOS and UEFI, the Orbital desktop', BSD,
    ['arch-install-scripts', 'btrfs-progs', 'dosfstools', 'gptfdisk', 'util-linux', 'grub', 'pacman', 'coreutils'], [], kind='install')

pkg('orbital-branding', None, 'Makes the system call itself Orbital: os-release and /etc/issue', BSD, ['filesystem'], [], kind='branding')
pkg('orbital-fastfetch', None, 'fastfetch with the Orbital logo and an Orbital configuration', BSD, ['fastfetch'], [], kind='fastfetch')

# The Orbital Store (ADR 0010): a system application, updated in Settings like the rest; its
# code lives with the store in the dot-linux-apps organization.
pkg('orbital-store', 'store-app', 'Orbital Store: applications chosen by Orbital, installed and updated one at a time', BSD,
    ['orbital-toolkit', 'orbital-framework', 'orbital-update', 'curl'], ['cmake', 'git'], '-DBUILD_TESTING=OFF',
    org='https://github.com/dot-linux-apps')

DESKTOP = ['orbital-calculator', 'orbital-calendar', 'orbital-clock', 'orbital-compositor', 'orbital-core', 'orbital-disk-utility', 'orbital-dm',
           'orbital-filemanager', 'orbital-framework', 'orbital-icon-theme', 'orbital-plymouth-theme', 'orbital-preview', 'orbital-qt-plugins',
           'orbital-settings', 'orbital-system-monitor', 'orbital-terminal', 'orbital-text-editor', 'orbital-toolkit', 'orbital-video-player',
           'orbital-wallpapers', 'orbital-update', 'orbital-store', 'xdg-desktop-portal-orbital', 'sound-theme-freedesktop',
           # Debian recommends these; the design font is Inter (56-orbital-sans.conf), with Noto for the rest.
           'inter-font', 'noto-fonts', 'noto-fonts-cjk', 'noto-fonts-emoji', 'orbital-branding', 'orbital-fastfetch']
pkg('orbital-desktop', None, 'The Orbital desktop: installs every Orbital component', BSD, DESKTOP, [], kind='meta',
    opt=['orbital-computer-use: agent control of the desktop', 'firefox: web browser',
         'orbital-immutable: read-only system with orbital-lock and orbital-unlock (needs the btrfs layout of ADR 0002)'])

def ver(repo):
    return {'orbital-toolkit':'1.0','orbital-framework':'1.0','orbital-ghostty-vt':'1.0.1'}.get(repo, '1.0')

HEAD = '# Maintainer: Orbital\n'

def arr(name, items):
    items = list(dict.fromkeys(items))
    return f"{name}=({' '.join(chr(39) + i + chr(39) for i in items)})\n" if items else ''

def common(name, d, arch='(x86_64 aarch64)'):
    repo = d['repo']; lic = d['lic'] if isinstance(d['lic'], list) else [d['lic']]
    s = HEAD
    s += f"pkgname={name}\npkgver={ver(repo)}\npkgrel=1\npkgdesc='{d['desc']}'\narch={arch}\n"
    s += f"url='{d.get('org', ORG)}/{repository_slug(repo) or 'arch'}'\nlicense=({' '.join(chr(39)+l+chr(39) for l in lic)})\n"
    make = d['make'] + (['ninja'] if 'cmake' in d['make'] else [])
    s += arr('depends', d['depends']) + arr('makedepends', make)
    if d.get('opt'): s += arr('optdepends', d['opt'])
    s += "options=('!debug')\n"
    return s

def repository_slug(repo):
    # GitHub repositories retain their existing slugs during the code migration.
    if repo and repo.startswith('orbital-'):
        return 'dot-' + repo.removeprefix('orbital-')
    if repo == 'xdg-desktop-portal-orbital':
        return 'xdg-desktop-portal-dot'
    return repo


def VCS_SRC(repo, org=ORG):
    slug = repository_slug(repo)
    source = f'git+{org}/{slug}.git#branch=main'
    if slug != repo:
        source = f'{repo}::{source}'
    return f"""source=("{source}")\nsha256sums=('SKIP')\n"""

PKGVER = lambda repo, base: f'''
pkgver() {{
  cd {repo}
  printf '{base}.r%s.g%s' "$(git rev-list --count HEAD)" "$(git rev-parse --short HEAD)"
}}
'''
LICENSE_INSTALL = lambda repo: f'  install -Dm644 {repo}/LICENSE -t "$pkgdir/usr/share/licenses/$pkgname/"\n'

def cmake_build(repo, flags, pre='', src=None):
    return f'''
build() {{
{pre}  cmake -S {repo} -B build -G Ninja -DCMAKE_BUILD_TYPE=Release -DCMAKE_INSTALL_PREFIX=/usr \\
    -DCMAKE_INSTALL_LIBDIR=lib -DCMAKE_INSTALL_LIBEXECDIR=lib {flags}
  cmake --build build
}}

package() {{
  DESTDIR="$pkgdir" cmake --install build
{LICENSE_INSTALL(repo)}}}
'''

def gen(name, d):
    repo = d['repo']; kind = d['kind']; out = os.path.join('packages', name); os.makedirs(out, exist_ok=True)
    extra_files = {}
    if kind == 'meta':
        s = HEAD + f"pkgname={name}\npkgver=1.0\npkgrel=1\npkgdesc='{d['desc']}'\narch=(any)\nurl='{ORG}/dot'\nlicense=('{BSD}')\n"
        s += arr('depends', d['depends']) + arr('optdepends', d['opt'])
        s += "source=(orbital-nouveau-atomic.conf)\nsha256sums=('SKIP')\n\npackage() {\n"
        s += "  install -Dm644 orbital-nouveau-atomic.conf \"$pkgdir/etc/modprobe.d/orbital-nouveau-atomic.conf\"\n}\n"
        extra_files['orbital-nouveau-atomic.conf'] = open('files/orbital-nouveau-atomic.conf').read()
    elif kind == 'any' and name == 'orbital-wallpapers':
        s = common(name, d, '(any)') + VCS_SRC(repo) + PKGVER(repo, '1.0') + cmake_build(repo, '')
    elif kind == 'any':
        s = common(name, d, '(any)') + f"install={name}.install\n" + VCS_SRC(repo) + PKGVER(repo, '1.0') + cmake_build(repo, '')
        extra_files[f'{name}.install'] = '''post_install() {
  gtk-update-icon-cache -q -t -f usr/share/icons/Dot 2>/dev/null || true
}
post_upgrade() { post_install; }
'''
    elif kind == 'plymouth':
        s = common(name, d, '(any)') + f"install={name}.install\n" + VCS_SRC(repo) + PKGVER(repo, '1.0')
        s += f'''
package() {{
  cd {repo}
  install -d "$pkgdir/usr/share/plymouth/themes" "$pkgdir/usr/share/grub/themes"
  cp -a orbital-logo orbital-text "$pkgdir/usr/share/plymouth/themes/"
  cp -a grub/dot "$pkgdir/usr/share/grub/themes/"
  install -Dm644 LICENSE -t "$pkgdir/usr/share/licenses/$pkgname/" 2>/dev/null || true
}}
'''
        extra_files[f'{name}.install'] = '''post_install() {
  # Make the Orbital splash the default unless the administrator chose another.
  if ! grep -q '^Theme=' /etc/plymouth/plymouthd.conf 2>/dev/null; then
    plymouth-set-default-theme orbital-logo 2>/dev/null || true
  fi
  echo "==> Add the plymouth hook to HOOKS in /etc/mkinitcpio.conf and rebuild the initramfs to see the splash."
}
'''
    elif kind == 'toolkit':
        s = common(name, d) + VCS_SRC(repo) + PKGVER(repo, '1.0')
        s += cmake_build(repo, '-DBUILD_TESTING=OFF', pre=f'''  # Skia is fetched at its pinned revision; the build uses the system GN.
''')
        s = s.replace('\nbuild() {', f'''
prepare() {{
  cd {repo}
  scripts/fetch-skia.sh
  ln -sf /usr/bin/gn third_party/skia/bin/gn
}}

build() {{''', 1)
        s += ''
    elif kind == 'framework':
        s = common(name, d) + VCS_SRC(repo) + PKGVER(repo, '1.0')
        s += cmake_build(repo, '-DBUILD_TESTING=OFF')
        s = s.replace('\nbuild() {', f'''
prepare() {{
  cd {repo}
  scripts/fetch-pdfium.sh
}}

build() {{''', 1)
    elif kind == 'immutable':
        names = ['orbital-readonly', 'orbital-readonly.service', 'orbital-snapshot', 'orbital-pacman', '00-orbital-snapshot.hook', '90-orbital-grub.hook', '41_dot_snapshots', 'org.orbital.readonly.policy']
        s = HEAD + f"pkgname={name}\npkgver=1.0\npkgrel=1\npkgdesc='{d['desc']}'\narch=(any)\nurl='{ORG}/arch'\nlicense=('{BSD}')\n"
        s += arr('depends', d['depends']) + "options=('!debug')\n"
        s += f"source=({' '.join(names)})\nsha256sums=({' '.join(chr(39) + 'SKIP' + chr(39) for _ in names)})\n"
        s += '''
package() {
  install -Dm755 orbital-readonly orbital-snapshot -t "$pkgdir/usr/bin"
  install -Dm644 orbital-readonly.service -t "$pkgdir/usr/lib/systemd/system"
  printf '#!/bin/sh\\nexec /usr/bin/orbital-readonly disable "$@"\\n' > "$pkgdir/usr/bin/orbital-unlock"
  printf '#!/bin/sh\\nexec /usr/bin/orbital-readonly enable "$@"\\n' > "$pkgdir/usr/bin/orbital-lock"
  chmod 755 "$pkgdir/usr/bin/orbital-unlock" "$pkgdir/usr/bin/orbital-lock"
  install -Dm755 orbital-pacman "$pkgdir/usr/local/bin/pacman"
  install -Dm644 00-orbital-snapshot.hook 90-orbital-grub.hook -t "$pkgdir/usr/share/libalpm/hooks"
  install -Dm755 41_dot_snapshots -t "$pkgdir/etc/grub.d"
  install -Dm644 org.orbital.readonly.policy -t "$pkgdir/usr/share/polkit-1/actions"
}
'''
        for n in names: extra_files[n] = open('files/immutable/' + n).read()
    elif kind == 'update':
        names = ['orbital-update', 'org.orbital.update.policy', '95-orbital-store.hook']
        s = HEAD + f"pkgname={name}\npkgver=1.0\npkgrel=1\npkgdesc='{d['desc']}'\narch=(any)\nurl='{ORG}/arch'\nlicense=('{BSD}')\n"
        s += arr('depends', d['depends']) + "options=('!debug')\n"
        s += f"source=({' '.join(names)})\nsha256sums=({' '.join(chr(39) + 'SKIP' + chr(39) for _ in names)})\n"
        s += '''
package() {
  install -Dm755 orbital-update -t "$pkgdir/usr/bin"
  install -Dm644 org.orbital.update.policy -t "$pkgdir/usr/share/polkit-1/actions"
  install -Dm644 95-orbital-store.hook -t "$pkgdir/usr/share/libalpm/hooks"
}
'''
        for n in names: extra_files[n] = open('files/update/' + n).read()
    elif kind == 'install':
        names = ['orbital-install']
        s = HEAD + f"pkgname={name}\npkgver=1.0\npkgrel=1\npkgdesc='{d['desc']}'\narch=(any)\nurl='{ORG}/arch'\nlicense=('{BSD}')\n"
        s += arr('depends', d['depends']) + "options=('!debug')\n"
        s += f"source=({' '.join(names)})\nsha256sums=({' '.join(chr(39) + 'SKIP' + chr(39) for _ in names)})\n"
        s += '''
package() {
  install -Dm755 orbital-install -t "$pkgdir/usr/bin"
}
'''
        for n in names: extra_files[n] = open('files/install/' + n).read()
    elif kind == 'branding':
        names = ['os-release', 'orbital-branding', '10-orbital-branding.hook']
        s = HEAD + f"pkgname={name}\npkgver=1.0\npkgrel=1\npkgdesc='{d['desc']}'\narch=(any)\nurl='{ORG}/arch'\nlicense=('{BSD}')\n"
        s += arr('depends', d['depends']) + "options=('!debug')\n"
        s += f"source=({' '.join(names)})\nsha256sums=({' '.join(chr(39) + 'SKIP' + chr(39) for _ in names)})\n"
        s += '''
package() {
  install -Dm644 os-release "$pkgdir/usr/share/orbital/os-release"
  install -Dm755 orbital-branding "$pkgdir/usr/bin/orbital-branding"
  install -Dm644 10-orbital-branding.hook -t "$pkgdir/usr/share/libalpm/hooks"
}
'''
        for n in names: extra_files[n] = open('files/branding/' + n).read()
    elif kind == 'fastfetch':
        names = ['config.jsonc', 'logo.txt']
        s = HEAD + f"pkgname={name}\npkgver=1.0\npkgrel=1\npkgdesc='{d['desc']}'\narch=(any)\nurl='{ORG}/arch'\nlicense=('{BSD}')\n"
        s += arr('depends', d['depends']) + "options=('!debug')\n"
        s += f"source=({' '.join(names)})\nsha256sums=({' '.join(chr(39) + 'SKIP' + chr(39) for _ in names)})\n"
        s += '''
package() {
  # fastfetch reads /etc/xdg/fastfetch/config.jsonc when the user has no configuration of their own.
  install -Dm644 config.jsonc "$pkgdir/etc/xdg/fastfetch/config.jsonc"
  install -Dm644 logo.txt "$pkgdir/usr/share/orbital/fastfetch/logo.txt"
}
'''
        for n in names: extra_files[n] = open('files/fastfetch/' + n).read()
    elif kind == 'lzfse':
        s = HEAD + '''pkgname=lzfse
pkgver=1.0
pkgrel=1
pkgdesc='LZFSE compression library and command line tool'
arch=(x86_64 aarch64)
url='https://github.com/lzfse/lzfse'
license=('BSD-3-Clause')
makedepends=('cmake' 'ninja')
source=("lzfse-$pkgver.tar.gz::https://github.com/lzfse/lzfse/archive/refs/tags/lzfse-$pkgver.tar.gz")
sha256sums=('cf85f373f09e9177c0b21dbfbb427efaedc02d035d2aade65eb58a3cbf9ad267')

build() {
  cmake -S "lzfse-lzfse-$pkgver" -B build -G Ninja -DCMAKE_BUILD_TYPE=Release -DCMAKE_INSTALL_PREFIX=/usr \\
    -DCMAKE_INSTALL_LIBDIR=lib -DCMAKE_POLICY_VERSION_MINIMUM=3.5
  cmake --build build
}

package() {
  DESTDIR="$pkgdir" cmake --install build
  install -Dm644 "lzfse-lzfse-$pkgver/LICENSE" -t "$pkgdir/usr/share/licenses/$pkgname/"
}
'''
    elif kind == 'ghostty':
        s = HEAD + f'''pkgname={name}
pkgver=1.0.1
pkgrel=1
pkgdesc='{d['desc']}'
arch=(x86_64 aarch64)
url='https://github.com/ghostty-org/ghostty'
license=('MIT')
makedepends=()
source_x86_64=("zig-x86_64-linux-0.17.1.tar.xz::https://ziglang.org/download/0.17.1/zig-x86_64-linux-0.17.1.tar.xz")
source_aarch64=("zig-aarch64-linux-0.17.1.tar.xz::https://ziglang.org/download/0.17.1/zig-aarch64-linux-0.17.1.tar.xz")
sha256sums_x86_64=('3581863e3cbcfd0fce0efc682ce7e9e93da96668a977791d356a26d2a7e9b17a')
sha256sums_aarch64=('a1546d5646eb184437918d6635ca6b762a0e889eac09cef720ee7a1ed3fe7795')
source=("libghostty-vt-$pkgver.tar.gz::https://release.files.ghostty.org/libghostty-vt/$pkgver/libghostty-vt-$pkgver.tar.gz"
        "libghostty-vt-$pkgver-deps.tar.gz::https://release.files.ghostty.org/libghostty-vt/$pkgver/libghostty-vt-$pkgver-deps.tar.gz"
        orbital-ghostty-vt.pc.in)
sha256sums=('333dfce97641ef9b536bb9e08907ad86abaaada50e8f7417b70d9284adef37aa'
            '91a4e10960a52bf5bf4b15aa2a2cddaff8a89d6cd903d3055bda4fd17de3356d'
            'SKIP')
noextract=("libghostty-vt-$pkgver-deps.tar.gz")
options=(!strip !debug staticlibs)

prepare() {{
  mkdir -p zigdeps
  tar -xzf "libghostty-vt-$pkgver-deps.tar.gz" -C zigdeps --strip-components=1
}}

build() {{
  export PATH="$srcdir/zig-$CARCH-linux-0.17.1:$PATH"
  export ZIG_GLOBAL_CACHE_DIR="$srcdir/zig-cache"
  cd "libghostty-vt-$pkgver"
  zig build --system "$srcdir/zigdeps" -Dcpu=baseline -Doptimize=ReleaseFast \\
    --prefix "$srcdir/stage/usr" --prefix-lib-dir lib/orbital-ghostty-vt --prefix-include-dir include/orbital-ghostty-vt
}}

package() {{
  # Names and paths of its own, so a distribution's libghostty-vt can be installed beside it.
  install -Dm644 "$srcdir/stage/usr/lib/orbital-ghostty-vt/libghostty-vt.a" -t "$pkgdir/usr/lib/orbital-ghostty-vt/"
  install -d "$pkgdir/usr/include/orbital-ghostty-vt"
  cp -a "$srcdir/stage/usr/include/orbital-ghostty-vt/ghostty" "$pkgdir/usr/include/orbital-ghostty-vt/"
  install -d "$pkgdir/usr/lib/pkgconfig"
  sed -e 's|@LIBDIR@|/usr/lib/orbital-ghostty-vt|' -e 's|@INCLUDEDIR@|/usr/include/orbital-ghostty-vt|' \\
      -e "s|@VERSION@|$pkgver|" "$srcdir/orbital-ghostty-vt.pc.in" > "$pkgdir/usr/lib/pkgconfig/orbital-ghostty-vt.pc"
  install -Dm644 "libghostty-vt-$pkgver/LICENSE" -t "$pkgdir/usr/share/licenses/$pkgname/" 2>/dev/null || true
}}
'''
        extra_files['orbital-ghostty-vt.pc.in'] = open('files/orbital-ghostty-vt.pc.in').read()
    elif kind == 'cargo':
        s = common(name, d) + VCS_SRC(repo) + PKGVER(repo, '1.0')
        s += f'''
prepare() {{
  cd {repo}
  # The project's cargo config points at Debian's packaged crates; use crates.io.
  rm -rf .cargo
  cargo fetch --target "$(rustc -vV | sed -n 's/host: //p')"
}}

build() {{
  cd {repo}
  cargo build --release
}}

package() {{
  # The compositor only trusts the server at this path.
  install -Dm755 {repo}/target/release/orbital-computer-use "$pkgdir/usr/bin/orbital-computer-use"
{LICENSE_INSTALL(repo)}}}
'''
    else:
        s = common(name, d) + VCS_SRC(repo, d.get('org', ORG)) + PKGVER(repo, '1.0') + cmake_build(repo, d['flags'])
    # install scripts, sysusers, tmpfiles
    if d.get('sysusers'):
        extra_files[f'{name}.sysusers'] = 'u orbital-greeter - "Orbital login screen" /var/lib/orbital-greeter\n'
        s = s.replace("source=(", f"source=({name}.sysusers {name}.tmpfiles ", 1).replace("sha256sums=('SKIP')", "sha256sums=('SKIP' 'SKIP' 'SKIP')", 1)
        # sysusers only records the greeter's home. Its compositor keeps the crash markers of external
        # screens there, and leaves such a screen off when it cannot write one.
        extra_files[f'{name}.tmpfiles'] = ('d /var/lib/orbital-dm 0755 root root -\n'
                                           'd /var/lib/orbital-greeter 0700 orbital-greeter orbital-greeter -\n')
        s = s.replace('package() {', f'package() {{\n  install -Dm644 "$srcdir/{name}.sysusers" "$pkgdir/usr/lib/sysusers.d/{name}.conf"\n  install -Dm644 "$srcdir/{name}.tmpfiles" "$pkgdir/usr/lib/tmpfiles.d/{name}.conf"', 1)
        s = s.replace('install=dm.install', '')
        # Arch has no common-* stacks; the upstream PAM files are replaced by ones of our own.
        extra_files['orbital-dm.pam'] = open('files/orbital-dm.pam').read()
        extra_files['orbital-dm-greeter.pam'] = open('files/orbital-dm-greeter.pam').read()
        s = s.replace("source=(orbital-dm.sysusers orbital-dm.tmpfiles ", "source=(orbital-dm.sysusers orbital-dm.tmpfiles orbital-dm.pam orbital-dm-greeter.pam ", 1)
        s = s.replace("sha256sums=('SKIP' 'SKIP' 'SKIP')", "sha256sums=('SKIP' 'SKIP' 'SKIP' 'SKIP' 'SKIP')", 1)
        s = s.replace('  install -Dm644 orbital-dm/LICENSE', '  install -Dm644 "$srcdir/orbital-dm.pam" "$pkgdir/etc/pam.d/orbital-dm"\n  install -Dm644 "$srcdir/orbital-dm-greeter.pam" "$pkgdir/etc/pam.d/orbital-dm-greeter"\n  install -Dm644 orbital-dm/LICENSE', 1)
        s += ''
    if d.get('tmpfiles') == 'orbital-core':
        extra_files['orbital-core.tmpfiles'] = ('d /Applications 2775 root wheel -\n'
                                            'a+ /Applications - - - - g:wheel:rwx,d:g:wheel:rwx\n'
                                            'd /Volumes 1777 root root -\n')
        s = s.replace("source=(", "source=(orbital-core.tmpfiles ", 1).replace("sha256sums=('SKIP')", "sha256sums=('SKIP' 'SKIP')", 1)
        # The system ships /Applications and /Volumes as empty mount points: on an immutable root they cannot be
        # created at boot. /Applications is a writable subvolume, /Volumes a tmpfs (ADR 0002); tmpfiles only sets
        # their mode and ACL.
        s = s.replace('package() {', 'package() {\n  install -Dm644 "$srcdir/orbital-core.tmpfiles" "$pkgdir/usr/lib/tmpfiles.d/orbital-core.conf"\n  install -dm2775 "$pkgdir/Applications"\n  install -dm1777 "$pkgdir/Volumes"', 1)
    if kind in ('meta', 'immutable', 'update', 'install', 'branding', 'fastfetch'):
        # Made of files of this repository, with nothing upstream to count: the number of
        # commits keeps the version rising, so that pacman sees a change as an update.
        s += '''
pkgver() {
  printf '1.0.r%s' "$(git -C "$startdir" rev-list --count HEAD)"
}
'''
    with open(os.path.join(out, 'PKGBUILD'), 'w') as f: f.write(s)
    for fn, text in extra_files.items():
        with open(os.path.join(out, fn), 'w') as f: f.write(text)

for n, d in P.items(): gen(n, d)

# build order: depth first over depends and makedepends that are Orbital packages
order = []
def visit(n, seen=()):
    if n in order or n not in P: return
    for x in P[n]['depends'] + P[n]['make']: visit(x)
    order.append(n)
for n in P:
    if not P[n].get("skip"): visit(n)
open('build-order', 'w').write('# Packages in the order they can be built (dependencies first).\n' + '\n'.join(order) + '\n')
print(len(P), 'packages; order:', ' '.join(order))
