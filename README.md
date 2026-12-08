# Spa-reader

The custom modern ereader note and reading status tracker for kindles and kobos

## why build this

I wanted to build this project so that i could track what i was reading and make the transition from tracking kindle metadata to tracking kobo metadata.

## Current features

- Kindle My Clippings.txt file parsing
- Book cover loading and displaying
- Database management and logging
- Maybe more not sure

#### Updates that have been made

- Auto handling of the `My Clippings.txt` kindle file
- Auto scaling
- Fullscreen support
- Make the program handle creating the database

## future features

- [x] Auto handle Kindle My Clippings.txt for parsing
- [x] Auto scaling of the app
- [ ] Kobo database injestion
- [x] Add fullscreen
- [ ] Make it so that it can be hosted in docker or run directly on device
- [x] Make the program make the database file

## How to run

Go to
`https://github.com/HugoBrisebois/Spa-reader/releases/tag/v0.1.1`
and download the binary, built on x86_64 most likely built for it too.
After downloading, move the file to the place you want to run it from, the rest is handled by the app and you just have to run the app to test it out your self just make sure you have a My Clippings.txt file, I am not providing one for testing pruposes because they all contain personal information not worth putting out into the world and is unique to every reader.
To run this binary make sure it is a runable file first
`chmod +x spa-reader`
Then after it should be ok to run!

## To build it yourself (if you want to give your own spin to it)

##### Make sure these dependencies are installed (normally are but never know)

###### Debian based

```bash
sudo apt update && sudo apt upgrade -y
sudo apt install python3 git curl -y
```

Now the dependencies to make this project take its first steps is ready

##### Red hat based (fedora, etc.)

```sudo dnf upgrade -y
sudo dnf install python3 git curl -y
```

##### Arch based Distros

```bash
sudo pacman -Syu
sudo pacman -S python3 git curl -y
```

##### Clone the git repo

`git clone https://github.com/HugoBrisebois/Spa-reader.git && cd Spa-reader`

#### Make sure the requirements for this project are met:

Depending on your distro(linux) as this is meant to run on linux

##### debian/ubuntu/raspbian(raspberry pi os)

```bash
sudo apt install python3 python3-requests python3-nuitka python3-pillow -y
```

##### Fedora/Red hat linux

```bash
sudo dnf install python3-requests python3-nuitka python3-pillow -y
```

###### Arch based Distros

```bash
sudo pacman -S python3-requests python3-nuitka python3-pillow -y
```

#### Then to build right now at this moment the command is:

```bash
    python3 -m nuitka \
  --standalone \
  --onefile \
  --enable-plugin=tk-inter \
  --include-module=UI \
  --include-module=books \
  --include-module=kindle \
  --include-module=sqlite \
  --output-dir=dist \
  --output-filename=spa-reader \
  src/main.py
```

## Build an AppImage

The AppImage build targets x86_64 Linux and is tested on Ubuntu 22.04. Install
Python 3, Tkinter, `python3-venv`, `curl`, and `squashfs-tools`, then run:

```bash
sudo apt install python3 python3-tk python3-venv curl squashfs-tools
./scripts/build-appimage.sh
```

The build writes `dist/Spa-Reader-x86_64.AppImage`. Run it with:

```bash
./dist/Spa-Reader-x86_64.AppImage
```

The application database, cover cache, and clipping dropzone are stored under
`$XDG_DATA_HOME/spa-reader` (or `~/.local/share/spa-reader` when
`XDG_DATA_HOME` is unset). Existing compatible databases in the prior working
directory locations are copied on first launch; the originals are preserved.
