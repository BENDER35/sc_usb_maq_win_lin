# Didactic guide: iso-tool

[Español](README.md) · [English](README_EN.md) · [Bable/Asturianu](README_AST.md) · [Guía ES](GUIA_DIDACTICA.md) · [Guía EN](GUIA_DIDACTICA_EN.md) · [Guía AST](GUIA_DIDACTICA_AST.md)

## Goal

Learn how to use `iso_tool.py` step by step, understand each option and verify the result.

## Before you start

Herramienta interactiva y multiplataforma para descargar ISOs oficiales de Windows y Linux, grabarlas en un pendrive o crear una máquina virtual (VirtualBox o QEMU), con opción de comprimir la VM en ZIP.

## Step 1. Prepare the environment

```bash
git clone https://github.com/BENDER35/sc_usb_maq_win_lin.git
cd sc_usb_maq_win_lin
chmod +x iso_tool.py
```

## Step 2. Test safely

Run the help or dry-run mode first (if available) and read the output:

```bash
./iso_tool.py --help
```

## Step 3. Run a real case

```bash
unzip iso-tool-1.0.0-windows-linux.zip
cd iso-tool-1.0.0
python3 iso_tool.py --self-test     # Windows: py -3 iso_tool.py --self-test
sudo dpkg -i iso-tool_1.0.0_all.deb       # Debian / Ubuntu / Linux Mint
sudo rpm -i iso-tool-1.0.0-1.noarch.rpm   # Fedora / RHEL / openSUSE
iso-tool --version
```

## Step 4. Verify

- Check the generated files and terminal output.
- Run `git status` to confirm no unexpected changes.
- If something fails, rerun with `--help` and review the requirements.

## Exercises

1. Run the script with each main option and note the differences.
2. Change one parameter and explain how the result changes.
3. Restore the initial state with `git checkout -- .`.

## Troubleshooting

| Symptom | Action |
|---|---|
| `Permission denied` | `chmod +x iso_tool.py` |
| Missing Python module | `python3 -m pip install <module>` |
| Mirror not syncing | Check `GITLAB_TOKEN` / `GH_TOKEN` secrets |

## Glossary

- **script**: file with instructions to automate a task.
- **mirror**: identical copy of the repository on another platform.
- **dry-run**: simulation that changes nothing.

For more context: Herramienta interactiva y multiplataforma para descargar ISOs oficiales de Windows y Linux, grabarlas en un pendrive o crear una máquina virtual (VirtualBox o QEMU), con opción de comprimir la VM en ZIP..

## Appendix: Windows

1. Install WSL2 with `wsl --install` and work from the Ubuntu distribution.
2. To sync mirrors from PowerShell, set `GITLAB_TOKEN` or `GH_TOKEN` and run the corresponding `.ps1` in `scripts/`.
3. Verify with `git status` and `git ls-remote` on both platforms.


## Appendix: Android

1. Install Termux from F-Droid (not Google Play) and run `pkg update && pkg install git openssh`.
2. Clone the repository: `git clone <url> && cd <repo>`.
3. To sync mirrors from your phone, set `GITLAB_TOKEN` or `GH_TOKEN` and run `scripts/mirror-to-gitlab.termux.sh` or `scripts/mirror-to-github.termux.sh`.
4. Verify with `git status`, `git ls-remote` and by checking the changes on the other platform.


## Appendix: Windows (.NET) version

1. Install the .NET 10 SDK and open PowerShell in `dotnet/MirrorNet`.
2. Publish with `dotnet publish -c Release -r win-x64 --self-contained false`.
3. Set `GITLAB_TOKEN` or `GH_TOKEN` and run `MirrorNet.exe --to=gitlab` or `--to=github`.
4. The program checks every `git` exit code and reports failures.
