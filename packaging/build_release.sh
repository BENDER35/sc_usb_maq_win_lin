#!/usr/bin/env bash
# Construye los artefactos de release: ZIP, DEB y RPM.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
VERSION="$(grep -m1 '^VERSION = ' "$ROOT/iso_tool.py" | cut -d'"' -f2)"
DIST="$ROOT/dist"
STAGE="$DIST/stage/iso-tool-$VERSION"

echo "Versión: $VERSION"
rm -rf "$DIST"
mkdir -p "$STAGE" "$DIST"

# ---------------------------------------------------------------- ZIP
for file in iso_tool.py run.sh run.bat README.md README.en.md README.ast.md \
            GUIA_DIDACTICA.md GUIA_DIDACTICA.en.md GUIA_DIDACTICA.ast.md \
            LICENSE CHANGELOG.md .gitignore; do
    install -m 0644 "$ROOT/$file" "$STAGE/$file"
done
chmod 0755 "$STAGE/iso_tool.py" "$STAGE/run.sh"
mkdir -p "$STAGE/tests" "$STAGE/packaging" "$STAGE/.github/workflows"
cp "$ROOT/tests/test_iso_tool.py" "$STAGE/tests/"
cp -R "$ROOT/packaging/deb" "$ROOT/packaging/rpm" "$ROOT/packaging/build_release.sh" "$STAGE/packaging/"
cp "$ROOT/.github/workflows/"*.yml "$STAGE/.github/workflows/"
(cd "$DIST/stage" && zip -q -r "$DIST/iso-tool-$VERSION-windows-linux.zip" "iso-tool-$VERSION")

# ---------------------------------------------------------------- DEB
DEB_ROOT="$DIST/deb/iso-tool_${VERSION}_all"
mkdir -p "$DEB_ROOT/DEBIAN" "$DEB_ROOT/usr/bin" \
         "$DEB_ROOT/usr/share/doc/iso-tool" "$DEB_ROOT/usr/share/licenses/iso-tool"
sed "s/^Version: .*/Version: $VERSION/" "$ROOT/packaging/deb/DEBIAN/control" > "$DEB_ROOT/DEBIAN/control"
install -m 0755 "$ROOT/iso_tool.py" "$DEB_ROOT/usr/bin/iso-tool"
for file in README.md README.en.md README.ast.md GUIA_DIDACTICA.md \
            GUIA_DIDACTICA.en.md GUIA_DIDACTICA.ast.md CHANGELOG.md; do
    install -m 0644 "$ROOT/$file" "$DEB_ROOT/usr/share/doc/iso-tool/$file"
done
install -m 0644 "$ROOT/LICENSE" "$DEB_ROOT/usr/share/licenses/iso-tool/copyright"
dpkg-deb --build --root-owner-group "$DEB_ROOT" "$DIST/iso-tool_${VERSION}_all.deb"

# ---------------------------------------------------------------- RPM
RPM_TOP="$DIST/rpm"
mkdir -p "$RPM_TOP/BUILD" "$RPM_TOP/RPMS" "$RPM_TOP/SPECS" \
         "$RPM_TOP/SOURCES" "$RPM_TOP/SRPMS"
tar -czf "$RPM_TOP/SOURCES/iso-tool-$VERSION.tar.gz" \
    -C "$DIST/stage" "iso-tool-$VERSION"
sed "s/^Version:        .*/Version:        $VERSION/" \
    "$ROOT/packaging/rpm/iso-tool.spec" > "$RPM_TOP/SPECS/iso-tool.spec"
rpmbuild -bb --define "_topdir $RPM_TOP" "$RPM_TOP/SPECS/iso-tool.spec"
find "$RPM_TOP/RPMS" -name '*.rpm' -exec cp {} "$DIST/" \;

# ---------------------------------------------------------------- Resumen
echo
echo "Artefactos generados en $DIST:"
(cd "$DIST" && sha256sum -- ./*.zip ./*.deb ./*.rpm)
