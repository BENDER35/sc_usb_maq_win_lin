# iso-tool step-by-step guide

Learn the tool step by step. Read the [README](README.en.md) first.

## Objectives

After this guide you will be able to:

1. Download an official Windows or Linux ISO.
2. Verify its integrity with SHA256.
3. Safely write it to a USB stick.
4. Create a virtual machine with VirtualBox or QEMU.
5. Compress the virtual machine into a ZIP file.

## 1. Preparation

### Windows

1. Install Python 3.8+ from <https://www.python.org/downloads/> (tick **Add Python to PATH**).
2. Optional: install [VirtualBox](https://www.virtualbox.org/) or [QEMU](https://www.qemu.org/).
3. Open a terminal (`cmd` or PowerShell) in the project folder.

### Linux

```bash
sudo apt install python3 util-linux        # Debian/Ubuntu/Mint
sudo dnf install python3 util-linux        # Fedora
```

Optional: `sudo apt install virtualbox` or `sudo dnf install qemu qemu-img`.

### Initial check

```bash
python3 iso_tool.py --self-test
python3 iso_tool.py --version
python3 iso_tool.py --help
```

`--self-test` prints 8 checks; all should say `[OK]`.

## 2. Run the menu

```bash
./run.sh          # Linux/macOS
run.bat           # Windows
```

Main menu:

```
================================================================
iso-tool v1.0.0 - ISOs, USB and virtual machines
================================================================
  1) Download an ISO
  2) Download and write to a USB drive
  3) Download and create a virtual machine
  4) List downloaded ISOs
  5) Settings
  6) Exit
Choose an option:
```

Type the number and press Enter. An invalid value prints «Invalid option» and you can retry.

## 3. Download a Windows ISO

1. Choose **1) Download an ISO**.
2. Choose **1) Windows**.
3. Select `Windows 11 (Home/Pro/Edu)` or `Windows 10 (Home/Pro/Edu)`.
4. Pick the language shown by Microsoft (for example `Spanish` or `English`).
5. Pick the architecture: `x64` for modern PCs, `x86` for 32-bit Windows 10, `ARM64` for ARM.
6. The script queries the official service and prints the resolved URL.

> Microsoft URLs expire within hours. That is why they are generated right before the download starts.

## 4. Download a Linux ISO

1. Choose **1) Download an ISO**, then **2) Linux**.
2. Select a distro: Ubuntu Desktop, Ubuntu Server, Debian, Fedora, Mint, Kali or Arch.
3. The script reads the official directory, picks the newest version and looks for its `SHA256SUMS`.
4. While downloading you will see a bar like:

```
  Downloading  42.7%  2.5 GiB/5.8 GiB
```

5. When it finishes, `SHA256 verified` appears (when the provider publishes the sum).

### Custom URL

Choose **3) Custom URL**, paste the URL and, if you have it, the 64-character hexadecimal SHA256. Useful for your own images or internal mirrors.

## 5. Write the ISO to a USB stick

**Warning:** all data on the device will be erased. Back up your files first.

1. Plug in the USB stick.
2. Choose **2) Download and write to a USB drive** (or, after a download, «Write it to a USB drive»).
3. Select the ISO if it is not downloaded yet.
4. The script lists devices, for example:

```
  1) /dev/sdb  30.0 GiB  SanDisk Ultra  (removable)
  2) /dev/sda  512.0 GiB  Samsung SSD  (not removable)
Choose the USB drive:
```

5. Type the right number. Check the **model** and **size**.
6. Type the exact identifier (`/dev/sdb`) and then `YES`.

On Windows the identifier is `\\.\PhysicalDriveN` and an administrator terminal is required. Linux/macOS use `dd`.

If writing fails, check permissions (`sudo` on Linux), unmount partitions and retry.

## 6. Create a virtual machine

1. Choose **3) Download and create a virtual machine**.
2. Select the ISO.
3. Choose the virtualizer: `virtualbox` or `qemu` (detected ones are listed).
4. Answer the questions:

| Question | Recommended value |
|---|---|
| Name | `Windows11-Test` or `Ubuntu-Test` |
| RAM | 4096 MB (minimum 2048 for Windows 11) |
| CPUs | 2 |
| Disk | 40 GB |
| Compress into ZIP? | `y` to share it; `n` if you will use it now |

### VirtualBox

The VM is registered and an `.ova` is exported into the `vm_<name>_<date>` folder. Import it from the VirtualBox GUI or with:

```bash
VBoxManage import vm_Windows11_Test_20261129_120000/Windows11_Test.ova
```

### QEMU

It creates `disk.qcow2` and a launcher:

```bash
cd vm_Ubuntu_Test_20261129_120000
./start_vm.sh
```

On Windows use `start_vm.bat`. If your system lacks KVM/HAXM acceleration, edit the script and remove `-enable-kvm`.

### ZIP compression

If you answered `y`, `vm_<name>_<date>.zip` is created with all VM files. The script asks whether to delete the original folder; the default is **no** to avoid data loss.

## 7. Non-interactive mode (no menu)

Ideal for scripts and servers:

```bash
# Download only
python3 iso_tool.py --iso-id ubuntu-desktop --action download

# See which URL would be used, without downloading
python3 iso_tool.py --iso-id debian --dry-run

# QEMU VM with ZIP and no prompts
python3 iso_tool.py --iso-id mint --action vm --virt qemu \
  --vm-name Mint22 --zip --yes
```

**Never** use `--yes` with `--action usb` without double-checking `--device`.

## 8. Troubleshooting

| Symptom | Solution |
|---|---|
| `No VirtualBox or QEMU found` | Install one of them or choose another action |
| `Could not download` | Check the connection; the script retries 3 times |
| `Wrong SHA256` | The file was discarded; download again or use another source |
| `Microsoft blocked... 715-123130` | Wait a few hours or use a custom URL |
| `Device is smaller than the ISO` | Use a bigger stick (8 GB minimum, 16 GB recommended) |
| `diskpart failed` / `Permission denied` | Open the terminal as administrator or use `sudo` |
| Windows 11 VM will not boot | Enable EFI/TPM 2.0 in VirtualBox and use at least 4 GB RAM |

## 9. Suggested exercises

1. Run `debian` with `--dry-run` and note the resolved version.
2. Download `ubuntu-desktop` and compare the local SHA256 with the published one.
3. Create a QEMU VM with a 2 GB disk, **without** compression, then another **with** ZIP. Compare sizes.
4. Change the interface language with `--lang en` and repeat step 2.

---

Found a bug? Open an issue at <https://github.com/BENDER35/sc_usb_maq_win_lin/issues>.
