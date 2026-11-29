# iso-tool

[![Tests](https://github.com/BENDER35/sc_usb_maq_win_lin/actions/workflows/tests.yml/badge.svg)](https://github.com/BENDER35/sc_usb_maq_win_lin/actions/workflows/tests.yml)
[![Llicencia: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

Ferramienta interactiva y multip plataforma pa **baxar ISOs oficiales de Windows y Linux**, **grabales nun pendrive** o **crear una máquina virtual** (VirtualBox o QEMU), con la opción de **comprimir la VM nun ZIP**.

- Bable/Asturianu (esti archivu) · [Español](README.md) · [English](README.en.md)
- Guía didáctica: [bable](GUIA_DIDACTICA.ast.md) · [español](GUIA_DIDACTICA.md) · [English](GUIA_DIDACTICA.en.md)

> Alvertencia: baxa y usa namás sistemes operativos que tengas derechu a usar. Windows precisa una llicencia válida pa activase. Esta ferramienta nun salta les llicencies y nun inclúi claves de productu.

## Carauterístiques

- Menú de testu en **español**, **inglés** y **bable** (`--lang es|en|ast`).
- Catálogu con **resolución dinámica de versiones**: nun fai falta camudar el códigu cuando sale una publicación nueva.
  - Windows 10 y 11: idioma y arquiteutura (x86/x64/ARM64) al traviés del conector oficial de Microsoft.
  - Linux: Ubuntu Desktop/Server, Debian, Fedora Workstation, Linux Mint, Kali Linux y Arch Linux.
  - Opción d'**URL personalizada** con SHA256 opcional.
- Descargues con reintentos, **continuación** de `.part`, barra de progresu y **verificación SHA256** cuando'l proveedor la publica.
- Grabáu a USB con doble confirmación del dispositivu (Windows, Linux y macOS).
- Creación de VMs con **VirtualBox** (inclúi esportación OVA) o **QEMU** (llanzadores `.sh`/`.bat`).
- Compresión opcional de la carpeta de la VM en `.zip`.
- Rexistru en `iso_tool.log`, configuración persistente y mou non interactivu pa scripts.

## Requisitos

| Sistema | Requisitos |
|---|---|
| Windows 10/11 | Python 3.8+; alministrador pa grabar en USB; VirtualBox o QEMU pa VMs |
| Linux | Python 3.8+; `lsblk` (util-linux); `dd`; `udisksctl` opcional; VirtualBox o QEMU |
| macOS | Python 3.8+; VirtualBox o QEMU |

Nun hai dependencies de terceros: namás la biblioteca estándar de Python.

## Instalación

### Dende'l ZIP (Windows, Linux y macOS)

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

Dempués d'instalar el paquete, usa `iso-tool` en llugar de `python3 iso_tool.py`.

## Úsu rápidu

### Menú interactivu

```bash
./run.sh                 # Linux / macOS
run.bat                  # Windows (o: py -3 iso_tool.py)
```

El menú principal ufre:

1. Baxar una ISO
2. Baxar y grabar nun pendrive
3. Baxar y crear una máquina virtual
4. Ver les ISOs baxaes
5. Configuración (directoriu, SHA256, virtualizador preferíu, idioma)
6. Colar

Dempués de la descarga pregunta qué facer: guardala, grabala en USB o crear la VM. Si escueyes VM, pregunta la RAM, les CPUs, el discu y **si quies comprimila en ZIP**.

### Mou non interactivu

```bash
# Resolver una ISO ensin baxala
python3 iso_tool.py --iso-id ubuntu-desktop --dry-run

# Baxar Windows 11 n'español, 64 bits
python3 iso_tool.py --iso-id win11 --language Spanish --arch x64 --action download

# Baxar y grabar en USB (¡borra'l dispositivu!)
sudo python3 iso_tool.py --iso-id debian --action usb --device /dev/sdb --yes

# Baxar y crear VM con QEMU, comprimida en ZIP
python3 iso_tool.py --iso-id mint --action vm --virt qemu \
  --vm-name "Mint22" --vm-ram 4096 --vm-cpus 2 --vm-disk 40 --zip --yes

# URL propia con SHA256
python3 iso_tool.py --iso-url https://ejemplo.org/mi.iso --iso-file mi.iso \
  --sha256 012345... --action download
```

### IDs del catálogu

| ID | Sistema |
|---|---|
| `win11` | Windows 11 Home/Pro/Edu (idioma y arquiteutura escoyibles) |
| `win10` | Windows 10 Home/Pro/Edu (idioma y arquiteutura escoyibles) |
| `ubuntu-desktop` | Ubuntu 24.04 LTS Desktop |
| `ubuntu-server` | Ubuntu 24.04 LTS Server |
| `debian` | Debian stable netinst AMD64 |
| `fedora` | Fedora Workstation (última estable publicada) |
| `mint` | Linux Mint 22 Cinnamon |
| `kali` | Kali Linux AMD64 (live o installer según disponibilidad) |
| `arch` | Arch Linux latest |

Tamién tán toles opciones de `python3 iso_tool.py --help`.

## Notes sobre Windows

Les URL de Microsoft llógrense nel momentu de la descarga al traviés del mesmu conector que usa la so páxina oficial, polo que **caduquen nunes hores**: el script resolverles xustu enantes de baxar. Nun s'usa nengún script de terceros y nun se guarden claves.

## Grabáu en USB

- En Windows llístense los discos con PowerShell y úsase `diskpart clean` + escritura cruda en `\\.\PhysicalDriveN` (ríque alministrador).
- En Linux/macOS úsase `dd` sobre `/dev/sdX` o `/dev/diskN`.
- El script **pide dos confirmaciones** (identificador exactu y `YES`) y comprueba'l tamañu. Aínda asina, **verifica siempre'l destín**: escoyer el discu equivocáu destrúi datos.

## Máquines virtuales

- **VirtualBox**: crea y rexistra la VM, discos VDI, controladora SATA, DVD cola ISO y esporta una `OVA` portable.
- **QEMU**: crea `disk.qcow2` y un llanzador `start_vm.sh` / `start_vm.bat` con rede NAT y VGA virtio.
- La compresión usa `ZIP_DEFLATED`; por defectu **non borra** la carpeta orixinal (pregunta primero).

## Pruebes, mirror y releases

```bash
python3 -m unittest discover -s tests -v
shellcheck run.sh
```

- Orixe: <https://github.com/BENDER35/sc_usb_maq_win_lin>
- Mirror automáticu: <https://gitlab.com/BENDER_5000/sc_usb_maq_win_lin>
  - El *pull mirror* nativu de GitLab rique los planes Premium/Ultimate. Nesta cuenta Free sustitúyese pol job `mirror-from-github` de GitLab CI, programáu cada 15 minutos: baxa GitHub y fai `git push --mirror` nel proyeutu de GitLab. Rique la variable CI `MIRROR_TOKEN` (token de proyeutu con permisu `write_repository`).
  - GitHub Actions inclúi un **push mirror** de respaldu que rique'l secretu `GITLAB_TOKEN` (un PAT de GitLab con permisu `write_repository`). Si nun configures el secretu, el job omítese y el mirror de GitLab CI sigue funcionando.
  - El programador creóse con `POST /projects/:id/pipeline_schedules` (`cron: "*/15 * * * *"`, `ref: main`).
- Releases: ZIP multip plataforma, `.deb` y `.rpm` en <https://github.com/BENDER35/sc_usb_maq_win_lin/releases>.
- Pa construyir los paquetes localmente: `bash packaging/build_release.sh`.

## Llicencia

[MIT](LICENSE). Fecho pa usu educativu y alministrativu.
