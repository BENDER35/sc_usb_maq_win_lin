# iso-tool

[![Tests](https://github.com/BENDER35/sc_usb_maq_win_lin/actions/workflows/tests.yml/badge.svg)](https://github.com/BENDER35/sc_usb_maq_win_lin/actions/workflows/tests.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

Cross-platform interactive tool to **download official Windows and Linux ISOs**, **write them to a USB stick**, or **create a virtual machine** (VirtualBox or QEMU), with an option to **compress the VM into a ZIP**.

- English (this file) · [Español](README.md) · [Asturian/Bable](README.ast.md)
- Step-by-step guide: [English](GUIA_DIDACTICA.en.md) · [español](GUIA_DIDACTICA.md) · [bable](GUIA_DIDACTICA.ast.md)

> Legal note: only download and use operating systems you are entitled to use. Windows requires a valid licence for activation. This tool does not bypass licensing and ships no product keys.

## Features

- Text menu in **Spanish**, **English** and **Asturian** (`--lang es|en|ast`).
- Catalog with **dynamic version resolution**: no code edits when a new release appears.
  - Windows 10 and 11: language and architecture (x86/x64/ARM64) through Microsoft's official connector.
  - Linux: Ubuntu Desktop/Server, Debian, Fedora Workstation, Linux Mint, Kali Linux and Arch Linux.
  - **Custom URL** option with optional SHA256.
- Downloads with retries, `.part` resume, progress bar and **SHA256 verification** when published.
- USB writing with explicit double device confirmation (Windows, Linux, macOS).
- VM creation with **VirtualBox** (including portable OVA export) or **QEMU** (`.sh`/`.bat` launchers).
- Optional VM folder compression into `.zip`.
- Logging to `iso_tool.log`, persistent settings and non-interactive mode for scripts.

## Requirements

| OS | Requirements |
|---|---|
| Windows 10/11 | Python 3.8+; administrator rights to write USB; VirtualBox or QEMU for VMs |
| Linux | Python 3.8+; `lsblk` (util-linux); `dd`; optional `udisksctl`; VirtualBox or QEMU |
| macOS | Python 3.8+; VirtualBox or QEMU |

No third-party dependencies: Python standard library only.

## Installation

### From the ZIP (Windows, Linux, macOS)

```bash
unzip iso-tool-1.0.0-windows-linux.zip
cd iso-tool-1.0.0
python3 iso_tool.py --self-test     # Windows: py -3 iso_tool.py --self-test
```

### Linux: DEB and RPM packages

```bash
sudo dpkg -i iso-tool_1.0.0_all.deb       # Debian / Ubuntu / Linux Mint
sudo rpm -i iso-tool-1.0.0-1.noarch.rpm   # Fedora / RHEL / openSUSE
iso-tool --version
```

After installing a package, use `iso-tool` instead of `python3 iso_tool.py`.

## Quick start

### Interactive menu

```bash
./run.sh                 # Linux / macOS
run.bat                  # Windows (or: py -3 iso_tool.py)
```

Main menu:

1. Download an ISO
2. Download and write it to a USB drive
3. Download and create a virtual machine
4. List downloaded ISOs
5. Settings (directory, SHA256, preferred virtualizer, language)
6. Exit

After the download it asks what to do: keep it, write it to USB or create the VM. If you choose VM, it asks for RAM, CPUs, disk size and **whether to compress it into ZIP**.

### Non-interactive mode

```bash
# Resolve an ISO without downloading
python3 iso_tool.py --iso-id ubuntu-desktop --dry-run

# Download Windows 11 Spanish, 64-bit
python3 iso_tool.py --iso-id win11 --language Spanish --arch x64 --action download

# Download and write to USB (this ERASES the device!)
sudo python3 iso_tool.py --iso-id debian --action usb --device /dev/sdb --yes

# Download and create a QEMU VM, compressed as ZIP
python3 iso_tool.py --iso-id mint --action vm --virt qemu \
  --vm-name "Mint22" --vm-ram 4096 --vm-cpus 2 --vm-disk 40 --zip --yes

# Your own URL with SHA256
python3 iso_tool.py --iso-url https://example.org/mine.iso --iso-file mine.iso \
  --sha256 012345... --action download
```

### Catalog IDs

| ID | OS |
|---|---|
| `win11` | Windows 11 Home/Pro/Edu (selectable language and architecture) |
| `win10` | Windows 10 Home/Pro/Edu (selectable language and architecture) |
| `ubuntu-desktop` | Ubuntu 24.04 LTS Desktop |
| `ubuntu-server` | Ubuntu 24.04 LTS Server |
| `debian` | Debian stable netinst AMD64 |
| `fedora` | Fedora Workstation (latest published stable) |
| `mint` | Linux Mint 22 Cinnamon |
| `kali` | Kali Linux AMD64 (live or installer, depending on availability) |
| `arch` | Arch Linux latest |

See `python3 iso_tool.py --help` for all options.

## Notes on Windows

Microsoft URLs are resolved at download time through the same connector used by its official page, so they **expire in a few hours**: the script resolves them right before downloading. No third-party script is used and no keys are stored.

## USB writing

- Windows lists disks with PowerShell and uses `diskpart clean` + raw writing to `\\.\PhysicalDriveN` (administrator required).
- Linux/macOS use `dd` on `/dev/sdX` or `/dev/diskN`.
- The script **asks for two confirmations** (exact identifier and `YES`) and checks the size. Even so, **always double-check the target**: choosing the wrong disk destroys data.

## Virtual machines

- **VirtualBox**: creates and registers the VM, VDI disk, SATA controller, DVD with the ISO and exports a portable `OVA`.
- **QEMU**: creates `disk.qcow2` plus a `start_vm.sh` / `start_vm.bat` launcher with NAT networking and virtio VGA.
- Compression uses `ZIP_DEFLATED`; by default the original folder is **not deleted** (it asks first).

## Tests, mirror and releases

```bash
python3 -m unittest discover -s tests -v
shellcheck run.sh
```

- Source: <https://github.com/BENDER35/sc_usb_maq_win_lin>
- Automatic mirror: <https://gitlab.com/BENDER_5000/sc_usb_maq_win_lin>
  - GitLab's native *pull mirror* requires the Premium/Ultimate plan. On this Free account it is replaced by the `mirror-from-github` GitLab CI job, scheduled every 15 minutes: it clones GitHub and runs `git push --mirror` into the GitLab project. It needs the CI variable `MIRROR_TOKEN` (project access token with `write_repository`).
  - GitHub Actions includes a backup **push mirror** requiring the `GITLAB_TOKEN` secret (a GitLab PAT with `write_repository`). If the secret is absent the job is skipped and the GitLab CI mirror still works.
  - The schedule was created with `POST /projects/:id/pipeline_schedules` (`cron: "*/15 * * * *"`, `ref: main`).
- Releases: cross-platform ZIP, `.deb` and `.rpm` at <https://github.com/BENDER35/sc_usb_maq_win_lin/releases>.
- Build packages locally with `bash packaging/build_release.sh`.

## Licence

[MIT](LICENSE). Made for educational and administrative use.
