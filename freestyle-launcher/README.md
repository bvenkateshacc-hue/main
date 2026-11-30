# Freestyle FlyAudio launcher package (experimental, untested on a car)

Own scripts + build script for the Windows CE FlyAudio "Map Update" method
(upstream: https://github.com/typlo-gh/Ford-WINCE-Autokit, pinned in `build.sh`).
Only works if your head unit is the **Windows CE** type. Unverified for the BS6 Freestyle.

## What is ours vs. upstream
- Ours: `scripts/*.mscr` (launcher, file-manager launcher, read-only recon), `build.sh`.
- Upstream, fetched at build time, not stored here: AutoKit (Carlinkit), MortScript, Total Commander, NaviMaps.
  They are closed-source binaries from a small third-party repo; they run with full rights on your unit and I have not audited them.

## Steps
1. `./build.sh`, then copy the contents of `dist/usb/` to the root of a FAT32 stick.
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
