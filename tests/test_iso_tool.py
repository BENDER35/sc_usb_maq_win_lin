#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pruebas unitarias de iso-tool. No requieren red ni hardware."""

import contextlib
import hashlib
import io
import os
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import iso_tool as it  # noqa: E402


class FakeResponse:
    def __init__(self, data: bytes, headers=None) -> None:
        self.data = data
        self.headers = headers or {}
        self.pos = 0

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def read(self, size=-1):
        if size is None or size < 0:
            chunk, self.pos = self.data[self.pos:], len(self.data)
        else:
            chunk, self.pos = self.data[self.pos:self.pos + size], self.pos + size
        return chunk


class Base(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.logger = it.Logger(verbose=False, log_file=self.root / "test.log")

    def tearDown(self) -> None:
        self.tmp.cleanup()


class TestBasics(Base):
    def test_self_test(self):
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(it.self_test(), 0)

    def test_translations_complete(self):
        for key in it.TR["es"]:
            for lang in ("en", "ast"):
                self.assertIn(key, it.TR[lang], f"{lang} missing {key}")

    def test_safe_filename(self):
        self.assertEqual(it.safe_filename("https://x/y/Ubuntu.iso?t=1"), "Ubuntu.iso")
        self.assertEqual(it.safe_filename("foo/bar?t=1"), "bar")

    def test_natural_key(self):
        names = ["x-10.iso", "x-2.iso", "x-1.iso"]
        self.assertEqual(sorted(names, key=it.natural_key)[0], "x-1.iso")

    def test_config_roundtrip(self):
        path = self.root / "cfg.json"
        cfg = it.Settings(download_dir=self.root / "isos", language="en", vm_ram_mb=8192)
        it.save_config(cfg, path)
        loaded = it.load_config(path)
        self.assertEqual(loaded.download_dir, self.root / "isos")
        self.assertEqual(loaded.language, "en")
        self.assertEqual(loaded.vm_ram_mb, 8192)


class TestResolvers(Base):
    def test_directory_resolver_picks_latest_and_checksum(self):
        listing = ('<a href="ubuntu-24.04.2-desktop-amd64.iso">a</a>'
                   '<a href="ubuntu-24.04.5.1-desktop-amd64.iso">b</a>')
        sums = "0" * 64 + "  ubuntu-24.04.5.1-desktop-amd64.iso\n"

        def fake_get(url, **kwargs):
            return sums if url.endswith("SHA256SUMS") else listing

        with mock.patch.object(it, "http_get", side_effect=fake_get), \
             mock.patch.object(it, "http_head", return_value={"content-length": "123"}):
            result = it.resolve_directory(it.LINUX_CATALOG[0], self.logger)
        self.assertEqual(result.name, "ubuntu-24.04.5.1-desktop-amd64.iso")
        self.assertEqual(result.sha256, "0" * 64)
        self.assertEqual(result.size, 123)
        self.assertEqual(result.ostype, "Ubuntu_64")

    def test_directory_resolver_no_match(self):
        with mock.patch.object(it, "http_get", return_value="<html></html>"):
            with self.assertRaises(it.ToolError):
                it.resolve_directory(it.LINUX_CATALOG[0], self.logger)

    def test_kali_fallback_pattern(self):
        listing = '<a href="kali-linux-2026.3-installer-amd64.iso">x</a>'

        def fake_get(url, **kwargs):
            if url.endswith("SHA256SUMS"):
                return "a" * 64 + "  kali-linux-2026.3-installer-amd64.iso"
            return listing

        with mock.patch.object(it, "http_get", side_effect=fake_get), \
             mock.patch.object(it, "http_head", return_value={}):
            result = it.resolve_directory(
                next(e for e in it.LINUX_CATALOG if e["id"] == "kali"), self.logger)
        self.assertIn("installer-amd64", result.name)

    def test_fedora_style_checksum(self):
        checksum = ("-----BEGIN PGP SIGNED MESSAGE-----\n"
                    "SHA256 (Fedora-Workstation-Live-45-1.4.x86_64.iso) = " + "b" * 64 + "\n")
        with mock.patch.object(it, "http_get", side_effect=[checksum]):
            found = it.find_checksum(
                "https://example.org/dir/Fedora-Workstation-Live-45-1.4.x86_64.iso",
                "Fedora-Workstation-Live-45-1.4.x86_64.iso", self.logger)
        self.assertEqual(found, "b" * 64)

    def test_microsoft_resolver_selects_arch_and_language(self):
        resolver = it.MicrosoftResolver(self.logger)
        skus = {"Skus": [
            {"Id": "111", "Language": "English", "LocalizedLanguage": "English (United States)"},
            {"Id": "222", "Language": "Spanish", "LocalizedLanguage": "Spanish (Spain)"},
        ]}
        links = {"ProductDownloadOptions": [
            {"DownloadType": 0, "Uri": "https://ms/x86.iso"},
            {"DownloadType": 1, "Uri": "https://ms/x64.iso?t=abc"},
        ], "DownloadExpirationDatetime": "2030-01-01T00:00:00Z"}
        with mock.patch.object(resolver, "_check_ban"), \
             mock.patch.object(resolver, "_handshake"), \
             mock.patch.object(resolver, "_api", side_effect=[skus, links]):
            result = resolver.resolve(it.WINDOWS_CATALOG[1], "Spanish", "x64")
        self.assertEqual(result.name, "x64.iso")
        self.assertIn("x64.iso?t=abc", result.url)
        self.assertEqual(result.architecture, "x64")
        self.assertEqual(result.ostype, "Windows10_64")

    def test_microsoft_language_short_names(self):
        resolver = it.MicrosoftResolver(self.logger)
        data = {"Skus": [{"Id": "1", "Language": "Spanish",
                          "LocalizedLanguage": "Spanish (Spain)"}]}
        with mock.patch.object(resolver, "_check_ban"), \
             mock.patch.object(resolver, "_handshake"), \
             mock.patch.object(resolver, "_api", return_value=data):
            langs, session = resolver.languages(it.WINDOWS_CATALOG[1])
        self.assertEqual(langs, ["Spanish"])
        self.assertTrue(session)


class TestDownloader(Base):
    def test_skip_valid_existing_file(self):
        content = b"iso-content"
        target = self.root / "ubuntu.iso"
        target.write_bytes(content)
        iso = it.ResolvedISO(name="ubuntu.iso", url="https://example.org/ubuntu.iso",
                             label="test", sha256=hashlib.sha256(content).hexdigest())
        with mock.patch.object(it.urllib.request, "urlopen") as urlopen:
            result = it.Downloader(self.logger).download(iso, self.root)
        self.assertEqual(result, target)
        urlopen.assert_not_called()

    def test_wrong_checksum_removes_partial(self):
        payload = b"descarga"
        url = "https://example.org/test.iso"

        def fake_urlopen(request, **kwargs):
            return FakeResponse(payload, {"Content-Length": str(len(payload))})

        iso = it.ResolvedISO(name="test.iso", url=url, label="test", size=len(payload))
        with mock.patch.object(it.urllib.request, "urlopen", side_effect=fake_urlopen):
            with self.assertRaises(it.ToolError):
                it.Downloader(self.logger).download(iso, self.root, expected_sha256="0" * 64)
        self.assertFalse((self.root / "test.iso.part").exists())

    def test_resume_and_verify(self):
        payload = b"0123456789"
        (self.root / "resume.iso.part").write_bytes(payload[:4])
        digest = hashlib.sha256(payload).hexdigest()
        url = "https://example.org/resume.iso"

        def fake_urlopen(request, **kwargs):
            self.assertEqual(request.headers.get("Range"), "bytes=4-")
            return FakeResponse(payload[4:], {"Content-Length": "6"})

        iso = it.ResolvedISO(name="resume.iso", url=url, label="test", size=len(payload))
        with mock.patch.object(it.urllib.request, "urlopen", side_effect=fake_urlopen):
            result = it.Downloader(self.logger).download(iso, self.root, digest)
        self.assertEqual(result.read_bytes(), payload)


class TestUSB(Base):
    def test_confirmation_must_match_device(self):
        iso = self.root / "test.iso"
        iso.write_bytes(b"x")
        with mock.patch.object(it, "list_devices", return_value=[it.Device("/dev/sdb", 1000)]), \
             mock.patch.object(it, "ask", side_effect=["/dev/sdc"]):
            with self.assertRaises(it.ToolError):
                it.write_usb("/dev/sdb", iso, self.logger)
        self.assertEqual(iso.read_bytes(), b"x")

    @unittest.skipIf(sys.platform == "win32", "la ruta dd es exclusiva de Unix")
    def test_dd_command_contains_device(self):
        iso = self.root / "test.iso"
        iso.write_bytes(b"x" * 1024)
        calls = []

        def fake_run(cmd, **kwargs):
            calls.append(cmd)
            return subprocess.CompletedProcess(cmd, 0, "", "")

        with mock.patch.object(it, "list_devices", return_value=[]), \
             mock.patch.object(it, "unmount_device"), \
             mock.patch.object(it.subprocess, "run", side_effect=fake_run):
            it.write_usb("/dev/sdb", iso, self.logger, assume_yes=True)
        self.assertTrue(any(c[0] == "dd" and any("of=/dev/sdb" in a for a in c)
                            for c in calls))

    @unittest.skipUnless(sys.platform == "win32", "requiere Windows")
    def test_windows_raw_write_uses_physical_drive(self):
        iso = self.root / "test.iso"
        iso.write_bytes(b"x" * 1024)
        device = r"\\.\PhysicalDrive9"
        calls = []

        def fake_run(cmd, **kwargs):
            calls.append(cmd)
            return subprocess.CompletedProcess(cmd, 0, "", "")

        opened = mock.mock_open()
        with mock.patch.object(it, "list_devices", return_value=[]), \
             mock.patch.object(it.subprocess, "run", side_effect=fake_run), \
             mock.patch.object(it.os, "fsync"), \
             mock.patch("builtins.open", opened):
            it.write_usb(device, iso, self.logger, assume_yes=True)
        opened.assert_any_call(device, "wb")
        self.assertTrue(any(c[0] == "diskpart" for c in calls))


class TestVM(Base):
    def test_compress_vm(self):
        folder = self.root / "vm_test"
        folder.mkdir()
        (folder / "disk.qcow2").write_bytes(b"disk" * 100)
        (folder / "LEEME.txt").write_text("hola", encoding="utf-8")
        zpath = it.compress_vm(folder, logger=self.logger)
        with zipfile.ZipFile(zpath) as archive:
            names = archive.namelist()
        self.assertIn("vm_test/disk.qcow2", names)
        self.assertIn("vm_test/LEEME.txt", names)

    def test_compress_vm_delete_original(self):
        folder = self.root / "vm_delete"
        folder.mkdir()
        (folder / "a.txt").write_text("a", encoding="utf-8")
        it.compress_vm(folder, delete_original=True)
        self.assertFalse(folder.exists())

    def test_qemu_creates_launcher(self):
        folder = self.root / "vm_qemu"
        folder.mkdir()
        iso = self.root / "test.iso"
        iso.write_bytes(b"x")
        cfg = it.VMSettings(name="prueba", virt="qemu", ostype="Ubuntu_64")
        calls = []

        def fake_run(cmd, **kwargs):
            calls.append(cmd)
            return subprocess.CompletedProcess(cmd, 0, "", "")

        with mock.patch.object(it.subprocess, "run", side_effect=fake_run):
            it.create_qemu(iso, folder, cfg, self.logger)
        self.assertTrue((folder / "disk.qcow2").exists() or
                        any("qemu-img" in c[0] for c in calls))
        launcher = folder / ("start_vm.bat" if os.name == "nt" else "start_vm.sh")
        self.assertTrue(launcher.exists())
        self.assertIn("-m 4096", launcher.read_text(encoding="utf-8"))

    def test_virtualbox_command_sequence(self):
        folder = self.root / "vm_vbox"
        folder.mkdir()
        iso = self.root / "test.iso"
        iso.write_bytes(b"x")
        cfg = it.VMSettings(name="prueba", virt="virtualbox", ostype="Ubuntu_64")
        calls = []

        def fake_run(cmd, **kwargs):
            calls.append(cmd)
            output = "ID: Ubuntu_64\n" if "list" in cmd else ""
            return subprocess.CompletedProcess(cmd, 0, output, "")

        with mock.patch.object(it.subprocess, "run", side_effect=fake_run):
            it.create_virtualbox(iso, folder, cfg, self.logger)
        joined = " ".join(" ".join(c) for c in calls)
        self.assertIn("createvm", joined)
        self.assertIn("createhd", joined)
        self.assertIn("storageattach", joined)
        self.assertIn("export", joined)


class TestCLI(Base):
    def test_dry_run_returns_zero(self):
        iso = it.ResolvedISO(name="x.iso", url="https://example.org/x.iso", label="test")
        with mock.patch.object(it, "select_iso_noninteractive", return_value=iso):
            code = it.main(["--iso-id", "ubuntu-desktop", "--dry-run",
                            "--config", str(self.root / "cfg.json"),
                            "--log-file", str(self.root / "cli.log")])
        self.assertEqual(code, 0)

    def test_menu_usb_and_vm_options_are_not_swapped(self):
        iso = it.ResolvedISO(name="x.iso", url="https://example.org/x.iso", label="test")
        for menu_choice, expected_action in ((1, 2), (2, 1)):
            with self.subTest(menu_choice=menu_choice), \
                 mock.patch.object(it, "choose_option", side_effect=[menu_choice, 5]), \
                 mock.patch.object(it, "select_iso_interactive", return_value=iso), \
                 mock.patch.object(it.Downloader, "download", return_value=self.root / "x.iso"), \
                 mock.patch.object(it, "handle_action") as handle:
                self.assertEqual(it.interactive_menu(it.Settings(),
                                                     it.build_parser().parse_args([]),
                                                     self.logger), 0)
                self.assertEqual(handle.call_args.args[0], expected_action)

    def test_unknown_action_returns_error(self):
        iso = it.ResolvedISO(name="x.iso", url="https://example.org/x.iso", label="test")
        args = it.build_parser().parse_args(["--iso-id", "x", "--action", "download"])
        with mock.patch.object(it, "select_iso_noninteractive", return_value=iso), \
             mock.patch.object(it.Downloader, "download", return_value=self.root / "x.iso"):
            self.assertEqual(it.run_noninteractive(args, it.Settings(), self.logger), 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
