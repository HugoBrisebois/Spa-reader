# Spa-reader

A custom modern e-reader notes and reading-status tracker for Kindles and Kobos.

## Run from source

Install Python 3, Tkinter, and the dependencies in a virtual environment, then run:

```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python3 src/main.py
```

The database is stored in `$XDG_DATA_HOME/spa-reader/books.db`, or
`~/.local/share/spa-reader/books.db` when `XDG_DATA_HOME` is not set. A compatible
legacy `books.db` in the current directory or beside the source is copied on
first launch; the original file is left unchanged.

## Build an AppImage

Build on x86_64 Linux with Python 3, Tkinter, `python3-venv`, `curl`, and
`mksquashfs` installed. Ubuntu 22.04 is the supported build baseline:

```bash
sudo apt install python3 python3-tk python3-venv curl squashfs-tools
./scripts/build-appimage.sh
```

The build downloads the AppImage tooling and writes
`dist/Spa-Reader-x86_64.AppImage`. The AppImage keeps its database in the
user-data directory described above, not inside the read-only AppImage.

Run it with:

```bash
./dist/Spa-Reader-x86_64.AppImage
```
