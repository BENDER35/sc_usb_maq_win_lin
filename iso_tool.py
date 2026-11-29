#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""iso-tool: descarga de ISOs, grabado a USB y creación de máquinas virtuales.

Multiplataforma (Windows, Linux y macOS). Solo usa la biblioteca estándar de Python.
Repositorio: https://github.com/BENDER35/sc_usb_maq_win_lin
"""

from __future__ import annotations

import argparse
import hashlib
import http.cookiejar
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
import zipfile
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Callable, Iterable, Optional

VERSION = "1.0.0"
APP_NAME = "iso-tool"
USER_AGENT = f"{APP_NAME}/{VERSION} (+https://github.com/BENDER35/sc_usb_maq_win_lin)"

# ---------------------------------------------------------------------------
# Traducciones mínimas de la interfaz. Si falta una clave se usa el español.
# ---------------------------------------------------------------------------
TR: dict[str, dict[str, str]] = {
    "es": {
        "banner": "iso-tool v{version} - ISOs, USB y máquinas virtuales",
        "main_menu": "MENÚ PRINCIPAL",
        "opt_download": "Descargar una ISO",
        "opt_usb": "Descargar y grabar en un pendrive",
        "opt_vm": "Descargar y crear una máquina virtual",
        "opt_list": "Ver las ISOs descargadas",
        "opt_config": "Configuración",
        "opt_exit": "Salir",
        "choose": "Elige una opción",
        "back": "Volver",
        "invalid": "Opción no válida",
        "windows": "Windows",
        "linux": "Linux",
        "custom": "URL personalizada",
        "select_os": "Selecciona el sistema operativo",
        "select_iso": "Selecciona la ISO",
        "select_lang": "Selecciona el idioma",
        "select_arch": "Selecciona la arquitectura",
        "resolving": "Resolviendo la URL oficial...",
        "download": "Descargando",
        "done": "Hecho",
        "error": "Error",
        "ask_action": "¿Qué quieres hacer con la ISO descargada?",
        "act_keep": "Guardarla solamente",
        "act_usb": "Grabarla en un pendrive",
        "act_vm": "Crear una máquina virtual",
        "ask_zip": "¿Comprimir la máquina virtual en ZIP?",
        "ask_del_folder": "¿Eliminar la carpeta original después de comprimir?",
        "confirm_usb": "AVISO: se borrará TODO el contenido del dispositivo",
        "type_device": "Escribe el dispositivo exacto para confirmar",
        "type_yes": "Escribe YES para continuar",
    },
    "en": {
        "banner": "iso-tool v{version} - ISOs, USB and virtual machines",
        "main_menu": "MAIN MENU",
        "opt_download": "Download an ISO",
        "opt_usb": "Download and write to a USB drive",
        "opt_vm": "Download and create a virtual machine",
        "opt_list": "List downloaded ISOs",
        "opt_config": "Settings",
        "opt_exit": "Exit",
        "choose": "Choose an option",
        "back": "Back",
        "invalid": "Invalid option",
        "windows": "Windows",
        "linux": "Linux",
        "custom": "Custom URL",
        "select_os": "Select the operating system",
        "select_iso": "Select the ISO",
        "select_lang": "Select the language",
        "select_arch": "Select the architecture",
        "resolving": "Resolving the official URL...",
        "download": "Downloading",
        "done": "Done",
        "error": "Error",
        "ask_action": "What do you want to do with the downloaded ISO?",
        "act_keep": "Just keep it",
        "act_usb": "Write it to a USB drive",
        "act_vm": "Create a virtual machine",
        "ask_zip": "Compress the virtual machine into a ZIP?",
        "ask_del_folder": "Delete the original folder after compressing?",
        "confirm_usb": "WARNING: ALL data on the device will be erased",
        "type_device": "Type the exact device to confirm",
        "type_yes": "Type YES to continue",
    },
    "ast": {
        "banner": "iso-tool v{version} - ISOs, USB y máquines virtuales",
        "main_menu": "MENÚ PRINCIPAL",
        "opt_download": "Baxar una ISO",
        "opt_usb": "Baxar y grabar nun pendrive",
        "opt_vm": "Baxar y crear una máquina virtual",
        "opt_list": "Ver les ISOs baxaes",
        "opt_config": "Configuración",
        "opt_exit": "Colar",
        "choose": "Escueye una opción",
        "back": "Volver",
        "invalid": "Opción non válida",
        "windows": "Windows",
        "linux": "Linux",
        "custom": "URL personalizada",
        "select_os": "Escueye'l sistema operativu",
        "select_iso": "Escueye la ISO",
        "select_lang": "Escueye l'idioma",
        "select_arch": "Escueye l'arquiteutura",
        "resolving": "Resolviendo la URL oficial...",
        "download": "Baxando",
        "done": "Fecho",
        "error": "Error",
        "ask_action": "¿Qué quies facer cola ISO baxada?",
        "act_keep": "Guardala no más",
        "act_usb": "Grabala nun pendrive",
        "act_vm": "Crear una máquina virtual",
        "ask_zip": "¿Comprimir la máquina virtual nun ZIP?",
        "ask_del_folder": "¿Desaniciar la carpeta orixinal dempués de comprimir?",
        "confirm_usb": "AVISU: va borrase TOO el conteníu del dispositivu",
        "type_device": "Escribi'l dispositivu exactu pa confirmar",
        "type_yes": "Escribi YES pa siguir",
    },
}

LANG = "es"


def t(key: str, **kwargs: object) -> str:
    text = TR.get(LANG, {}).get(key, TR["es"].get(key, key))
    try:
        return text.format(**kwargs)
    except (KeyError, ValueError):
        return text


# ---------------------------------------------------------------------------
# Utilidades
# ---------------------------------------------------------------------------
class ToolError(Exception):
    """Error esperado, mostrado al usuario sin traza."""


@dataclass
class Settings:
    download_dir: Path = field(default_factory=lambda: Path.home() / "Descargas" / "isos")
    verify_checksum: bool = True
    language: str = "es"
    preferred_virt: str = "auto"
    vm_ram_mb: int = 4096
    vm_cpus: int = 2
    vm_disk_gb: int = 40


def config_path() -> Path:
    if sys.platform == "win32":
        base = Path(os.environ.get("APPDATA", str(Path.home() / "AppData" / "Roaming")))
    elif sys.platform == "darwin":
        base = Path.home() / "Library" / "Application Support"
    else:
        base = Path(os.environ.get("XDG_CONFIG_HOME", str(Path.home() / ".config")))
    return base / APP_NAME / "config.json"


def load_config(path: Optional[Path] = None) -> Settings:
    cfg = Settings()
    p = path or config_path()
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
        if "download_dir" in data:
            cfg.download_dir = Path(data["download_dir"]).expanduser()
        for key in ("verify_checksum", "language", "preferred_virt",
                    "vm_ram_mb", "vm_cpus", "vm_disk_gb"):
            if key in data:
                setattr(cfg, key, data[key])
    except (OSError, ValueError, TypeError):
        pass
    return cfg


def save_config(cfg: Settings, path: Optional[Path] = None) -> Path:
    p = path or config_path()
    p.parent.mkdir(parents=True, exist_ok=True)
    data = {
        "download_dir": str(cfg.download_dir),
        "verify_checksum": bool(cfg.verify_checksum),
        "language": cfg.language,
        "preferred_virt": cfg.preferred_virt,
        "vm_ram_mb": int(cfg.vm_ram_mb),
        "vm_cpus": int(cfg.vm_cpus),
        "vm_disk_gb": int(cfg.vm_disk_gb),
    }
    p.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return p


class Logger:
    def __init__(self, verbose: bool = False, log_file: Optional[Path] = None) -> None:
        self.verbose = verbose
        self.log_file = log_file
        if log_file:
            log_file.parent.mkdir(parents=True, exist_ok=True)

    def _write(self, level: str, message: str) -> None:
        line = f"[{datetime.now():%Y-%m-%d %H:%M:%S}] {level}: {message}"
        if self.log_file:
            try:
                with self.log_file.open("a", encoding="utf-8") as handle:
                    handle.write(line + "\n")
            except OSError:
                pass

    def info(self, message: str) -> None:
        print(message)
        self._write("INFO", message)

    def detail(self, message: str) -> None:
        if self.verbose:
            print("  · " + message)
        self._write("DEBUG", message)

    def warn(self, message: str) -> None:
        print("! " + message)
        self._write("WARN", message)

    def error(self, message: str) -> None:
        print(t("error") + ": " + message, file=sys.stderr)
        self._write("ERROR", message)


def human_size(num: float) -> str:
    for unit in ("B", "KiB", "MiB", "GiB", "TiB"):
        if abs(num) < 1024.0 or unit == "TiB":
            return f"{num:.1f} {unit}" if unit != "B" else f"{int(num)} B"
        num /= 1024.0
    return f"{num:.1f} TiB"


def ask(prompt: str, default: str = "") -> str:
    suffix = f" [{default}]" if default else ""
    try:
        value = input(f"{prompt}{suffix}: ").strip()
    except (EOFError, KeyboardInterrupt):
        print()
        raise ToolError("Operación cancelada por el usuario")
    return value or default


def ask_yes_no(prompt: str, default: bool = False) -> bool:
    hint = "s/N" if not default else "S/n"
    value = ask(f"{prompt} ({hint})", "").lower()
    if not value:
        return default
    return value in ("s", "si", "sí", "y", "yes")


def choose_option(options: list[str], prompt: str) -> int:
    print()
    for idx, option in enumerate(options, 1):
        print(f"  {idx}) {option}")
    while True:
        raw = ask(prompt)
        if raw.isdigit() and 1 <= int(raw) <= len(options):
            return int(raw) - 1
        print(t("invalid"))


def natural_key(text: str) -> tuple:
    return tuple(int(p) if p.isdigit() else p.lower() for p in re.split(r"(\d+)", text))


def safe_filename(name: str) -> str:
    name = os.path.basename(name.split("?", 1)[0])
    name = re.sub(r"[^A-Za-z0-9._()+\- ]+", "_", name).strip(" .")
    return name or "descarga.iso"


def make_opener() -> urllib.request.OpenerDirector:
    jar = http.cookiejar.CookieJar()
    return urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))


def http_get(url: str, opener: Optional[urllib.request.OpenerDirector] = None,
             headers: Optional[dict[str, str]] = None, timeout: int = 30) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, **(headers or {})})
    if opener:
        response = opener.open(req, timeout=timeout)
    else:
        response = urllib.request.urlopen(req, timeout=timeout)
    with response:
        return response.read().decode("utf-8", "replace")


def http_head(url: str, headers: Optional[dict[str, str]] = None,
              timeout: int = 30) -> dict[str, str]:
    req = urllib.request.Request(url, method="HEAD",
                                 headers={"User-Agent": USER_AGENT, **(headers or {})})
    with urllib.request.urlopen(req, timeout=timeout) as response:
        return {k.lower(): v for k, v in response.headers.items()}


def links_in_page(html: str) -> list[str]:
    return [urllib.parse.unquote(h) for h in re.findall(r'href=["\']([^"\']+)["\']', html)]


# ---------------------------------------------------------------------------
# Catálogo de ISOs
# ---------------------------------------------------------------------------
MS_ORG_ID = "y6jn8c31"
MS_PROFILE_ID = "606624d44113"
MS_INSTANCE_ID = "560dc9f3-1aa5-4a2f-b63c-9e18f8d0e175"
MS_API = "https://www.microsoft.com/software-download-connector/api/"

WINDOWS_CATALOG: list[dict] = [
    {"id": "win11", "label": "Windows 11 (Home/Pro/Edu)", "edition_ids": [3813, 3816],
     "page": "windows11", "efi": True},
    {"id": "win10", "label": "Windows 10 (Home/Pro/Edu)", "edition_ids": [2618],
     "page": "windows10iso", "efi": False},
]

LINUX_CATALOG: list[dict] = [
    {"id": "ubuntu-desktop", "label": "Ubuntu 24.04 LTS Desktop",
     "resolver": "dir", "url": "https://releases.ubuntu.com/24.04/",
     "pattern": r"ubuntu-24\.04[\d.]*-desktop-amd64\.iso", "ostype": "Ubuntu_64"},
    {"id": "ubuntu-server", "label": "Ubuntu 24.04 LTS Server",
     "resolver": "dir", "url": "https://releases.ubuntu.com/24.04/",
     "pattern": r"ubuntu-24\.04[\d.]*-live-server-amd64\.iso", "ostype": "Ubuntu_64"},
    {"id": "debian", "label": "Debian stable netinst (AMD64)",
     "resolver": "dir", "url": "https://cdimage.debian.org/debian-cd/current/amd64/iso-cd/",
     "pattern": r"debian-\d+(\.\d+)*-amd64-netinst\.iso", "ostype": "Debian_64"},
    {"id": "fedora", "label": "Fedora Workstation (última estable)",
     "resolver": "dir", "url": "https://mirrors.edge.kernel.org/fedora/releases/45/Workstation/x86_64/iso/",
     "pattern": r"Fedora-Workstation-Live-\d+-[\d.]+\.x86_64\.iso", "ostype": "Fedora_64"},
    {"id": "mint", "label": "Linux Mint 22 Cinnamon",
     "resolver": "dir", "url": "https://mirrors.edge.kernel.org/linuxmint/stable/22/",
     "pattern": r"linuxmint-22-cinnamon-64bit\.iso", "ostype": "LinuxMint_64"},
    {"id": "kali", "label": "Kali Linux (AMD64)",
     "resolver": "dir", "url": "https://cdimage.kali.org/current/",
     "patterns": [r"kali-linux-\d{4}\.\d+-live-amd64\.iso",
                  r"kali-linux-\d{4}\.\d+-installer-amd64\.iso",
                  r"kali-linux-\d{4}\.\d+-installer-netinst-amd64\.iso"],
     "ostype": "Kali_64"},
    {"id": "arch", "label": "Arch Linux (latest)",
     "resolver": "dir", "url": "https://mirror.rackspace.com/archlinux/iso/latest/",
     "pattern": r"archlinux-x86_64\.iso", "ostype": "ArchLinux_64"},
]

SUM_FILES = ("SHA256SUMS", "sha256sums.txt", "sha256sum.txt", "CHECKSUM", "SHA256SUMS.txt")


@dataclass
class ResolvedISO:
    name: str
    url: str
    label: str
    size: Optional[int] = None
    sha256: Optional[str] = None
    ostype: str = "Other_64"
    efi: bool = False
    architecture: str = "x64"
    source: str = ""


def resolve_directory(entry: dict, logger: Logger, verify: bool = True) -> ResolvedISO:
    """Resuelve la ISO más reciente listada en un directorio HTTP público."""
    base = entry["url"]
    logger.detail(f"Listando {base}")
    html = http_get(base)
    hrefs = links_in_page(html)
    patterns = entry.get("patterns") or [entry["pattern"]]
    candidates: set[str] = set()
    used_pattern = patterns[0]
    for pattern in patterns:
        candidates = {os.path.basename(urllib.parse.urlparse(href).path) for href in hrefs
                      if re.fullmatch(pattern, os.path.basename(urllib.parse.urlparse(href).path))}
        if candidates:
            used_pattern = pattern
            break
    if not candidates:
        raise ToolError(f"No se encontró ninguna ISO en {base} con el patrón {used_pattern}")
    filename = sorted(candidates, key=natural_key)[-1]
    url = urllib.parse.urljoin(base, urllib.parse.quote(filename))
    size = None
    try:
        head = http_head(url)
        if head.get("content-length", "").isdigit():
            size = int(head["content-length"])
    except (urllib.error.URLError, OSError) as exc:
        logger.warn(f"No se pudo consultar el tamaño: {exc}")

    sha = None
    if verify:
        sha = find_checksum(url, filename, logger)
    return ResolvedISO(name=filename, url=url, label=entry["label"], size=size,
                       sha256=sha, ostype=entry.get("ostype", "Other_64"),
                       architecture="x64", source=base)


def find_checksum(iso_url: str, filename: str, logger: Logger) -> Optional[str]:
    """Busca un fichero de sumas junto a la ISO y devuelve el SHA256 de esa ISO."""
    parsed = urllib.parse.urlparse(iso_url)
    directory = iso_url.rsplit("/", 1)[0] + "/"
    stem = filename[:-4] if filename.lower().endswith(".iso") else filename
    candidates = [urllib.parse.urljoin(directory, name) for name in SUM_FILES]
    candidates.append(urllib.parse.urljoin(directory, stem + "-CHECKSUM"))
    if parsed.path.lower().endswith(".iso"):
        candidates.append(iso_url + ".sha256")
    def parse_sums(text: str, source: str) -> Optional[str]:
        for line in text.splitlines():
            line = line.strip()
            match = re.match(r"^([0-9a-fA-F]{64})\s+\*?(.+)$", line)
            if match and os.path.basename(match.group(2).strip().strip('"')) == filename:
                logger.detail(f"SHA256 encontrado en {source}")
                return match.group(1).lower()
            # Formato de Fedora: SHA256 (nombre.iso) = hash
            match = re.match(r"^SHA256\s+\(?([^)]+)\)?\s*=\s*([0-9a-fA-F]{64})$", line, re.I)
            if match and os.path.basename(match.group(1).strip()) == filename:
                logger.detail(f"SHA256 encontrado en {source}")
                return match.group(2).lower()
        return None

    def try_urls(urls: Iterable[str]) -> Optional[str]:
        for candidate in urls:
            try:
                found = parse_sums(http_get(candidate, timeout=20), candidate)
                if found:
                    return found
            except (urllib.error.URLError, OSError):
                continue
        return None

    found = try_urls(candidates)
    if found:
        return found
    # Fedora, por ejemplo, usa un nombre de fichero de sumas derivado de la ISO.
    try:
        listing = links_in_page(http_get(directory, timeout=20))
    except (urllib.error.URLError, OSError):
        listing = []
    extra = [urllib.parse.urljoin(directory, href) for href in listing
             if re.search(r"(checksum|sha256)", href, re.I)]
    found = try_urls(extra)
    if found:
        return found
    logger.detail("No se encontró suma SHA256 para esta ISO")
    return None


class MicrosoftResolver:
    """Resolución de URLs oficiales de Windows mediante el connector de Microsoft."""

    def __init__(self, logger: Logger) -> None:
        self.logger = logger
        self.opener = make_opener()

    def _check_ban(self, locale: str) -> None:
        page = http_get(f"https://www.microsoft.com/{locale}/software-download/windows11",
                        self.opener, timeout=30)
        match = re.search(r'id="msg-01"[^>]*value="(.*?)"', page)
        if match and "715-123130" in match.group(1):
            raise ToolError("Microsoft ha bloqueado temporalmente las descargas desde esta IP "
                            "(código 715-123130). Prueba más tarde o usa una URL personalizada.")

    def _handshake(self, session_id: str) -> None:
        url = (f"https://vlscppe.microsoft.com/tags?org_id={MS_ORG_ID}"
               f"&session_id={session_id}")
        http_get(url, self.opener, timeout=20)
        mdt_url = (f"https://ov-df.microsoft.com/mdt.js?instanceId={MS_INSTANCE_ID}"
                   f"&PageId=si&session_id={session_id}")
        script = http_get(mdt_url, self.opener, timeout=20)
        w = re.search(r"[?&]w=([A-Fa-f0-9]+)", script)
        rticks = re.search(r'rticks\=\"\+?(\d+)', script)
        if not w or not rticks:
            raise ToolError("No se pudo completar la verificación de Microsoft (ov-df)")
        callback = (f"https://ov-df.microsoft.com/?session_id={session_id}"
                    f"&CustomerId={MS_INSTANCE_ID}&PageId=si&w={w.group(1)}"
                    f"&mdt={int(time.time() * 1000)}&rticks={rticks.group(1)}")
        http_get(callback, self.opener, timeout=20)

    def _api(self, endpoint: str, params: dict, headers: Optional[dict] = None) -> dict:
        url = MS_API + endpoint + "?" + urllib.parse.urlencode(params)
        last_error: Optional[Exception] = None
        for attempt in range(3):
            try:
                data = json.loads(http_get(url, self.opener, headers, timeout=30))
                errors = (data.get("ValidationContainer") or {}).get("Errors") or []
                if errors:
                    raise ToolError(str(errors[0].get("Value", errors[0])))
                return data
            except (ToolError, ValueError, urllib.error.URLError) as exc:
                last_error = exc
                if attempt < 2:
                    time.sleep(2)
        raise ToolError(f"Falló la consulta a Microsoft: {last_error}")

    def languages(self, entry: dict, locale: str = "en-US") -> tuple[list[str], str]:
        self._check_ban(locale)
        session_id = str(uuid.uuid4())
        self._handshake(session_id)
        languages: list[str] = []
        for edition_id in entry["edition_ids"]:
            data = self._api("getskuinformationbyproductedition", {
                "profile": MS_PROFILE_ID,
                "productEditionId": edition_id,
                "SKU": "undefined",
                "friendlyFileName": "undefined",
                "Locale": locale,
                "sessionID": session_id,
            })
            for sku in data.get("Skus", []):
                name = sku.get("Language") or sku.get("LocalizedLanguage")
                if name and name not in languages:
                    languages.append(name)
        return sorted(languages), session_id

    def resolve(self, entry: dict, language: str, arch: str,
                locale: str = "en-US") -> ResolvedISO:
        self._check_ban(locale)
        session_id = str(uuid.uuid4())
        self._handshake(session_id)
        sku_ids: list[str] = []
        for edition_id in entry["edition_ids"]:
            data = self._api("getskuinformationbyproductedition", {
                "profile": MS_PROFILE_ID,
                "productEditionId": edition_id,
                "SKU": "undefined",
                "friendlyFileName": "undefined",
                "Locale": locale,
                "sessionID": session_id,
            })
            for sku in data.get("Skus", []):
                names = {str(sku.get("Language") or "").lower(),
                         str(sku.get("LocalizedLanguage") or "").lower()}
                if language.lower() in names:
                    sku_ids.append(str(sku["Id"]))
        if not sku_ids:
            raise ToolError(f"Idioma '{language}' no disponible para {entry['label']}")

        desired_type = {"x86": 0, "x64": 1, "arm64": 2}.get(arch, 1)
        referer = f"https://www.microsoft.com/{locale}/{entry['page']}"
        for sku_id in sku_ids:
            data = self._api("GetProductDownloadLinksBySku", {
                "profile": MS_PROFILE_ID,
                "productEditionId": "undefined",
                "SKU": sku_id,
                "friendlyFileName": "undefined",
                "Locale": locale,
                "sessionID": session_id,
            }, {"Referer": referer})
            for option in data.get("ProductDownloadOptions", []):
                if option.get("DownloadType") == desired_type:
                    url = option["Uri"]
                    filename = safe_filename(urllib.parse.urlparse(url).path)
                    if not filename.lower().endswith(".iso"):
                        filename += f"-{entry['id']}-{arch}.iso"
                    expires = data.get("DownloadExpirationDatetime", "")
                    self.logger.detail(f"URL de Microsoft válida hasta {expires or 'desconocido'}")
                    return ResolvedISO(
                        name=filename, url=url, label=f"{entry['label']} {language} {arch}",
                        ostype=("Windows11_64" if entry["id"] == "win11" else "Windows10_64"),
                        efi=bool(entry.get("efi")), architecture=arch,
                        source=f"Microsoft connector ({entry['page']})",
                    )
        raise ToolError(f"No hay enlace {arch} para {entry['label']} en {language}")


# ---------------------------------------------------------------------------
# Descarga
# ---------------------------------------------------------------------------
class Downloader:
    def __init__(self, logger: Logger, verify: bool = True,
                 retries: int = 3, chunk_size: int = 1024 * 1024) -> None:
        self.logger = logger
        self.verify = verify
        self.retries = retries
        self.chunk_size = chunk_size

    def _fetch(self, request: urllib.request.Request, destination: Path,
               mode: str, progress: Callable[[int, Optional[int]], None]) -> None:
        with urllib.request.urlopen(request, timeout=60) as response:
            total_header = response.headers.get("Content-Length")
            total = int(total_header) + destination.stat().st_size if (
                total_header and total_header.isdigit() and mode == "ab") else (
                int(total_header) if total_header and total_header.isdigit() else None)
            done = destination.stat().st_size if mode == "ab" else 0
            last_print = 0.0
            digest = hashlib.sha256()
            if mode == "ab":
                with destination.open("rb") as existing:
                    for block in iter(lambda: existing.read(self.chunk_size), b""):
                        digest.update(block)
            with destination.open(mode) as handle:
                while True:
                    block = response.read(self.chunk_size)
                    if not block:
                        break
                    handle.write(block)
                    digest.update(block)
                    done += len(block)
                    now = time.monotonic()
                    if now - last_print > 0.2:
                        progress(done, total)
                        last_print = now
                handle.flush()
                os.fsync(handle.fileno())
            progress(done, total)
            self._last_digest = digest.hexdigest()

    def download(self, iso: ResolvedISO, directory: Path,
                 expected_sha256: Optional[str] = None) -> Path:
        directory.mkdir(parents=True, exist_ok=True)
        target = directory / safe_filename(iso.name)
        partial = directory / (safe_filename(iso.name) + ".part")
        checksum = expected_sha256 if expected_sha256 is not None else iso.sha256

        if target.exists() and checksum and self._sha256(target) == checksum.lower():
            self.logger.info(f"Ya existe y es válida: {target}")
            return target
        if target.exists() and not checksum and iso.size and target.stat().st_size == iso.size:
            self.logger.info(f"Ya existe con el tamaño esperado: {target}")
            return target

        def progress(done: int, total: Optional[int]) -> None:
            if total:
                pct = min(100.0, done * 100.0 / total)
                sys.stdout.write(f"\r  {t('download')} {pct:5.1f}%  "
                                 f"{human_size(done)}/{human_size(total)}   ")
            else:
                sys.stdout.write(f"\r  {t('download')} {human_size(done)}   ")
            sys.stdout.flush()

        for attempt in range(1, self.retries + 1):
            try:
                resume = partial.exists() and partial.stat().st_size > 0
                headers = {"User-Agent": USER_AGENT}
                if resume:
                    headers["Range"] = f"bytes={partial.stat().st_size}-"
                request = urllib.request.Request(iso.url, headers=headers)
                self._fetch(request, partial, "ab" if resume else "wb", progress)
                print()
                break
            except (urllib.error.URLError, OSError) as exc:
                print()
                if attempt == self.retries:
                    raise ToolError(f"No se pudo descargar la ISO: {exc}") from exc
                self.logger.warn(f"Intento {attempt} fallido ({exc}); reintentando...")

        if checksum and self.verify:
            actual = getattr(self, "_last_digest", self._sha256(partial))
            if actual.lower() != checksum.lower():
                partial.unlink(missing_ok=True)
                raise ToolError(f"SHA256 incorrecto. Esperado {checksum}, obtenido {actual}")
            self.logger.info("  SHA256 verificado correctamente")
        elif not checksum:
            self.logger.warn("No había SHA256 disponible: no se pudo verificar la integridad")

        partial.replace(target)
        self.logger.info(f"{t('done')}: {target} ({human_size(target.stat().st_size)})")
        return target

    @staticmethod
    def _sha256(path: Path) -> str:
        digest = hashlib.sha256()
        with path.open("rb") as handle:
            for block in iter(lambda: handle.read(1024 * 1024), b""):
                digest.update(block)
        return digest.hexdigest()


# ---------------------------------------------------------------------------
# Grabado en USB
# ---------------------------------------------------------------------------
@dataclass
class Device:
    id: str
    size: Optional[int] = None
    model: str = ""
    removable: Optional[bool] = None

    def label(self) -> str:
        size = human_size(self.size) if self.size else "?"
        return f"{self.id}  {size}  {self.model or 'sin modelo'}"


def list_devices(logger: Logger) -> list[Device]:
    if sys.platform == "win32":
        script = ("Get-Disk | Sort-Object Number | ForEach-Object { "
                  "[pscustomobject]@{ id = ('\\\\.\\PhysicalDrive' + $_.Number); "
                  "size = [int64]$_.Size; model = $_.FriendlyName; "
                  "removable = [bool]$_.IsRemovable } } | ConvertTo-Json -Compress")
        raw = subprocess.run(["powershell", "-NoProfile", "-Command", script],
                             capture_output=True, text=True, check=False, timeout=60)
        if raw.returncode != 0:
            raise ToolError("No se pudieron listar los discos: " + raw.stderr.strip())
        data = json.loads(raw.stdout.strip() or "[]")
        if isinstance(data, dict):
            data = [data]
        return [Device(id=str(d["id"]), size=d.get("size"), model=d.get("model", ""),
                       removable=d.get("removable")) for d in data]
    if sys.platform == "darwin":
        raw = subprocess.run(["diskutil", "list", "physical"], capture_output=True,
                             text=True, check=False, timeout=60)
        devices = []
        for line in raw.stdout.splitlines():
            match = re.match(r"^\s*(\d+):\s+([^\s]+)\s+(\d+(?:\.\d+)?\s*\w+)", line)
            if match:
                devices.append(Device(id=f"/dev/disk{match.group(1)}",
                                      model=match.group(2)))
        return devices
    raw = subprocess.run(["lsblk", "-J", "-d", "-b", "-o", "NAME,SIZE,TYPE,RM,MODEL,TRAN"],
                         capture_output=True, text=True, check=False, timeout=60)
    if raw.returncode != 0:
        raise ToolError("No se pudieron listar los dispositivos (¿está instalado lsblk?)")
    data = json.loads(raw.stdout).get("blockdevices", [])
    devices = []
    for item in data:
        if item.get("type") != "disk":
            continue
        removable = str(item.get("rm")) == "1"
        devices.append(Device(id="/dev/" + item["name"], size=item.get("size"),
                              model=" ".join(str(item.get(k) or "") for k in ("model", "tran")).strip(),
                              removable=removable))
    return devices


def unmount_device(device: str, logger: Logger) -> None:
    if sys.platform == "darwin":
        subprocess.run(["diskutil", "unmountDisk", device], check=False, timeout=60)
        return
    if sys.platform == "win32":
        return
    subprocess.run(["udisksctl", "unmount", "-b", device], check=False, timeout=60)
    raw = subprocess.run(["lsblk", "-J", "-b", "-o", "NAME,MOUNTPOINT"],
                         capture_output=True, text=True, check=False)
    try:
        blocks = json.loads(raw.stdout).get("blockdevices", [])
    except ValueError:
        blocks = []
    for block in blocks:
        for child in block.get("children") or []:
            mount = child.get("mountpoint")
            if mount and "/dev/" + str(block.get("name")) == device:
                logger.detail(f"Desmontando {mount}")
                subprocess.run(["umount", mount], check=False, timeout=60)


def write_usb(device: str, iso: Path, logger: Logger, assume_yes: bool = False) -> None:
    if not iso.is_file():
        raise ToolError(f"No existe la ISO: {iso}")
    devices = []
    try:
        devices = list_devices(logger)
    except (ToolError, ValueError, OSError) as exc:
        logger.warn(f"No se pudo enumerar: {exc}")
    known = next((d for d in devices if d.id.lower() == device.lower()), None)
    if known:
        print(t("confirm_usb") + ": " + known.label())
        if known.size and known.size < iso.stat().st_size:
            raise ToolError("El dispositivo es más pequeño que la ISO")
        if known.removable is False:
            logger.warn("El dispositivo no parece extraíble; revisa bien el destino")
    else:
        logger.warn(f"Dispositivo {device} no reconocido en la lista; se escribirá de todas formas")

    if not assume_yes:
        if ask(t("type_device")) != device:
            raise ToolError("El dispositivo no coincide; no se ha escrito nada")
        if ask(t("type_yes")).upper() != "YES":
            raise ToolError("Confirmación cancelada; no se ha escrito nada")

    logger.info(f"Escribiendo {iso.name} en {device} ...")
    unmount_device(device, logger)
    if sys.platform == "win32":
        match = re.search(r"PhysicalDrive(\d+)", device, re.I)
        if not match:
            raise ToolError("Formato de dispositivo Windows esperado: \\\\.\\PhysicalDriveN")
        script_dir = iso.parent
        script = script_dir / "_iso_tool_diskpart.txt"
        script.write_text(f"select disk {match.group(1)}\nclean\nexit\n", encoding="utf-8")
        result = subprocess.run(["diskpart", "/s", str(script)],
                                capture_output=True, text=True, check=False)
        script.unlink(missing_ok=True)
        if result.returncode != 0:
            raise ToolError("diskpart falló: " + result.stderr.strip())
        with open(device, "wb") as handle:
            with iso.open("rb") as source:
                while True:
                    block = source.read(4 * 1024 * 1024)
                    if not block:
                        break
                    handle.write(block)
            handle.flush()
            os.fsync(handle.fileno())
    else:
        cmd = ["dd", f"if={iso}", f"of={device}", "bs=4M", "conv=fsync"]
        if sys.platform.startswith("linux") and "GNU" in (
                subprocess.run(["dd", "--version"], capture_output=True, text=True,
                               check=False).stdout or ""):
            cmd.append("status=progress")
        subprocess.run(cmd, check=True)
        subprocess.run(["sync"], check=False)
    logger.info(t("done") + ": ISO grabada en " + device)


# ---------------------------------------------------------------------------
# Máquinas virtuales
# ---------------------------------------------------------------------------
@dataclass
class VMSettings:
    name: str
    ram_mb: int = 4096
    cpus: int = 2
    disk_gb: int = 40
    virt: str = "virtualbox"
    ostype: str = "Other_64"
    efi: bool = False


def detect_tools() -> dict[str, str]:
    found: dict[str, str] = {}
    for key, binary in (("virtualbox", "VBoxManage"), ("qemu", "qemu-img")):
        path = shutil.which(binary)
        if path:
            try:
                output = subprocess.run([path, "--version"], capture_output=True,
                                        text=True, check=False, timeout=30).stdout
                found[key] = output.strip().splitlines()[0] if output.strip() else path
            except (OSError, subprocess.SubprocessError):
                found[key] = path
    return found


def vm_folder(directory: Path, name: str) -> Path:
    safe = re.sub(r"[^A-Za-z0-9_-]+", "_", name).strip("_") or "vm"
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = directory / f"vm_{safe}_{stamp}"
    path.mkdir(parents=True, exist_ok=False)
    return path


def create_virtualbox(iso: Path, folder: Path, cfg: VMSettings, logger: Logger) -> Path:
    def vbox(*args: str) -> str:
        result = subprocess.run(["VBoxManage", *args], capture_output=True,
                                text=True, check=False, timeout=900)
        if result.returncode != 0:
            raise ToolError("VBoxManage falló: " + (result.stderr.strip() or " ".join(args)))
        return result.stdout.strip()

    ostype = cfg.ostype
    available = vbox("list", "ostypes")
    if not re.search(r"^\s*ID:\s*" + re.escape(ostype) + r"\s*$", available, re.M):
        logger.warn(f"Tipo '{ostype}' no disponible; se usa Other_64")
        ostype = "Other_64"

    vbox("createvm", "--name", cfg.name, "--ostype", ostype, "--register")
    vbox("modifyvm", cfg.name, "--memory", str(cfg.ram_mb), "--cpus", str(cfg.cpus),
         "--nic1", "nat", "--boot1", "dvd", "--boot2", "disk", "--boot3", "none",
         "--boot4", "none")
    if cfg.efi:
        vbox("modifyvm", cfg.name, "--firmware", "efi")
        if cfg.name.lower().startswith("windows 11"):
            result = subprocess.run(["VBoxManage", "modifyvm", cfg.name, "--tpm", "main", "2.0"],
                                    capture_output=True, text=True, check=False)
            if result.returncode != 0:
                logger.warn("No se pudo activar TPM 2.0; Windows 11 podría no arrancar")

    disk = folder / (re.sub(r"\W+", "_", cfg.name) + ".vdi")
    vbox("createhd", "--filename", str(disk), "--size", str(cfg.disk_gb * 1024),
         "--format", "VDI", "--variant", "Standard")
    controller = "SATA"
    vbox("storagectl", cfg.name, "--name", controller, "--add", "sata",
         "--controller", "IntelAhci")
    vbox("storageattach", cfg.name, "--storagectl", controller, "--port", "0",
         "--device", "0", "--type", "hdd", "--medium", str(disk))
    vbox("storageattach", cfg.name, "--storagectl", controller, "--port", "1",
         "--device", "0", "--type", "dvddrive", "--medium", str(iso))
    ova = folder / (re.sub(r"\W+", "_", cfg.name) + ".ova")
    result = subprocess.run(["VBoxManage", "export", cfg.name, "-o", str(ova)],
                            capture_output=True, text=True, check=False, timeout=900)
    if result.returncode != 0:
        logger.warn("No se pudo exportar la OVA: " + result.stderr.strip())
    else:
        logger.detail(f"OVA exportada: {ova}")
    (folder / "LEEME.txt").write_text(
        "Máquina virtual creada con VirtualBox.\n"
        f"Nombre: {cfg.name}\nRAM: {cfg.ram_mb} MB | CPUs: {cfg.cpus} | Disco: {cfg.disk_gb} GB\n"
        f"ISO: {iso}\n"
        "El archivo .ova es portable: importarlo con 'VBoxManage import' o desde la GUI.\n",
        encoding="utf-8")
    return folder


def create_qemu(iso: Path, folder: Path, cfg: VMSettings, logger: Logger) -> Path:
    disk = folder / "disk.qcow2"
    subprocess.run(["qemu-img", "create", "-f", "qcow2", str(disk),
                    f"{cfg.disk_gb}G"], check=True, timeout=300)
    machine = ("-machine virt -cpu cortex-a57 -bios /usr/share/qemu/OVMF.fd"
               if cfg.ostype.lower().endswith("arm64") else "")
    acceleration = "" if sys.platform == "win32" else "-enable-kvm "
    base = (f"qemu-system-x86_64 {acceleration}-m {cfg.ram_mb} -smp {cfg.cpus} {machine} "
            f"-cdrom \"{iso}\" -drive file=disk.qcow2,format=qcow2 "
            "-netdev user,id=net0 -device e1000,netdev=net0 -vga virtio")
    if sys.platform == "win32":
        launcher = folder / "start_vm.bat"
        launcher.write_text("@echo off\n" + base + "\npause\n", encoding="utf-8")
    else:
        launcher = folder / "start_vm.sh"
        launcher.write_text("#!/usr/bin/env bash\ncd \"$(dirname \"$0\")\"\n" + base + "\n",
                            encoding="utf-8")
        launcher.chmod(0o755)
    (folder / "LEEME.txt").write_text(
        "Máquina virtual creada con QEMU.\n"
        f"Nombre: {cfg.name}\nRAM: {cfg.ram_mb} MB | CPUs: {cfg.cpus} | Disco: {cfg.disk_gb} GB\n"
        f"ISO: {iso}\nEjecuta {launcher.name} desde esta carpeta.\n"
        "Si no hay KVM/Linux o HAXM/Windows, quita -enable-kvm del script.\n",
        encoding="utf-8")
    logger.detail(f"Lanzador: {launcher}")
    return folder


def compress_vm(folder: Path, zip_path: Optional[Path] = None,
                delete_original: bool = False, logger: Optional[Logger] = None) -> Path:
    zip_path = zip_path or folder.with_suffix(".zip")
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED,
                         compresslevel=9) as archive:
        for path in sorted(folder.rglob("*")):
            if path.is_file():
                archive.write(path, path.relative_to(folder.parent))
    if logger:
        logger.info(f"ZIP creado: {zip_path} ({human_size(zip_path.stat().st_size)})")
    if delete_original:
        shutil.rmtree(folder)
    return zip_path


# ---------------------------------------------------------------------------
# Interfaz interactiva
# ---------------------------------------------------------------------------
def select_iso_interactive(cfg: Settings, logger: Logger) -> ResolvedISO:
    family = choose_option([t("windows"), t("linux"), t("custom")], t("select_os"))
    if family == 0:
        entry = WINDOWS_CATALOG[choose_option([e["label"] for e in WINDOWS_CATALOG],
                                              t("select_iso"))]
        resolver = MicrosoftResolver(logger)
        print(t("resolving"))
        try:
            languages, _ = resolver.languages(entry)
        except ToolError as exc:
            logger.warn(f"{exc}. Se usará English")
            languages = ["English"]
        language = languages[choose_option(languages, t("select_lang"))]
        archs = ["x64", "ARM64"] if entry["id"] == "win11" else ["x86", "x64"]
        arch = archs[choose_option(archs, t("select_arch"))].lower()
        return resolver.resolve(entry, language, arch)

    if family == 1:
        entry = LINUX_CATALOG[choose_option([e["label"] for e in LINUX_CATALOG],
                                            t("select_iso"))]
        return resolve_directory(entry, logger, cfg.verify_checksum)

    url = ask("URL de la ISO")
    if not re.match(r"^https?://", url):
        raise ToolError("La URL debe empezar por http:// o https://")
    name = ask("Nombre del archivo", safe_filename(url)) or safe_filename(url)
    sha = ask("SHA256 (opcional)", "").lower() or None
    size = None
    try:
        head = http_head(url)
        if head.get("content-length", "").isdigit():
            size = int(head["content-length"])
    except (urllib.error.URLError, OSError) as exc:
        logger.warn(f"No se pudo consultar el tamaño: {exc}")
    return ResolvedISO(name=safe_filename(name), url=url, label="URL personalizada",
                       size=size, sha256=sha, source="manual")


def select_iso_noninteractive(args: argparse.Namespace, cfg: Settings,
                              logger: Logger) -> ResolvedISO:
    if args.iso_url:
        return ResolvedISO(
            name=safe_filename(args.iso_file or args.iso_url), url=args.iso_url,
            label="URL personalizada", sha256=(args.sha256 or "").lower() or None,
            source="manual")
    if args.iso_id:
        for entry in WINDOWS_CATALOG:
            if entry["id"] == args.iso_id:
                return MicrosoftResolver(logger).resolve(
                    entry, args.language or "English", (args.arch or "x64").lower())
        for entry in LINUX_CATALOG:
            if entry["id"] == args.iso_id:
                return resolve_directory(entry, logger, cfg.verify_checksum)
        raise ToolError(f"ID de ISO desconocido: {args.iso_id}")
    raise ToolError("Falta --iso-id o --iso-url en modo no interactivo")


def choose_virtualizer(cfg: Settings, logger: Logger, requested: Optional[str]) -> str:
    tools = detect_tools()
    if not tools:
        raise ToolError("No se encontró VirtualBox (VBoxManage) ni QEMU (qemu-img). "
                        "Instala uno de los dos para crear la VM.")
    print("Virtualizadores detectados:")
    for key, version in tools.items():
        print(f"  · {key}: {version}")
    if requested and requested != "auto":
        if requested not in tools:
            raise ToolError(f"{requested} no está instalado")
        return requested
    if cfg.preferred_virt in tools and cfg.preferred_virt != "auto":
        return cfg.preferred_virt
    if len(tools) == 1:
        return next(iter(tools))
    return tools[choose_option(list(tools), "Elige el virtualizador")]


def perform_vm(iso: Path, root: Path, cfg: Settings, logger: Logger,
               virt: str, vm_settings: VMSettings, do_zip: Optional[bool],
               assume_yes: bool) -> None:
    folder = vm_folder(root, vm_settings.name)
    logger.info(f"Creando VM en {folder} ...")
    if virt == "virtualbox":
        create_virtualbox(iso, folder, vm_settings, logger)
    else:
        create_qemu(iso, folder, vm_settings, logger)
    if do_zip is None:
        do_zip = ask_yes_no(t("ask_zip"), default=False)
    if do_zip:
        zip_path = compress_vm(folder, delete_original=False, logger=logger)
        if not assume_yes and ask_yes_no(t("ask_del_folder"), default=False):
            shutil.rmtree(folder)
            logger.detail(f"Carpeta original eliminada: {folder}")
        logger.info(f"Máquina virtual comprimida en {zip_path}")
    else:
        logger.info(f"Máquina virtual en {folder}")


def list_downloads(directory: Path, logger: Logger) -> None:
    if not directory.is_dir():
        logger.info("Aún no hay descargas.")
        return
    files = sorted((p for p in directory.glob("*.iso")), key=lambda p: p.stat().st_mtime)
    if not files:
        logger.info("Aún no hay descargas.")
        return
    print("ISOs descargadas:")
    for idx, path in enumerate(files, 1):
        print(f"  {idx}) {path.name}  {human_size(path.stat().st_size)}")
    if ask_yes_no("¿Eliminar alguna ISO? (se borrará permanentemente)", default=False):
        raw = ask("Número a eliminar (o Enter para cancelar)", "")
        if raw.isdigit() and 1 <= int(raw) <= len(files):
            target = files[int(raw) - 1]
            if ask(t("type_yes")).upper() == "YES":
                target.unlink()
                logger.info(f"Eliminada: {target}")


def interactive_menu(cfg: Settings, args: argparse.Namespace, logger: Logger) -> int:
    while True:
        print("\n" + "=" * 64)
        print(t("banner", version=VERSION))
        print("=" * 64)
        options = [t("opt_download"), t("opt_usb"), t("opt_vm"), t("opt_list"),
                   t("opt_config"), t("opt_exit")]
        choice = choose_option(options, t("choose"))
        try:
            if choice == 0:
                iso = select_iso_interactive(cfg, logger)
                iso_path = Downloader(logger, cfg.verify_checksum).download(iso, cfg.download_dir)
                action = choose_option([t("act_keep"), t("act_usb"), t("act_vm")],
                                       t("ask_action"))
                handle_action(action, iso, iso_path, cfg, args, logger)
            elif choice in (1, 2):
                iso = select_iso_interactive(cfg, logger)
                iso_path = Downloader(logger, cfg.verify_checksum).download(iso, cfg.download_dir)
                handle_action(2 if choice == 1 else 1, iso, iso_path, cfg, args, logger)
            elif choice == 3:
                list_downloads(cfg.download_dir, logger)
            elif choice == 4:
                new_dir = ask("Directorio de descargas", str(cfg.download_dir))
                cfg.download_dir = Path(new_dir).expanduser()
                cfg.verify_checksum = ask_yes_no("Verificar SHA256 cuando esté disponible",
                                                 cfg.verify_checksum)
                cfg.preferred_virt = ask("Virtualizador preferido (auto/virtualbox/qemu)",
                                         cfg.preferred_virt)
                save_config(cfg)
                logger.info("Configuración guardada en " + str(config_path()))
            else:
                return 0
        except ToolError as exc:
            logger.error(str(exc))
        except (subprocess.SubprocessError, OSError, ValueError) as exc:
            logger.error(str(exc))


def handle_action(action: int, iso: ResolvedISO, iso_path: Path, cfg: Settings,
                  args: argparse.Namespace, logger: Logger) -> None:
    if action == 0:
        return
    if action == 1:
        devices = list_devices(logger)
        if not devices:
            raise ToolError("No se encontraron dispositivos de almacenamiento")
        idx = choose_option([d.label() for d in devices], "Elige el pendrive")
        write_usb(devices[idx].id, iso_path, logger)
        return
    virt = choose_virtualizer(cfg, logger, args.virt)
    vm_settings = VMSettings(
        name=ask("Nombre de la máquina virtual", iso.label),
        ram_mb=int(ask("RAM en MB", str(cfg.vm_ram_mb))),
        cpus=int(ask("Número de CPUs", str(cfg.vm_cpus))),
        disk_gb=int(ask("Disco en GB", str(cfg.vm_disk_gb))),
        virt=virt, ostype=iso.ostype, efi=iso.efi)
    perform_vm(iso_path, cfg.download_dir, cfg, logger, virt, vm_settings,
               None, False)


def run_noninteractive(args: argparse.Namespace, cfg: Settings, logger: Logger) -> int:
    iso = select_iso_noninteractive(args, cfg, logger)
    total = human_size(iso.size) if iso.size else "tamaño desconocido"
    logger.info(f"ISO resuelta: {iso.label} ({total})")
    logger.info("URL: " + iso.url)
    if args.dry_run:
        logger.info("Modo --dry-run: no se descarga ni se escribe nada")
        return 0
    iso_path = Downloader(logger, cfg.verify_checksum).download(iso, cfg.download_dir)
    if args.action == "download":
        return 0
    if args.action == "usb":
        if not args.device:
            raise ToolError("Falta --device para grabar en USB")
        if not args.yes:
            raise ToolError("Falta --yes para confirmar el borrado del dispositivo")
        write_usb(args.device, iso_path, logger, assume_yes=True)
        return 0
    if args.action == "vm":
        virt = choose_virtualizer(cfg, logger, args.virt)
        settings = VMSettings(
            name=args.vm_name or iso.label, ram_mb=args.vm_ram or cfg.vm_ram_mb,
            cpus=args.vm_cpus or cfg.vm_cpus, disk_gb=args.vm_disk or cfg.vm_disk_gb,
            virt=virt, ostype=iso.ostype, efi=iso.efi)
        do_zip = True if args.zip else (False if args.no_zip else None)
        if do_zip is None and not args.yes:
            raise ToolError("Indica --zip o --no-zip (o usa --yes para no comprimir)")
        perform_vm(iso_path, cfg.download_dir, cfg, logger, virt, settings,
                   do_zip, args.yes)
        return 0
    raise ToolError(f"Acción desconocida: {args.action}")


# ---------------------------------------------------------------------------
# Prueba interna rápida (sin red)
# ---------------------------------------------------------------------------
def self_test() -> int:
    checks: list[tuple[str, bool]] = []

    def check(name: str, condition: bool) -> None:
        checks.append((name, bool(condition)))

    check("catálogo Windows", len(WINDOWS_CATALOG) == 2)
    check("catálogo Linux", len(LINUX_CATALOG) >= 5)
    check("orden natural", sorted(["x-10.iso", "x-2.iso"], key=natural_key)[0] == "x-2.iso")
    check("nombre seguro", safe_filename("foo/bar?t=1") == "bar")
    check("suma SHA256", bool(re.match(r"^[0-9a-f]{64}$", "0" * 64)))
    check("traducciones", all(k in TR["en"] and k in TR["ast"] for k in TR["es"]))
    check("herramientas detectables", isinstance(detect_tools(), dict))
    check("rutas de configuración", isinstance(config_path(), Path))
    ok = sum(1 for _, passed in checks if passed)
    for name, passed in checks:
        print(f"  [{'OK' if passed else 'FAIL'}] {name}")
    print(f"{ok}/{len(checks)} comprobaciones superadas")
    return 0 if ok == len(checks) else 1


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------
def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="iso-tool",
        description="Descarga ISOs de Windows/Linux, las graba en USB o crea una VM.")
    parser.add_argument("--version", action="version", version=f"{APP_NAME} {VERSION}")
    parser.add_argument("--lang", choices=sorted(TR), default=None, help="Idioma de la interfaz")
    parser.add_argument("--config", type=Path, help="Ruta alternativa de config.json")
    parser.add_argument("--download-dir", type=Path, help="Directorio de descargas")
    parser.add_argument("--verbose", action="store_true", help="Más detalle en consola")
    parser.add_argument("--log-file", type=Path, help="Archivo de registro")
    parser.add_argument("--self-test", action="store_true", help="Prueba interna sin red")
    parser.add_argument("--iso-id", help="ID del catálogo (win11, ubuntu-desktop, ...)")
    parser.add_argument("--iso-url", help="URL personalizada de una ISO")
    parser.add_argument("--iso-file", help="Nombre de archivo para --iso-url")
    parser.add_argument("--sha256", help="SHA256 esperado para --iso-url")
    parser.add_argument("--language", help="Idioma de Windows (English, Spanish, ...)")
    parser.add_argument("--arch", choices=["x86", "x64", "arm64"], help="Arquitectura")
    parser.add_argument("--action", choices=["download", "usb", "vm"],
                        help="Acción en modo no interactivo")
    parser.add_argument("--device", help="Dispositivo USB (ej. /dev/sdb o PhysicalDrive1)")
    parser.add_argument("--virt", choices=["virtualbox", "qemu", "auto"], help="Virtualizador")
    parser.add_argument("--vm-name", help="Nombre de la VM")
    parser.add_argument("--vm-ram", type=int, help="RAM de la VM en MB")
    parser.add_argument("--vm-cpus", type=int, help="CPUs de la VM")
    parser.add_argument("--vm-disk", type=int, help="Disco de la VM en GB")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--zip", action="store_true", help="Comprimir la VM en ZIP")
    group.add_argument("--no-zip", action="store_true", help="No comprimir la VM")
    parser.add_argument("--yes", action="store_true", help="No pedir confirmaciones")
    parser.add_argument("--dry-run", action="store_true",
                        help="Resolver y mostrar la URL sin descargar")
    return parser


def main(argv: Optional[list[str]] = None) -> int:
    global LANG
    args = build_parser().parse_args(argv)
    cfg = load_config(args.config)
    LANG = args.lang or cfg.language or "es"
    if args.download_dir:
        cfg.download_dir = args.download_dir.expanduser()
    logger = Logger(args.verbose, args.log_file or (cfg.download_dir / "iso_tool.log"))

    if args.self_test:
        return self_test()

    if args.iso_id or args.iso_url or args.action or args.dry_run:
        try:
            return run_noninteractive(args, cfg, logger)
        except ToolError as exc:
            logger.error(str(exc))
            return 2
        except (subprocess.SubprocessError, OSError, ValueError) as exc:
            logger.error(str(exc))
            return 3
        except KeyboardInterrupt:
            print("\nCancelado.")
            return 130

    try:
        return interactive_menu(cfg, args, logger)
    except KeyboardInterrupt:
        print("\nCancelado.")
        return 130


if __name__ == "__main__":
    sys.exit(main())
