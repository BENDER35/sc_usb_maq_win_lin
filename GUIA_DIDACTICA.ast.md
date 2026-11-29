# Guía didáctica d'iso-tool

Apriende a usar la ferramienta pasu a pasu. Ye recomendable lleer primero'l [README](README.ast.md).

## Oxetivos

Al rematar esta guía vas ser capaz de:

1. Baxar una ISO oficial de Windows o Linux.
2. Verificar la so integridá con SHA256.
3. Grabala con seguridá nun pendrive.
4. Crear una máquina virtual con VirtualBox o QEMU.
5. Comprimir la máquina virtual nun archivu ZIP.

## 1. Preparación

### Windows

1. Instala Python 3.8 o superior dende <https://www.python.org/downloads/> (marca **Add Python to PATH**).
2. Opcional: instala [VirtualBox](https://www.virtualbox.org/) o [QEMU](https://www.qemu.org/).
3. Abre una terminal (`cmd` o PowerShell) na carpeta del proyeutu.

### Linux

```bash
sudo apt install python3 util-linux        # Debian/Ubuntu/Mint
sudo dnf install python3 util-linux        # Fedora
```

Opcional: `sudo apt install virtualbox` o `sudo dnf install qemu qemu-img`.

### Comprobación inicial

```bash
python3 iso_tool.py --self-test
python3 iso_tool.py --version
python3 iso_tool.py --help
```

`--self-test` imprente 8 comprobaciones; toes tienen de dicir `[OK]`.

## 2. Executar el menú

```bash
./run.sh          # Linux/macOS
run.bat           # Windows
```

Verás el menú principal:

```
================================================================
iso-tool v1.0.0 - ISOs, USB y máquines virtuales
================================================================
  1) Baxar una ISO
  2) Baxar y grabar nun pendrive
  3) Baxar y crear una máquina virtual
  4) Ver les ISOs baxaes
  5) Configuración
  6) Colar
Escueye una opción:
```

Escribi'l númberu y pulsa Enter. Si te equivóques, apaecerá «Opción non válida» y puedes volvelo a intentar.

## 3. Baxar una ISO de Windows

1. Escueye **1) Baxar una ISO**.
2. Escueye **1) Windows**.
3. Selecciona `Windows 11 (Home/Pro/Edu)` o `Windows 10 (Home/Pro/Edu)`.
4. Escueye l'idioma que amuesa Microsoft (por exemplu `Spanish` o `English`).
5. Escueye l'arquiteutura: `x64` pa equipos modernos, `x86` pa Windows 10 de 32 bits, `ARM64` pa ARM.
6. El script consulta'l serviciu oficial y amuesa la URL resuelta.

> Les URL de Microsoft caduquen nunes hores. Por eso xenerense xustu enantes d'empezar la descarga.

## 4. Baxar una ISO de Linux

1. Escueye **1) Baxar una ISO** y dempués **2) Linux**.
2. Selecciona una distro: Ubuntu Desktop, Ubuntu Server, Debian, Fedora, Mint, Kali o Arch.
3. El script consulta'l directoriu oficial, escueye la versión más reciente y busca'l so `SHA256SUMS`.
4. Mientres la descarga verás una barra como:

```
  Baxando  42.7%  2.5 GiB/5.8 GiB
```

5. Al terminar apaez `SHA256 verificado correutamente` (si'l proveedor publica la suma).

### URL personalizada

Escueye **3) URL personalizada**, pega la URL y, si la tienes, el SHA256 de 64 caráuteres hexadecimales. Sirve pa imáxenes propies o espeyos internos.

## 5. Grabar la ISO nun pendrive

**Alvertencia:** va borrase too el conteníu del dispositivu. Guarda primero los tos archivos.

