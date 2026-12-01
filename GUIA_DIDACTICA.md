# Guía didáctica de iso-tool

Aprende a usar la herramienta paso a paso. Se recomienda leer primero el [README](README.md).

## Objetivos

Al terminar esta guía serás capaz de:

1. Descargar una ISO oficial de Windows o Linux.
2. Verificar su integridad con SHA256.
3. Grabarla de forma segura en un pendrive.
4. Crear una máquina virtual con VirtualBox o QEMU.
5. Comprimir la máquina virtual en un archivo ZIP.

## 1. Preparación

### Windows

1. Instala Python 3.8 o superior desde <https://www.python.org/downloads/> (marca **Add Python to PATH**).
2. Opcional: instala [VirtualBox](https://www.virtualbox.org/) o [QEMU](https://www.qemu.org/).
3. Abre una terminal (`cmd` o PowerShell) en la carpeta del proyecto.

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

El comando `--self-test` imprime 8 comprobaciones; todas deben decir `[OK]`.

## 2. Ejecutar el menú

```bash
./run.sh          # Linux/macOS
run.bat           # Windows
```

Verás el menú principal:

```
================================================================
iso-tool v1.0.0 - ISOs, USB y máquinas virtuales
================================================================
  1) Descargar una ISO
  2) Descargar y grabar en un pendrive
  3) Descargar y crear una máquina virtual
  4) Ver las ISOs descargadas
  5) Configuración
  6) Salir
Elige una opción:
```

Escribe el número y pulsa Enter. Si te equivocas, verás «Opción no válida» y podrás repetir.

## 3. Descargar una ISO de Windows

1. Elige **1) Descargar una ISO**.
2. Elige **1) Windows**.
3. Selecciona `Windows 11 (Home/Pro/Edu)` o `Windows 10 (Home/Pro/Edu)`.
4. Elige el idioma de la lista que muestra Microsoft (por ejemplo `Spanish` o `English`).
5. Elige la arquitectura: `x64` para equipos modernos, `x86` para Windows 10 de 32 bits, `ARM64` para ARM.
6. El script consulta el servicio oficial y muestra la URL resuelta.

> Las URL de Microsoft caducan en horas. Por eso se generan justo antes de empezar la descarga.

## 4. Descargar una ISO de Linux

1. Elige **1) Descargar una ISO** y después **2) Linux**.
2. Selecciona una distro: Ubuntu Desktop, Ubuntu Server, Debian, Fedora, Mint, Kali o Arch.
3. El script consulta el directorio oficial, elige la versión más reciente y busca su `SHA256SUMS`.
4. Durante la descarga verás una barra como:

```
  Descargando  42.7%  2.5 GiB/5.8 GiB
```

5. Al terminar aparece `SHA256 verificado correctamente` (si el proveedor publica la suma).

### URL personalizada

Elige **3) URL personalizada**, pega la URL y, si la tienes, el SHA256 de 64 caracteres hexadecimales. Es útil para imágenes propias o espejos internos.

## 5. Grabar la ISO en un pendrive

**Advertencia:** se borra todo el contenido del dispositivo. Guarda antes tus archivos.

1. Conecta el pendrive.
2. Elige **2) Descargar y grabar en un pendrive** (o, tras una descarga, la opción «Grabarla en un pendrive»).
3. Selecciona la ISO si aún no se ha descargado.
4. El script lista los dispositivos, por ejemplo:

```
  1) /dev/sdb  30.0 GiB  SanDisk Ultra  (extraíble)
  2) /dev/sda  512.0 GiB  Samsung SSD  (no extraíble)
Elige el pendrive:
```

5. Escribe el número correcto. Comprueba el **modelo** y el **tamaño**.
6. Escribe exactamente el identificador (`/dev/sdb`) y después `YES`.

En Windows el identificador es `\\.\PhysicalDriveN` y se necesita una terminal de administrador. En Linux/macOS se usa `dd`.

Si la grabación falla, revisa permisos (`sudo` en Linux), desmonta particiones y vuelve a intentarlo.

## 6. Crear una máquina virtual

1. Elige **3) Descargar y crear una máquina virtual**.
2. Selecciona la ISO.
3. Elige el virtualizador: `virtualbox` o `qemu` (se muestran los detectados).
4. Responde las preguntas:

