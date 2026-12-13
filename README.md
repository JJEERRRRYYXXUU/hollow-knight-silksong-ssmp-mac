# Jade co-op for Silksong on Mac

Use an **Apple Silicon Mac** to join a **Windows host running stock Jade v0.7.1** with **Steam Silksong 1.1.33339 (build 27278562)** on both computers.

## Mac downloads

**Save both ZIPs in Downloads.** You’ll use Terminal for setup. After that, click **Play** in Steam.

| Click to download | What to do with it |
| --- | --- |
| **[Download for Apple Silicon](https://github.com/JJEERRRRYYXXUU/hollow-knight-silksong-ssmp-mac/releases/download/v0.7.1-rc2/JadeCoop-Mac-v0.7.1-rc2.zip)** | `JadeCoop-Mac-v0.7.1-rc2.zip` is the Mac mod, already patched. **Unzip it after step 2.** |
| **[Download BepInEx for macOS](https://github.com/BepInEx/BepInEx/releases/download/v5.4.23.6/BepInEx_macos_universal_5.4.23.6.zip)** | `BepInEx_macos_universal_5.4.23.6.zip` is the mod loader. It starts Jade with Silksong. **Leave it zipped.** |

**[Start the one-time setup](#one-time-setup)** · [Download release checksums](https://github.com/JJEERRRRYYXXUU/hollow-knight-silksong-ssmp-mac/releases/download/v0.7.1-rc2/SHA256SUMS) · [Windows host instructions](#windows-host)

Skip GitHub’s **Source code (zip)** and the separate **Source** ZIP. They’re for developers and won’t install the mod.

> **Test version (v0.7.1 RC2).** We verified that the Mac reaches the multiplayer menu. A full session through this package is still unverified. Joining can overwrite co-op progress. Both players must use isolated, disposable saves.

## One-time setup

These steps are for the **Mac guest**. You need [Python 3.11 or newer for Mac](https://www.python.org/downloads/macos/), the program that runs setup and the background helper. Use the stable **macOS universal2 installer** if needed. Keep Python installed.

### 1. Protect both players’ saves

1. Close Silksong. Leave Steam signed in. Both players must [find and back up their saves](#save-folders-and-requirements) outside Steam Cloud, check that the backups open and protect all real progress.
2. In Steam’s **Library**, right-click **Hollow Knight: Silksong** and choose **Properties → General**. Record the current settings. On the Mac, **Launch Options must be blank**. If there’s anything there, stop and leave it untouched. Don’t replace a working launcher.
3. On **both** computers, wait for sync to finish. Stop on errors, pending transfers or conflicts. Turn off **Steam Cloud for Silksong only** and verify it stays off. This pauses solo Cloud backups too. Keep it off while the co-op option is installed.
4. The Mac also needs a clean game exit with Cloud already off. Check [Steam Cloud requirements](#steam-cloud-checks) and [network privacy](#network-and-privacy) before continuing.

### 2. Check the Mac ZIP

Press **⌘ Space**, type **Terminal** and press Return. Paste this whole line and press Return. It checks the ZIP against the [published checksum](https://github.com/JJEERRRRYYXXUU/hollow-knight-silksong-ssmp-mac/releases/download/v0.7.1-rc2/SHA256SUMS).

```sh
cd "$HOME/Downloads" && echo "ad63a9d8dfdb4d32f26609ec129d2ab39218b71a25b2cbe5f79dee89e6f5fdda  JadeCoop-Mac-v0.7.1-rc2.zip" | shasum -a 256 -c -
```

Continue only if you see `JadeCoop-Mac-v0.7.1-rc2.zip: OK`.

### 3. Run setup

1. In **Finder → Downloads**, double-click **JadeCoop-Mac-v0.7.1-rc2.zip**. Open the new folder and find `Setup.py`. Keep BepInEx zipped in Downloads.
2. In Terminal, type `cd` followed by a space. In Finder, go back one level (⌘ ↑). Drag the **folder containing Setup.py** into Terminal and press Return.
3. Paste the command below and press Return. Setup checks the BepInEx ZIP automatically.

```sh
python3 -I -B -S Setup.py "$HOME/Downloads/BepInEx_macos_universal_5.4.23.6.zip"
```

### 4. Connect Steam’s Play button

**Success means Terminal prints one line ending in `%command%`.** Copy and save the entire line, including the quotation marks. If you see `Setup stopped` or no line appears, [stop here](#quick-help). Leave Launch Options blank.

In **Steam → Library**, right-click **Hollow Knight: Silksong** and choose **Properties → General**. Paste the printed line into the blank **Launch Options** field. Paste only the output, never the Python command. Close and reopen Properties to verify the exact line and Cloud off.

### 5. Test the menu before joining

Click **Play → Start Multiplayer**. Back out and quit normally. **Don’t select a save, host or join on this run.** If the ordinary game opens, quit without choosing a save.

Wait for **Play** to return. [Verify the first run](#verify-the-first-run), check your solo files are unchanged and confirm Cloud is still off with no pending sync, error or conflict. Stop if any check fails.

## Windows host

Your friend uses [official Windows Jade v0.7.1](https://github.com/JadeWithinInk/SSMP/releases/tag/v0.7.1) and its **silksong-coop-mod-0.7.1.zip** on the same Steam game build. Follow the Windows release instructions. The two Mac files above are only for the guest.

The host must also back up all progress, isolate disposable saves from real saves and confirm Cloud is off with no pending sync or conflict. **A spare slot alone is insufficient.** Once both setups are verified, host a private Steam session and invite the Mac guest.

## Every time you play

1. Check Silksong Cloud is still off and both players’ saves are protected.
2. On the Mac, click **Steam → Library → Silksong → Play**, then **Start Multiplayer**. No Terminal or separate launcher window is needed.
3. Check the [direct connection setting](#network-and-privacy) before accepting your friend’s Steam invitation. Only accept from inside the menu. Never use an invite to launch a closed game. Only join a trusted host.

Quit normally and let Steam finish. Don’t host on the Mac. Hosting, an early invitation or changes to protected files or Steam settings can end the run.

## Quick help

- **Which ZIP?** [Get both Mac files](#mac-downloads). Unzip only Jade after the check. If your browser unpacked BepInEx, download the original ZIP again and keep it compressed. Don’t re-zip the folder.
- **Setup stopped?** Leave Launch Options blank. Check the exact filenames, [Python and save requirements](#save-folders-and-requirements) and [Cloud history](#steam-cloud-checks). Don’t change macOS security or edit Steam logs to force setup.
- **Back to solo?** Quit completely, then [clear only Silksong’s Launch Options](#switch-back-to-solo-or-uninstall). Keep your co-op folder.

## Verify the first run

In Finder, press **Shift + Command + G**, paste `~/Library/Application Support/JadeCoopRC2/` and press Return. Select `last-run.json` and press Space. Check that its `utc` timestamp is for the run you just finished. All these values must match.

| Look for | Expected value |
| --- | --- |
| `status` and `cpu` | `clean-exit` and `arm64` |
| `jade` and `inits` | Both `1` |
| `returncode` | `0` |
| `menu`, `guard`, `parked`, `unity_save_folder`, `steam_success`, `scratch_removed` | All `true` |
| `session` and `hosting` | Both `false` |

If the file is missing, old or shows a failed check, **stop before joining**. A missing or incorrect Launch Option can open the ordinary game. A successful run record cannot confirm Steam’s Cloud status after exit. Check Steam separately.

## Save folders and requirements

Use **Finder → Go → Go to Folder** (⇧⌘G) for Mac paths. If you haven’t used RC2 yet, its folder won’t exist. Copy the entire folders to private backup storage outside Cloud paths.

| Location | Folder |
| --- | --- |
| Mac solo saves | `~/Library/Application Support/unity.Team-Cherry.Silksong/` |
| Mac RC2 co-op data, including recovery records | `~/Library/Application Support/JadeCoopRC2/` |
| Windows host’s usual solo saves | `%USERPROFILE%\AppData\LocalLow\Team Cherry\Hollow Knight Silksong` |

Back up any other co-op profiles too. The helper installs under `~/Applications/JadeCoopRC2/` and uses `Coop/` inside the RC2 data folder. A new setup starts empty. It imports no solo or prototype progress. A reinstall can reuse the same Steam account’s intact RC2 store.

- The Mac needs a standard local home on APFS, the system `sandbox-exec` tool, native ARM64 Python 3.11+ with its standard library, the default Steam library and one identifiable local Steam profile for Silksong. Leave more than 3 GiB free on the temporary storage volume, plus room for the game copy and saved generations.
- Check **Apple menu → About This Mac** for an Apple chip. To check Python before setup, run `python3 -I -B -S -c 'import sys, os; print(sys.version.split()[0], os.uname().machine)'` in Terminal. Look for version 3.11 or newer and `arm64`.
- The installed and target Steam build must both be `27278562`. The Windows host needs unmodified Jade v0.7.1. Mac hosting, public matchmaking, Intel Macs, Rosetta, other stores and Jade v0.7.2 are unsupported.
- Run setup as your normal Mac user. Leave the regular game and Cogfly alone. Keep the extracted `Helper` folder free of extra files. Don’t edit installed files or notices. If a macOS security prompt blocks setup, stop. Never weaken macOS security.

## Steam Cloud checks

Steam can sync before the helper starts and after it exits. The helper cannot undo an earlier sync. Turning the switch off alone is insufficient.

Setup needs a synchronized local Steam cache and a record of a clean exit with Silksong Cloud disabled. If Steam checked its cache again after that exit, the check must have finished for the same account. It cannot replace that exit. Each time you click Play, the helper checks again that Cloud is off.

A new account, missing Steam history, a game update, an incomplete check or a pending sync can block setup. If the required history is missing, leave Launch Options blank. Restarting Steam alone won’t create a game exit record. If Steam cannot confirm a safe state, stop. Never edit Steam logs or settings files to force a pass. Don’t choose a Cloud conflict winner by guesswork.

## If play ends unexpectedly

Each clean exit can save a new copy of your progress. Keep backups and check free space. After a crash, a missing save slot or a failed check, your latest progress may be in recovery files. Keep the whole co-op data folder. A recovery text file may only point to temporary data. Don’t rely on it as a backup, merge saves or edit the file that selects the current save.

## Switch back to solo or uninstall

1. With both game and helper closed and Play available, clear **only Silksong's Launch Options** and verify it is blank. This restores the original entry. Keep the dedicated co-op folder for later. To uninstall, move only `~/Applications/JadeCoopRC2/` to the Trash after clearing the option. Never remove the normal game or Cogfly.
2. Keep the separate `JadeCoopRC2` Application Support folder and back it up privately. It holds the account binding, save generations, receipts and any recovery records. Removing it discards co-op progress. An interrupted installation can leave this folder behind. If incomplete, preserve it for inspection.
3. Restore the prior Cloud setting only when the game and helper have exited, the normal solo folder is verified intact, test data is outside all Cloud paths, scratch cleanup is confirmed and no sync or conflict is pending. If uncertain, leave Cloud off. Do not pick a conflict winner by guesswork.

To return to co-op while the helper is installed, first repeat the Cloud, backup and profile checks with the game closed. Restore only the exact line setup printed into a blank Launch Options field. An existing helper blocks a second setup. A helper-only uninstall followed by a fresh setup with blank options can reuse that account’s intact RC2 store. It does not reset progress.

## Network and privacy

This is an online mod. These disclosures come from source review. Cloud off controls save sync only.

- The helper reads local Steam settings and history and binds the profile to your account. The game initializes Steam and its relay. Even before a private invite, Jade can contact `mms.ssmp.gg/health` over HTTPS to check protocol compatibility. The service can see your IP and request metadata. No switch was found for this check. Other matchmaking menus may use HTTPS, WebSockets and UDP discovery.
- **Automatically try direct UDP** defaults to on. The mod may contact Cloudflare STUN and disclose your public address to peers. For Jade’s Steam relay path, turn that option off on the Steam connection panel before accepting an invite each launch. This does not disable the matchmaking check or guarantee anonymity.
- A host can receive your player name, a persistent mod authentication key and addon information. Peers can receive a derived identifier. Participants exchange gameplay, chat and shared progress. Only join people you trust. Keep settings, logs, receipts and backups private.
- The optional upstream GitHub report dialog includes diagnostics by default. Opening a draft can send versions, scene and connection details to GitHub before posting. Turn off attached diagnostics before opening or skip it entirely. Avoid exporting diagnostics into the working profile, which can block save commits. For Mac issues, share only a redacted description with the Mac maintainer.

## What has been tested

The original RC2 runtime passed one real Steam Play launch into native ARM64 Jade, Steam initialization, the multiplayer menu, normal exit, uninstall and rollback. No co-op session or game progress was created in that check. An earlier supervised Mac guest used the same DLL with a Windows host. The Mac showed shared combat, and the guest reported progress resumed after reconnecting. That session exposed an earlier launcher log limit. The reader fix was tested offline. Paired gameplay and progress retention through this package, exact Windows health and phase agreement, and sustained reliability are still unverified.

RC2 also passed 28 offline checks. Its revised Steam history check accepts a completed same-account cache evaluation after an explicitly disabled, clean exit. An unknown, conflicting or active Cloud state still stops setup or launch. This GitHub repack preserves all nine executable and script files byte for byte. It updates documentation, notices and manifests. The repack was checked offline without launching the game. See [exact file identities](BINARIES.md).

## Source and build details

**For developers only.** [Download the matching source ZIP](https://github.com/JJEERRRRYYXXUU/hollow-knight-silksong-ssmp-mac/releases/download/v0.7.1-rc2/JadeCoop-Mac-v0.7.1-rc2-Source.zip) or read the [build and verification guide](SOURCE-STATUS.md). For the packaged files, use the [release checksums](https://github.com/JJEERRRRYYXXUU/hollow-knight-silksong-ssmp-mac/releases/download/v0.7.1-rc2/SHA256SUMS). The repository’s own `SHA256SUMS` describes the original tagged source files. This player guide has changed since the tag.

The Mac plugin skips one Windows recovery call at startup. Combat, shared-save behavior, version checks and the network protocol are unchanged. The background helper stages a temporary game copy and a separate co-op profile on each run.

## Credits and licenses

- [Extremelyd1](https://github.com/Extremelyd1/SSMP) wrote the original SSMP, copyright 2026 Extremelyd1. [Candy-649](https://github.com/Candy-649/SSMP) / [Faustine649](https://www.nexusmods.com/hollowknightsilksong/mods/1368) developed the shared-save fork. [JadeWithinInk](https://www.nexusmods.com/hollowknightsilksong/mods/1482?tab=description) maintains the [v0.7.1 base used here](https://github.com/JadeWithinInk/SSMP/tree/24d6ac392aa131c56204f951ce37648451d46326).
- Modified SSMP is [LGPL-2.1-or-later](https://github.com/JadeWithinInk/SSMP/blob/24d6ac392aa131c56204f951ce37648451d46326/LICENSE). See the matching Mac source download and bundled change and license notices for the December 12, 2026 edit. Component terms apply separately, including [Bouncy Castle 2.7.0](https://www.nuget.org/packages/BouncyCastle.Cryptography/2.7.0) by the Legion of the Bouncy Castle.
- Legacy interface and data files trace to [Extremelyd1’s HKMP](https://github.com/Extremelyd1/HKMP), copyright 2023 Extremelyd1. The [SSMP resource history](https://github.com/JadeWithinInk/SSMP/tree/24d6ac392aa131c56204f951ce37648451d46326/SSMP/Resource) also credits Liparakis for registry work. Generated plugin metadata uses [AutoPlugin 2.1.0](https://www.nuget.org/packages/Hamunii.BepInEx.AutoPlugin/2.1.0) by Hamunii and BepInEx and [Roslyn](https://github.com/dotnet/roslyn) by the .NET Foundation and contributors.
- Thanks to [BepInEx](https://github.com/BepInEx/BepInEx) and [UnityDoorstop](https://github.com/NeighTools/UnityDoorstop) for the external loader. Silksong is by Team Cherry. Steam is by Valve. No endorsement is implied.
- OpenAI Codex generated the Mac compatibility changes, setup and launch tools, documentation and listing under human direction. The upstream projects remain credited to their authors.

The [original Mac tools](Licenses/MAC-TOOLS.md) use LGPL-2.1-or-later. [Component notices](Licenses/INDEX.md) and the [dated change record](Licenses/SSMP-CHANGES.md) apply separately. In the matching source ZIP, see `SOURCE-STATUS.md`, `RESOURCE-ORIGINS.csv` and `DEPENDENCIES.csv` for the reproduction procedure, asset history and dependency hashes. Never post receipts, full logs, settings, game files or saves.