1. Conecta'l pendrive.
2. Escueye **2) Baxar y grabar nun pendrive** (o, dempués d'una descarga, «Grabala nun pendrive»).
3. Selecciona la ISO si entá nun se baxó.
4. El script llista los dispositivos, por exemplu:

```
  1) /dev/sdb  30.0 GiB  SanDisk Ultra  (extraíble)
  2) /dev/sda  512.0 GiB  Samsung SSD  (non extraíble)
Escueye'l pendrive:
```

5. Escribi'l númberu correutu. Comprueba'l **modelu** y el **tamañu**.
6. Escribi exactamente l'identificador (`/dev/sdb`) y dempués `YES`.

En Windows l'identificador ye `\\.\PhysicalDriveN` y ríquese una terminal d'alministrador. En Linux/macOS úsase `dd`.

Si la grabación falla, revisa los permisos (`sudo` en Linux), desmonta les particiones y vuelve a intentarlo.

## 6. Crear una máquina virtual

1. Escueye **3) Baxar y crear una máquina virtual**.
2. Selecciona la ISO.
3. Escueye'l virtualizador: `virtualbox` o `qemu` (amúense los detectaos).
4. Responde les preguntes:

| Entruga | Valor recomendáu |
|---|---|
| Nome | `Windows11-Test` o `Ubuntu-Test` |
| RAM | 4096 MB (mínimu 2048 pa Windows 11) |
| CPUs | 2 |
| Discu | 40 GB |
| ¿Comprimir en ZIP? | `s` si quies compartila; `n` si la vas usar yá |

### VirtualBox

La VM queda rexistrada y esportase un `.ova` na carpeta `vm_<nome>_<data>`. Puedes importala dende la interfaz de VirtualBox o con:

```bash
VBoxManage import vm_Windows11_Test_20261129_120000/Windows11_Test.ova
```

### QEMU

Créase `disk.qcow2` y un llanzador:

```bash
cd vm_Ubuntu_Test_20261129_120000
./start_vm.sh
```

En Windows usa `start_vm.bat`. Si'l to sistema nun tien aceleración KVM/HAXM, edita'l script y quita `-enable-kvm`.

### Compresión ZIP

Si respondisti `s`, créase `vm_<nome>_<data>.zip` con tolos archivos de la VM. El script pregunta si quies desaniciar la carpeta orixinal; la respuesta por defectu ye **non** pa evitar perda de datos.

## 7. Mou automáticu (sin menú)

Ideal pa scripts y sirvidores:

```bash
# Namás baxar
python3 iso_tool.py --iso-id ubuntu-desktop --action download

# Ver qué URL s'usaría, ensin baxar
python3 iso_tool.py --iso-id debian --dry-run

# VM con QEMU y ZIP, ensin entrugues
python3 iso_tool.py --iso-id mint --action vm --virt qemu \
  --vm-name Mint22 --zip --yes
```

**Nunca** uses `--yes` con `--action usb` ensin revisar dos veces el valor de `--device`.

## 8. Resolución de problemes

| Síntoma | Solución |
|---|---|
| `Nun s'atopa VirtualBox nin QEMU` | Instala unu de los dos o escueye otra aición |
| `Nun se pudo baxar` | Revisa la conexón; el script reintenta 3 vegaes |
| `SHA256 incorreutu` | Descartóse'l ficheru; baxa otra vegada o usa otra fonte |
| `Microsoft bloqueó... 715-123130` | Espera unes hores o usa una URL personalizada |
| `El dispositivu ye más pequeñu que la ISO` | Usa un pendrive mayor (8 GB mínimu, 16 GB recomendáu) |
| `diskpart falló` / `Permission denied` | Abre la terminal d'alministrador o usa `sudo` |
| La VM Windows 11 nun arranca | Activa EFI/TPM 2.0 en VirtualBox y usa a lo menos 4 GB de RAM |

## 9. Exercicios propuestos

1. Baxa `debian` con `--dry-run` y anota la versión resuelta.
2. Baxa `ubuntu-desktop` y compara'l SHA256 llocal col publicáu.
3. Crea una VM QEMU con discu de 2 GB, **sin** comprimir, y otra **con** ZIP. Compara los tamaños.
4. Camuda l'idioma de la interfaz con `--lang en` y repite'l pasu 2.

---

¿Atopasti un error? Abre un issue en <https://github.com/BENDER35/sc_usb_maq_win_lin/issues>.