| Pregunta | Valor recomendado |
|---|---|
| Nombre | `Windows11-Test` o `Ubuntu-Test` |
| RAM | 4096 MB (mínimo 2048 para Windows 11) |
| CPUs | 2 |
| Disco | 40 GB |
| ¿Comprimir en ZIP? | `s` si quieres compartirla; `n` si la usarás ya |

### VirtualBox

La VM queda registrada y se exporta un `.ova` en la carpeta `vm_<nombre>_<fecha>`. Puedes importarla desde la interfaz de VirtualBox o con:

```bash
VBoxManage import vm_Windows11_Test_20261129_120000/Windows11_Test.ova
```

### QEMU

Se crea `disk.qcow2` y un lanzador:

```bash
cd vm_Ubuntu_Test_20261129_120000
./start_vm.sh
```

En Windows usa `start_vm.bat`. Si tu sistema no tiene aceleración KVM/HAXM, edita el script y quita `-enable-kvm`.

### Compresión ZIP

Si respondiste `s`, se crea `vm_<nombre>_<fecha>.zip` con todos los archivos de la VM. El script pregunta si quieres borrar la carpeta original; la respuesta por defecto es **no** para evitar pérdidas.

## 7. Modo automático (sin menú)

Ideal para scripts y servidores:

```bash
# Solo descargar
python3 iso_tool.py --iso-id ubuntu-desktop --action download

# Ver qué URL se usaría, sin descargar
python3 iso_tool.py --iso-id debian --dry-run

# VM con QEMU y ZIP, sin preguntas
python3 iso_tool.py --iso-id mint --action vm --virt qemu \
  --vm-name Mint22 --zip --yes
```

**Nunca** uses `--yes` con `--action usb` sin revisar dos veces el valor de `--device`.

## 8. Resolución de problemas

| Síntoma | Solución |
|---|---|
| `No se encontró VirtualBox ni QEMU` | Instala uno de los dos o elige otra acción |
| `No se pudo descargar` | Revisa la conexión; el script reintenta 3 veces |
| `SHA256 incorrecto` | Se descartó el archivo; vuelve a descargar o usa otra fuente |
| `Microsoft ha bloqueado... 715-123130` | Espera unas horas o usa una URL personalizada |
| `El dispositivo es más pequeño que la ISO` | Usa un pendrive mayor (8 GB mínimo, 16 GB recomendado) |
| `diskpart falló` / `Permission denied` | Abre la terminal como administrador o usa `sudo` |
| La VM Windows 11 no arranca | Activa EFI/TPM 2.0 en VirtualBox y usa al menos 4 GB de RAM |

## 9. Ejercicios propuestos

1. Descarga `debian` con `--dry-run` y anota la versión resuelta.
2. Descarga `ubuntu-desktop` y compara el SHA256 local con el publicado.
3. Crea una VM QEMU de 2 GB de disco, **sin** comprimir, y luego otra **con** ZIP. Compara los tamaños.
4. Cambia el idioma de la interfaz con `--lang en` y repite el paso 2.

---

¿Encontraste un error? Abre un issue en <https://github.com/BENDER35/sc_usb_maq_win_lin/issues>.

## Apéndice: Windows

1. Instala WSL2 con `wsl --install` y trabaja desde la distro Ubuntu.
2. Para sincronizar espejos desde PowerShell, define `GITLAB_TOKEN` o `GH_TOKEN` y ejecuta el `.ps1` correspondiente en `scripts/`.
3. Comprueba el resultado con `git status` y con `git ls-remote` en ambas plataformas.


## Apéndice: Android

1. Instala Termux desde F-Droid (no desde Google Play) y ejecuta `pkg update && pkg install git openssh`.
2. Clona el repositorio y entra en él: `git clone <url> && cd <repo>`.
3. Para sincronizar espejos desde el móvil, define `GITLAB_TOKEN` o `GH_TOKEN` y ejecuta `scripts/mirror-to-gitlab.termux.sh` o `scripts/mirror-to-github.termux.sh`.
4. Verifica con `git status`, `git ls-remote` y comprobando que los cambios aparecen en la otra plataforma.


## Apéndice: versión Windows (.NET)

1. Instala el SDK de .NET 10 y abre PowerShell en `dotnet/MirrorNet`.
2. Compila con `dotnet publish -c Release -r win-x64 --self-contained false`.
3. Define `GITLAB_TOKEN` o `GH_TOKEN` y ejecuta `MirrorNet.exe --to=gitlab` o `--to=github`.
4. El programa comprueba cada código de salida de `git` y avisa si falla algo.
