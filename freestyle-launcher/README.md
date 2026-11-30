# Freestyle FlyAudio launcher package (experimental, untested on a car)

Own scripts + build script for the Windows CE FlyAudio "Map Update" method
(upstream: https://github.com/typlo-gh/Ford-WINCE-Autokit, pinned in `build.sh`).
Only works if your head unit is the **Windows CE** type. Unverified for the BS6 Freestyle.

## What I need from you (in this order)
1. Photo of the whole head unit screen at the home page (shows screen size and look).
2. Photo of Settings > General (is there **Map Update** and **Map Path**? yes/no).
3. Photo of Settings > About / version / system info, if any exists.
4. Photo of the current **Map Path** value. Do not change it yet.
5. Name of the navigation app (MapmyIndia or other) and the car's build month/year (door sticker).
6. Which dongle you have or plan to buy (Carlinkit CPC200-CCPM or CCPA; check the label).
7. Does the car's USB port work with a pen drive today? yes/no.
8. Only after I confirm: run the recon step below and send a photo of each message.

## What is ours vs. upstream
- Ours: `scripts/*.mscr` (launcher, file-manager launcher, read-only recon), `build.sh`.
- Upstream, fetched at build time, not stored here: AutoKit (Carlinkit), MortScript, NaviMaps, and Total Commander only with `WITH_TC=1`.
  They are closed-source binaries from a small third-party repo; they run with full rights on your unit and I have not audited them.

## Steps
1. `./build.sh` (add `WITH_TC=1` only if you want the optional file manager), then copy the contents of `dist/usb/` to the root of a FAT32 stick.
2. **Before changing anything**, write down (photo) the current Settings > General > Map Path. That is your rollback.
3. Check Settings > General has Map Update and Map Path. If not, stop: wrong variant.
4. Run Map Update (engine on). Do not switch off or pull the stick mid-copy.
5. Map Path -> `\SDMEM\LaunchRecon\Arthur.exe` and open navigation. It only shows messages and changes nothing. Send me what it says.
6. If good: Map Path -> `\SDMEM\LaunchAutoKit\Arthur.exe`, plug in the Carlinkit CPC200-CCPM/CCPA dongle.
   Vendor note in AutoKit/Readme.txt: switch the head unit to a mute source (unpaired Bluetooth or AUX) before launching.
7. Rollback: set Map Path back to the value from step 2.

## Known limits
- The `.mscr` scripts are unrun: MortScript syntax is unchecked against the manual. If recon shows errors, send me the text.
- Steering controls, microphone, reverse camera, audio routing: unknown until tested.
- Upstream says a failed copy may need the dashboard unit opened to recover.
