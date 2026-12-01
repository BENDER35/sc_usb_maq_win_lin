# Guía didáctica: iso-tool

[Español](README.md) · [English](README_EN.md) · [Bable/Asturianu](README_AST.md) · [Guía ES](GUIA_DIDACTICA.md) · [Guía EN](GUIA_DIDACTICA_EN.md) · [Guía AST](GUIA_DIDACTICA_AST.md)

## Oxetivu

Aprender a usar `iso_tool.py` pasu a pasu, entender cada opción y comprobar el resultáu.

## Antes d’empezar

ferramienta interactiva y multiplataforma pa baxar ISOs oficiales de Windows y Linux, grabarlas en un pendrive o crear una máquina virtual (VirtualBox o QEMU), con opción de comprimir la VM en ZIP.

## Pasu 1. Preparar l’entornu

```bash
git clone https://github.com/BENDER35/sc_usb_maq_win_lin.git
cd sc_usb_maq_win_lin
chmod +x iso_tool.py
```

## Pasu 2. Probar de forma segura

Executa primero l’ayuda o’l modo simulación (si esiste) y llee la salida:

```bash
./iso_tool.py --help
```

## Pasu 3. Executar un casu real

```bash
unzip iso-tool-1.0.0-windows-linux.zip
cd iso-tool-1.0.0
python3 iso_tool.py --self-test     # Windows: py -3 iso_tool.py --self-test
sudo dpkg -i iso-tool_1.0.0_all.deb       # Debian / Ubuntu / Linux Mint
sudo rpm -i iso-tool-1.0.0-1.noarch.rpm   # Fedora / RHEL / openSUSE
iso-tool --version
```

## Pasu 4. Comprobar

- Mira los ficheros xeneraos y la salida de terminal.
- Usa `git status` pa confirmar que nun hai cambeos inesperaos.
- Si da fallu, vuelve executar con `--help` y revisa los requisitos.

## Exercicios

1. Executa el script con cada opción principal y anota les diferencies.
2. Cambia un parámetru y esplica cómo cambia’l resultáu.
3. Restaura l’estáu inicial con `git checkout -- .`.

## Problemes habituales

| Síntoma | Aición |
|---|---|
| `Permission denied` | `chmod +x iso_tool.py` |
| Falta un módulu de Python | `python3 -m pip install <módulu>` |
| L’espeyu nun sincroniza | Comprueba los secretos `GITLAB_TOKEN` / `GH_TOKEN` |

## Glosariu

- **script**: ficheru con instrucciones pa automatizar una xera.
- **espeyu**: copia idéntica del repositoriu n’otra plataforma.
- **dry-run**: simulación que nun cambia nada.

Pa más contestu: Herramienta interactiva y multiplataforma para descargar ISOs oficiales de Windows y Linux, grabarlas en un pendrive o crear una máquina virtual (VirtualBox o QEMU), con opción de comprimir la VM en ZIP..

## Apéndiz: Windows

1. Instala WSL2 con `wsl --install` y trabaya dende la distro Ubuntu.
2. Pa sincronizar espeyos dende PowerShell, define `GITLAB_TOKEN` o `GH_TOKEN` y executa’l `.ps1` correspondiente en `scripts/`.
3. Comprueba’l resultáu con `git status` y `git ls-remote` en dambes plataformes.


## Apéndiz: Android

1. Instala Termux dende F-Droid (non de Google Play) y executa `pkg update && pkg install git openssh`.
2. Clona’l repositoriu: `git clone <url> && cd <repo>`.
3. Pa sincronizar espeyos dende’l móvil, define `GITLAB_TOKEN` o `GH_TOKEN` y executa `scripts/mirror-to-gitlab.termux.sh` o `scripts/mirror-to-github.termux.sh`.
4. Comprueba con `git status`, `git ls-remote` y viendo los cambios na otra plataforma.


## Apéndiz: versión de Windows (.NET)

1. Instala’l SDK de .NET 10 y abre PowerShell en `dotnet/MirrorNet`.
2. Compila con `dotnet publish -c Release -r win-x64 --self-contained false`.
3. Define `GITLAB_TOKEN` o `GH_TOKEN` y executa `MirrorNet.exe --to=gitlab` o `--to=github`.
4. El programa comprueba cada códigu de salida de `git` y avisa si da fallu daqué.
