# AR-5RM BANDForge

A merge of Pyrodrifter's AR-5RM Radio Mod and jakegarrett13-afk's UV-5RM Radio Mod that adds custom **bands** to all 30 AR-5RM screen designs in BaoForge. I also ran into trouble with the startup animation after coming from Beowulf, so I added buttons that save and clear that part of the radio's memory. All with the help of Claude AI.

I have been testing this with my `5RHNRF` v0.22 and all seems to behave nicely. I've already done a couple of QSOs with my club on it.

**CSV power levels:** write a wattage, not a word. Anything that isn't a number, including a blank, becomes **mid** power.

| Power | Write |
|---|---|
| Low | `1.0W` |
| Mid | `5.0W` |
| High | `8.0W` |

**Browser:** use Chrome or Edge. Firefox can't reach the programming cable.

## Details

**Custom channel bands for the Baofeng AR-5RM (NRF board).** This is an unofficial fork of
[Pyrodrifter's AR-5RM Radio Mod](https://github.com/Pyrodrifter/AR-5RM-Radio-Mod) v0.4.0 and
[BaoForge](https://github.com/Pyrodrifter/Radio-Mod-CPS) 0.4.1, with the band feature from
[jakegarrett13-afk's UV-5RM Radio Mod](https://github.com/jakegarrett13-afk/UV-5RM-Radio-Mod).

All the good work is theirs. This project puts the two together.


## What's different

- **Custom bands:** up to 16, with your own names. A channel can be in several. Press **BAND** on the radio to pick one, or hold **MENU** on a band to pick it and start scanning.
- **All 30 screen designs** built with bands, already inside the programmer under **Firmware > Looks**.
- **Help for "the animation area isn't blank":** save a copy and erase that area, under **Appearance > Startup animation**.
- **No self-update** in the programmer, so it isn't replaced by a version without bands.

## How well tested is it?

Please read this before flashing.

| | Status |
|---|---|
| AR-5RM, Comic design | Flashed on a real radio. Bands from a CSV show up |
| Startup picture and animation | Work on a real AR-5RM |
| Save and erase buttons for the animation area | Rebuilt for this release, tested on a simulated radio only |
| The other 29 designs | Built from the same code, **not tried on a radio** |
| YP07 | **Never run on a real radio** |
| Transmit | Used for a couple of QSOs on a `5RHNRF` v0.22. Frequency, power and tones **not measured** |

The radio driver and transmit code were not edited, but these are new builds made with a newer Rust compiler (1.100.1) than the original project uses (1.99.1).

**Flash at your own risk. No warranty.** You are responsible for what you transmit. Most frequencies need a license.

## Install

1. **Check your radio.** Turn it off, then hold **8** while turning it on.

   | The screen says | Use |
   |---|---|
   | `5RHNRF` on an AR-5RM | **AR-5RM** |
   | `5RHNRFB-YP07` | **AR-5RM YP07 (test)** |
   | Anything else | **Do not flash** |

2. **Back up.** Save your channels as a CSV, and keep the firmware file that works for you now.
3. Download [`BaoForge-with-bands.html`](BaoForge-with-bands.html) (use the download button, not "view") and open it in **Chrome** or **Edge**. You need a programming cable.
4. Go to **Firmware**, choose your radio, pick a design under **Looks** and follow step 3 on that page. To enter flash mode, hold both small side buttons while turning the radio on.
5. Turn the radio on normally and test receive first. Then transmit on Low into a dummy load.

The `.BF` files are also in [`firmware/`](firmware) if you prefer **Open a file**.

## Set up bands

In the programmer: **Channels > Read radio > Bands**, create your bands, tick each channel into them, then **Write to radio**.

From a CSV: add a `Bands` column with names separated by `|`, for example `Local|Weather`. A `BandList` column on the first channel row can set the order and short names: `Local=LOCAL|Weather=WX`. Names are up to 16 characters and short names up to 5.

Keep your CSV. The original BaoForge doesn't know about these bands.

## Build it yourself

The source is in [`source/`](source), and [`bands.patch`](bands.patch) shows the firmware changes against upstream commit `0857abe`.

```bash
rustup toolchain install 1.99.1 --target thumbv7em-none-eabi
bash build-bands.sh
```

The released files were built with Rust 1.100.1, so your checksums will differ. The upstream emulator stubs haven't been updated for the band changes. The programmer is a single readable HTML file; `source/patch_baoforge.py` records the edits made to it.

## Credits

- **[jakegarrett13-afk](https://github.com/jakegarrett13-afk)**: the UV-5RM Radio Mod that the AR-5RM firmware grew from, and the custom bands used here.
- **[Pyrodrifter](https://github.com/Pyrodrifter)**: the AR-5RM Radio Mod, its 30 designs and apps, and BaoForge.
- **[sophiel-meow](https://github.com/sophiel-meow)**: bf-5rh-firmware-open, the firmware base.
- Everyone else credited by the projects above, including bryceroyal (Yetifeng5RM).

The merge was done with help from Claude, an AI model made by Anthropic.

Please report problems with this fork **here**, not to the original authors.

## License

GPL-3.0, the same as the projects it's built on. See [LICENSE](LICENSE). Bundled third-party parts keep their own licenses. Modified 31 December 2026.
