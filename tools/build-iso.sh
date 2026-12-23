#!/usr/bin/env bash
# Builds the Orbital live ISO from iso/ with mkarchiso (package archiso). Run as root
# on Arch Linux, or in an archlinux container started with --privileged:
#
#   ./tools/build-iso.sh [PROFILE_DIR] [OUT_DIR]     # defaults: iso out/iso
#
# With a repository of Orbital packages (ORBITAL_REPO_DIR; on x86_64, out/ when build.sh
# left orbital.db there), the live system is built from those packages and the ISO
# carries them in /opt/orbital/repo, where orbital-install takes them from: an
# installation then needs Arch's mirrors only, not a published Orbital repository.
#
# The work directory (several GB) is under /var/tmp and removed afterwards.
set -Eeuo pipefail
here=$(cd "$(dirname "$0")/.." && pwd)
profile=$(realpath "${1:-$here/iso}")
out=${2:-$here/out/iso}
[[ $EUID -eq 0 ]] || { echo "run as root" >&2; exit 2; }
command -v mkarchiso >/dev/null || { echo "mkarchiso is missing: pacman -S archiso" >&2; exit 2; }
work=$(mktemp -d /var/tmp/orbital-iso.XXXXXX)
trap 'rm -rf "$work"' EXIT
if [[ $(uname -m) == aarch64 && $profile == "$here/iso" ]]; then
  [[ -n ${ORBITAL_ARM_REPO:-} ]] || {
    echo "set ORBITAL_ARM_REPO to a pacman repository with Orbital AArch64 packages" >&2
    exit 2
  }
  cp -a "$profile" "$work/profile"
  profile=$work/profile
  sed -i "/^[[:space:]]*bootmodes=/s/'bios.syslinux'//" "$profile/profiledef.sh"
  sed -e 's/^linux$/linux-aarch64/' -e '/^linux-firmware-/d' -e '/^syslinux$/d' \
    "$profile/packages.x86_64" > "$profile/packages.aarch64"
  printf '%s\n' linux-firmware archlinuxarm-keyring >> "$profile/packages.aarch64"

  # Arch Linux ARM ships an EFI-stubbed /boot/Image. Give archiso the
  # filename its image assembler and our GRUB templates expect.
  mkdir -p "$profile/airootfs/root"
  cat > "$profile/airootfs/root/customize_airootfs.sh" <<'CUSTOMIZE'
#!/usr/bin/bash
set -e
cp /boot/Image /boot/vmlinuz-linux
mkinitcpio -p linux
CUSTOMIZE

  mirror='Server = https://mirrors.dotsrc.org/archlinuxarm/$arch/$repo'
  printf '%s\n' "$mirror" > "$profile/airootfs/etc/pacman.d/mirrorlist"
  awk -v mirror="$mirror" -v repo="$ORBITAL_ARM_REPO" '
    /^\[orbital\]$/ { orbital=1 }
    !orbital && /^Include = \/etc\/pacman\.d\/mirrorlist$/ { print mirror; next }
    orbital && /^Server = / { print "Server = " repo; next }
    { print }
  ' "$profile/pacman.conf" > "$work/arm-pacman.conf"
  mv "$work/arm-pacman.conf" "$profile/pacman.conf"
  cp "$profile/pacman.conf" "$profile/airootfs/etc/pacman.conf"
fi
repo_dir=${ORBITAL_REPO_DIR:-}
[[ -z $repo_dir && $(uname -m) == x86_64 && -s $here/out/orbital.db ]] && repo_dir=$here/out
if [[ -n $repo_dir ]]; then
  repo_dir=$(realpath "$repo_dir")
  [[ -s $repo_dir/orbital.db ]] || { echo "$repo_dir has no orbital.db" >&2; exit 2; }
  if [[ $profile != "$work/profile" ]]; then
    cp -a "$profile" "$work/profile"
    profile=$work/profile
  fi
  live_repo=$profile/airootfs/opt/orbital/repo
  mkdir -p "$live_repo"
  cp "$repo_dir"/*.pkg.tar.zst "$live_repo"/
  cp "$repo_dir"/orbital.db "$repo_dir"/orbital.files "$live_repo"/
  chmod -R a+rX "$profile/airootfs/opt"
  awk -v repo="file://$repo_dir" '
    /^\[/ { orbital = ($0 == "[orbital]") }
    orbital && /^Server = / { print "Server = " repo; next }
    { print }
  ' "$profile/pacman.conf" > "$work/repo-pacman.conf"
  mv "$work/repo-pacman.conf" "$profile/pacman.conf"
  echo "Orbital packages from $repo_dir, copied to /opt/orbital/repo"
fi
mkdir -p "$out"
mkarchiso -v -w "$work" -o "$out" "$profile"
ls -l "$out"
