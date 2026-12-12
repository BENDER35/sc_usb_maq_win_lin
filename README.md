# Mirror Status
- GitHub: https://github.com/BENDER35/sc_usb_maq_win_lin
- GitLab: https://gitlab.com/BENDER_5000/sc_usb_maq_win_lin

This project is mirrored between GitHub and GitLab for backup and accessibility.


[![Tests](https://github.com/BENDER35/sc_usb_maq_win_lin/actions/workflows/tests.yml/badge.svg)](https://github.com/BENDER35/sc_usb_maq_win_lin/actions/workflows/tests.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

Herramienta interactiva y multiplataforma para **descargar ISOs oficiales de Windows y Linux**, **grabarlas en un pendrive** o **crear una máquina virtual** (VirtualBox o QEMU), con opción de **comprimir la VM en ZIP**.

- Español (este archivo) · [English](README.en.md) · [Bable/Asturianu](README.ast.md)
- Guía didáctica: [español](GUIA_DIDACTICA.md) · [English](GUIA_DIDACTICA.en.md) · [bable](GUIA_DIDACTICA.ast.md)

> Aviso legal: descarga y usa únicamente sistemas operativos cuyo uso tengas derecho a utilizar. Windows requiere una licencia válida para su activación. El script no elude licencias ni incluye claves de producto.

## Características

- Menú de texto en **español**, **inglés** y **bable** (`--lang es|en|ast`).
- Catálogo con resolución **dinámica de versiones**: no hay que editar el código cuando sale una nueva publicación.
  - Windows 10 y Windows 11: idioma y arquitectura (x86/x64/ARM64) mediante el *connector* oficial de Microsoft.
  - Linux: Ubuntu Desktop/Server, Debian, Fedora Workstation, Linux Mint, Kali Linux y Arch Linux.
  - Opción de **URL personalizada** con SHA256 opcional.
- Descarga con reintentos, **reanudación** de `.part`, barra de progreso y **verificación SHA256** cuando el proveedor la publica.
- Grabado a USB con doble confirmación del dispositivo (Windows, Linux y macOS).
- Creación de VMs con **VirtualBox** (incluye exportación OVA) o **QEMU** (incluye lanzadores `.sh`/`.bat`).
- Compresión opcional de la carpeta de la VM en `.zip`.
- Registro en `iso_tool.log`, configuración persistente y modo no interactivo para scripts.

## Requisitos

| Sistema | Requisitos |
|---|---|
| Windows 10/11 | Python 3.8+; administrador para grabar USB; VirtualBox o QEMU para VMs |
| Linux | Python 3.8+; `lsblk` (util-linux); `dd`; `udisksctl` opcional; VirtualBox o QEMU |
| macOS | Python 3.8+; VirtualBox o QEMU |

No hay dependencias de terceros: solo la biblioteca estándar de Python.

## Instalación

### Desde el ZIP (Windows, Linux y macOS)

```bash
unzip iso-tool-1.0.0-windows-linux.zip
cd iso-tool-1.0.0
python3 iso_tool.py --self-test     # Windows: py -3 iso_tool.py --self-test
```

### Linux: paquetes DEB y RPM

```bash
sudo dpkg -i iso-tool_1.0.0_all.deb       # Debian / Ubuntu / Linux Mint
sudo rpm -i iso-tool-1.0.0-1.noarch.rpm   # Fedora / RHEL / openSUSE
iso-tool --version
```

Tras instalar el paquete, usa `iso-tool` en lugar de `python3 iso_tool.py`.

## Uso rápido

### Menú interactivo

```bash
./run.sh                 # Linux / macOS
run.bat                  # Windows (o: py -3 iso_tool.py)
```

El menú principal ofrece:

1. Descargar una ISO
2. Descargar y grabar en un pendrive
3. Descargar y crear una máquina virtual
4. Ver las ISOs descargadas
5. Configuración (directorio, SHA256, virtualizador preferido, idioma)
6. Salir

Después de la descarga se pregunta qué hacer: guardarla, grabarla en USB o crear la VM. Si eliges VM, se preguntan RAM, CPUs, disco y **si deseas comprimirla en ZIP**.

### Modo no interactivo

```bash
# Resolver una ISO sin descargarla
python3 iso_tool.py --iso-id ubuntu-desktop --dry-run

# Descargar Windows 11 en español, 64 bits
python3 iso_tool.py --iso-id win11 --language Spanish --arch x64 --action download

# Descargar y grabar en USB (¡borra el dispositivo!)
sudo python3 iso_tool.py --iso-id debian --action usb --device /dev/sdb --yes

# Descargar y crear VM con QEMU, comprimida en ZIP
python3 iso_tool.py --iso-id mint --action vm --virt qemu \
  --vm-name "Mint22" --vm-ram 4096 --vm-cpus 2 --vm-disk 40 --zip --yes

# URL propia con SHA256
python3 iso_tool.py --iso-url https://ejemplo.org/mi.iso --iso-file mi.iso \
  --sha256 012345... --action download
```

### ID del catálogo

| ID | Sistema |
|---|---|
| `win11` | Windows 11 Home/Pro/Edu (idioma y arquitectura seleccionables) |
| `win10` | Windows 10 Home/Pro/Edu (idioma y arquitectura seleccionables) |
| `ubuntu-desktop` | Ubuntu 24.04 LTS Desktop |
| `ubuntu-server` | Ubuntu 24.04 LTS Server |
| `debian` | Debian stable netinst AMD64 |
| `fedora` | Fedora Workstation (última estable publicada) |
| `mint` | Linux Mint 22 Cinnamon |
| `kali` | Kali Linux AMD64 (live o installer según disponibilidad) |
| `arch` | Arch Linux latest |

También están todas las opciones de `python3 iso_tool.py --help`.

## Notas sobre Windows

Las URL de Microsoft se obtienen en el momento de la descarga a través del mismo *connector* que usa su página oficial, por lo que **caducan en unas horas**: el script las resuelve justo antes de descargar. No se usa ningún script de terceros ni se almacenan claves.

## Grabado en USB

- En Windows se listan los discos con PowerShell y se usa `diskpart clean` + escritura raw en `\\.\PhysicalDriveN` (requiere administrador).
- En Linux/macOS se usa `dd` sobre `/dev/sdX` o `/dev/diskN`.
- El script **pide dos confirmaciones** (identificador exacto y `YES`) y comprueba el tamaño. Aun así, **verifica siempre el destinatario**: elegir el disco equivocado destruye datos.

## Máquinas virtuales

- **VirtualBox**: crea y registra la VM, discos VDI, controladora SATA, DVD con la ISO y exporta una `OVA` portable.
- **QEMU**: crea `disk.qcow2` y un lanzador `start_vm.sh` / `start_vm.bat` con red NAT y VGA virtio.
- La compresión usa `ZIP_DEFLATED`; por defecto **no borra** la carpeta original (se pregunta).

## Pruebas, mirror y releases

```bash
python3 -m unittest discover -s tests -v
shellcheck run.sh
```

- Origen: <https://github.com/BENDER35/sc_usb_maq_win_lin>
- Mirror automático: <https://gitlab.com/BENDER_5000/sc_usb_maq_win_lin>
  - El *pull mirror* nativo de GitLab requiere el plan Premium/Ultimate. En esta cuenta Free se sustituye por el job `mirror-from-github` de GitLab CI, programado cada 15 minutos: clona GitHub y hace `git push --mirror` en el proyecto de GitLab. Necesita la variable CI `MIRROR_TOKEN` (token de proyecto con permiso `write_repository`).
  - GitHub Actions incluye un **push mirror** de respaldo que requiere el secreto `GITLAB_TOKEN` (un PAT de GitLab con permiso `write_repository`). Si no configuras el secreto, el job se omite y el mirror de GitLab CI sigue funcionando.
  - El programador se creó con: `POST /projects/:id/pipeline_schedules` (`cron: "*/15 * * * *"`, `ref: main`).
- Releases: ZIP multiplataforma, `.deb` y `.rpm` en <https://github.com/BENDER35/sc_usb_maq_win_lin/releases>.
- Para construir los paquetes localmente: `bash packaging/build_release.sh`.

## Licencia

[MIT](LICENSE). Hecho para uso educativo y administrativo.

## Uso en Windows

- **WSL2 (recomendado):** `wsl --install`, después abre Ubuntu y ejecuta los scripts `.sh` como en Linux.
- **PowerShell nativo:** los scripts de espejo tienen versión `.ps1` en `scripts/`:

```powershell
$env:GITLAB_TOKEN = "tu-token-de-gitlab"
.\scripts\mirror-to-gitlab.ps1
$env:GH_TOKEN = "tu-token-de-github"
.\scripts\mirror-to-github.ps1
```

- Si el script principal solo existe en Bash, ejecútalo desde WSL o Git Bash.


## Uso en Android

- **Termux (recomendado):** instala Termux desde F-Droid y ejecuta `pkg update && pkg install git openssh`; después clona el repositorio con `git clone <url>`.
- **Scripts de espejo para Termux:** están en `scripts/` con el sufijo `.termux.sh`:

```bash
export GITLAB_TOKEN="tu-token-de-gitlab"
./scripts/mirror-to-gitlab.termux.sh
export GH_TOKEN="tu-token-de-github"
./scripts/mirror-to-github.termux.sh
```

- Los scripts `.sh` originales también funcionan en Termux. Si alguna herramienta requiere escritorio, usa `proot-distro install ubuntu`.


## Versión Windows (.NET)

El espejo también está implementado en C#/.NET 10 en `dotnet/MirrorNet`:

```powershell
cd dotnet\MirrorNet
dotnet publish -c Release -r win-x64 --self-contained false
$env:GITLAB_TOKEN = "tu-token-de-gitlab"
.\bin\Release\net10.0\win-x64\publish\MirrorNet.exe --to=gitlab
$env:GH_TOKEN = "tu-token-de-github"
.\bin\Release\net10.0\win-x64\publish\MirrorNet.exe --to=github
```

Los repositorios de destino ya vienen configurados en `mirror.json`; también puedes indicarlos con `--repo=owner/name.git`.

<!-- PLATAFORMAS:INICIO -->
## Plataformas: Windows · Android (APK) · Termux y espejo GitHub <-> GitLab

| Plataforma | Versión en este repo | Uso |
|---|---|---|
| Linux | Programa principal del repo (`iso_tool.py`) | Ejecuta el programa como indica el README principal |
| Windows | `windows/sc-usb-maq-win-lin.cmd` / `windows/sc-usb-maq-win-lin.ps1`, o el lanzador de raíz: `run.bat` | `powershell -ExecutionPolicy Bypass -File windows\sc-usb-maq-win-lin.ps1 --list` · `windows\sc-usb-maq-win-lin.cmd` |
| Android (APK) | `android/sc-usb-maq-win-lin.apk` (WebView + puente a Termux) | Instala el APK y pulsa «Ejecutar en Termux» (requiere Termux de F-Droid) |
| Termux | `termux/sc-usb-maq-win-lin.sh` | `bash termux/sc-usb-maq-win-lin.sh --install` · `bash termux/sc-usb-maq-win-lin.sh --list` · `bash termux/sc-usb-maq-win-lin.sh --run 1` |

- **Espejo bidireccional automático:** GitHub: https://github.com/BENDER35/sc_usb_maq_win_lin · GitLab: https://gitlab.com/BENDER_5000/sc_usb_maq_win_lin
- GitLab → GitHub: *push mirror* nativo de GitLab (Settings → Repository → Mirroring) + respaldo `mirror-pull-gitlab.yml`.
- GitHub → GitLab: workflow `mirror-to-gitlab.yml` + `scripts/mirror.sh --to gitlab` (sin `--force`; si diverge, avisa).
- Verificar sin escribir: `bash scripts/mirror.sh --to gitlab --verify` y `bash scripts/mirror.sh --to github --verify`.
- Detalle completo y comandos de compilación: [`PLATAFORMAS.md`](PLATAFORMAS.md).
<!-- PLATAFORMAS:FIN -->
