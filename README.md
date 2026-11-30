# Spa-reader

the custom modern ereader note and reading status tracker for kindles and kobos

## why build this

i wanted to build this project so that i could track what i was reading and make the transition from tracking kindle metadata to tracking kobo metadata.

## Current features

- Kindle My Clippings.txt file parsing
- book cover loading and displaying
- database management and logging
- maybe more not sure

#### updates that have been made

- auto handling of the `My Clippings.txt` kindle file
- auto scaling
- fullscreen support
- make the program handle creating the database

## future features

- [x] auto handle Kindle My Clippings.txt for parsing
- [x] auto scaling of the app
- [ ] kobo database injestion
- [x] add fullscreen
- [ ] make it so that it can be hosted in docker or run directly on device
- [x] make the program make the database file

## how to run

go to https://github.com/HugoBrisebois/Spa-reader/releases/tag/v0.1.1
and download the binary, built on x86_64 most likely built for it too.
after downloading, move the file to the place you want to run it from,the rest is handled by the program and you just have to run the app to test it out your self just make sure you have a My Clippings.txt file, i am not providing one for testing pruposes because they all contain personal information not worth putting out into the world and is unique to every reader.

## to build it yourself (if you want to give your own spin to it)

###### clone the git repo

`git clone https://github.com/HugoBrisebois/Spa-reader.git && cd Spa-reader`

##### make sure the requirements for this project are met:

depending on your distro(linux) as this is meant to run on linux
the commands for debian/ubuntu/raspbian(raspberry pi os)
`sudo apt install python3-requests python3-nuitka python3-pillow`

as this is the most videly used i will only provide this to build

##### then to build rigth now at this moment the command is:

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
