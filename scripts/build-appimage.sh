#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
SRC_DIR="$ROOT_DIR/src"
OUTPUT_DIR="$ROOT_DIR/dist"
OUTPUT_APPIMAGE="$OUTPUT_DIR/Spa-Reader-x86_64.AppImage"
BUILD_DIR="$(mktemp -d "${TMPDIR:-/tmp}/spa-reader-appimage.XXXXXX")"
trap 'rm -rf "$BUILD_DIR"' EXIT

if [[ "$(uname -m)" != "x86_64" ]]; then
    echo "AppImage builds are currently supported on x86_64 Linux only." >&2
    exit 1
fi

for command in python3 curl mksquashfs; do
    if ! command -v "$command" >/dev/null 2>&1; then
        echo "Missing build requirement: $command" >&2
        exit 1
    fi
done

if ! python3 -c 'import tkinter' >/dev/null 2>&1; then
    echo "Python Tkinter is required. Install the python3-tk system package." >&2
    exit 1
fi

python3 -m venv "$BUILD_DIR/venv"
"$BUILD_DIR/venv/bin/python" -m pip install -r "$ROOT_DIR/requirements-build.txt"

"$BUILD_DIR/venv/bin/python" -m PyInstaller \
    --clean \
    --noconfirm \
    --onedir \
    --name SpaReader \
    --distpath "$BUILD_DIR/pyinstaller-dist" \
    --workpath "$BUILD_DIR/work" \
    --specpath "$BUILD_DIR" \
    --collect-all PIL \
    --collect-all requests \
    "$SRC_DIR/main.py"

APP_DIR="$BUILD_DIR/AppDir"
mkdir -p "$APP_DIR/usr/lib/spa-reader" "$APP_DIR/usr/bin"
cp -a "$BUILD_DIR/pyinstaller-dist/SpaReader/." "$APP_DIR/usr/lib/spa-reader/"
ln -s ../lib/spa-reader/SpaReader "$APP_DIR/usr/bin/spa-reader"

cat > "$APP_DIR/AppRun" <<'APPRUN'
#!/bin/sh
APPDIR="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
exec "$APPDIR/usr/bin/spa-reader" "$@"
APPRUN

cat > "$APP_DIR/spa-reader.desktop" <<'DESKTOP'
[Desktop Entry]
Type=Application
Name=Spa-Reader
Comment=Track your reading and Kindle clippings
Exec=spa-reader
Icon=spa-reader
Categories=Office;Education;
Terminal=false
DESKTOP

"$BUILD_DIR/venv/bin/python" - "$APP_DIR/spa-reader.png" <<'PY'
import sys
from PIL import Image, ImageDraw

image = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
draw = ImageDraw.Draw(image)
draw.rounded_rectangle((28, 24, 228, 232), radius=22, fill="#263238")
draw.polygon(((66, 56), (124, 56), (154, 86), (154, 187), (124, 172), (66, 172)), fill="#f3e5c8")
draw.polygon(((154, 56), (190, 56), (190, 187), (184, 187), (154, 202)), fill="#d9c49b")
for y, end_x in ((88, 132), (110, 132), (132, 120)):
    draw.line((82, y, end_x, y), fill="#607d8b", width=8)
image.save(sys.argv[1])
PY

chmod +x "$APP_DIR/AppRun"

APPIMAGETOOL="${APPIMAGETOOL:-}"
if [[ -z "$APPIMAGETOOL" ]]; then
    APPIMAGETOOL="$BUILD_DIR/appimagetool"
    curl --fail --location --retry 3 \
        --output "$APPIMAGETOOL" \
        https://github.com/AppImage/appimagetool/releases/download/continuous/appimagetool-x86_64.AppImage
    chmod +x "$APPIMAGETOOL"
fi

mkdir -p "$OUTPUT_DIR"
ARCH=x86_64 APPIMAGE_EXTRACT_AND_RUN=1 "$APPIMAGETOOL" "$APP_DIR" "$OUTPUT_APPIMAGE"
chmod +x "$OUTPUT_APPIMAGE"
printf 'Created %s\n' "$OUTPUT_APPIMAGE"
