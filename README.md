<p align="center"><img src="docs/icon.png" width="128" alt="DesktopNames icon"></p>

<h1 align="center">DesktopNames</h1>

<p align="center">Name your Mac desktops (Spaces) the way you can on Windows — and see those names in Mission Control instead of "Desktop 1, Desktop 2…".</p>

---

macOS has never let you rename Spaces. Mission Control always shows *Desktop 1 … Desktop 12*, which is useless once you have more than a few. DesktopNames fixes that **without disabling System Integrity Protection** and without patching the Dock.

## Features

- **Names in Mission Control.** Your names are drawn right over the "Desktop N" labels in the Spaces bar and follow it as it animates. The current desktop is highlighted.
- **Wallpaper label backgrounds (optional).** Give each desktop's label its own image, like that desktop's wallpaper, via *Set Label Image for Current Desktop…*. The current desktop gets a thick white outline.
- **A default for new desktops.** Any desktop you haven't named can get a default name and image, so every desktop you add with **+** becomes another "Work" area: `defaults write local.desktopnames defaultName Work`.
- **Menu bar label.** Shows the name of the desktop you're on (shortened so it doesn't get pushed behind the notch). Hover for the full name.
- **Rename from anywhere.** Click the menu bar item, or open the app from Spotlight to pop the menu up at your cursor (handy when the menu bar is crowded).
- **Names stick to the desktop, not the number.** Reorder desktops in Mission Control and the names move with them.
- **Multiple displays** supported.
- **Fixes itself.** Each time Mission Control opens, it checks that the names are actually on screen and rebuilds them if macOS stopped drawing them. If the app crashes or hangs, it restarts automatically.
- Tiny: one Swift file, no dependencies.

## Pair it with matching wallpapers

Give each desktop its own color and label so you know where you are even before Mission Control opens:

<p align="center"><img src="docs/wallpapers.png" alt="Ten numbered desktop wallpapers: Virtual Meetings, Safari, Mail, Calendar, Chat, AI, Word, Excel, Unassigned, Chrome"></p>

Full-size versions (3456×2234) are in [`wallpapers/`](wallpapers), plus an unnumbered `Work.png` for any extra desktops. Set each one in **System Settings → Wallpaper** while you're on that desktop.

## How it works

1. Reads the list of Spaces (and their stable UUIDs) through the read-only `CGSCopyManagedDisplaySpaces` call.
2. Uses the Accessibility API to watch the Dock for Mission Control's `mc.spaces.list` and read where each "Desktop N" button sits.
3. Draws borderless, click-through panels at the shielding window level over those labels.
4. Keeps itself healthy: it reconnects to the Dock when its connection goes stale, confirms the labels are really drawn, and a watchdog exits on a hang so the launch agent restarts it.

macOS 26 (Tahoe) reports the collapsed Spaces bar labels above the top of the screen (y < 0) while drawing them 8 pt below the top of the screen (plus the notch height on a MacBook); DesktopNames corrects for that.

## Install

Requires macOS 13+ and the Xcode command-line tools.

```bash
git clone https://github.com/R10ForTheWin/DesktopNames.git
cd DesktopNames
./build.sh            # builds, installs to ~/Applications/DesktopNames.app, and starts it
```

Then grant **System Settings → Privacy & Security → Accessibility → DesktopNames**. That's needed to read Mission Control's layout.

`build.sh` also installs a launch agent, so the app starts at login and comes back if it crashes or hangs. Choosing **Quit** from its menu keeps it quit until your next login.

> **Keeping the permission across rebuilds:** macOS ties the Accessibility permission to the app's signature. If your keychain has a code-signing certificate named `DesktopNames Local Signing` (create one in Keychain Access → Certificate Assistant → Create a Certificate, type *Code Signing*), `build.sh` signs with it and the permission survives rebuilds. Otherwise the build is ad-hoc signed and you'll need to turn the permission back on after each build.

## Troubleshooting

- **Menu bar item missing?** Check *System Settings → Menu Bar → Allow in the Menu Bar*, and make room — on notched MacBooks, items that don't fit hide behind the notch. You can always open the app from Spotlight to get its menu.
- **Names not showing in Mission Control?** Choose **Show Log** from the menu. The log at `~/Library/Logs/DesktopNames.log` records what the app found in Mission Control and any repairs it made (look for "not drawn" or "reconnecting").
- **App not running?** `launchctl kickstart -k gui/$(id -u)/local.desktopnames` restarts it.

## License

MIT
