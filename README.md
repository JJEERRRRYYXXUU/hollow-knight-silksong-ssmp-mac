# Jade SSMP Shared Save Co-op · Apple Silicon guest

**Unofficial prerelease · v0.7.1 RC2**

[Download the Mac ZIP, source and SHA-256 checksums](https://github.com/JJEERRRRYYXXUU/jade-ssmp-mac/releases/tag/v0.7.1-rc2). Use `JadeCoop-Mac-v0.7.1-rc2.zip` for setup. The Windows host needs the matching upstream release. Keep the source ZIP separate.

This unofficial port lets an Apple Silicon Mac use the Jade shared-save mod as a Steam guest. Your friend hosts on Windows with the [official unmodified Jade v0.7.1](https://github.com/JadeWithinInk/SSMP/releases/tag/v0.7.1). Both need Steam Silksong **1.1.33339, build and target 27278562**. Other Jade versions, including v0.7.2, are outside this build. No Mac hosting, public matchmaking support, Intel, Rosetta or other stores.

The Mac download includes the patched plugin. It skips one Windows recovery call during startup. Combat, shared saves, version checks and the network protocol are unchanged. A background helper stages a temporary game copy and a separate co-op profile on each run. No Windows download on Mac, manual DLL patch, mod manager or recurring Terminal command.

## What has been tested

The original RC2 runtime passed one real Steam Play launch into native ARM64 Jade, Steam initialization, the multiplayer menu, normal exit, uninstall and rollback. No co-op session or game progress was created in that check. An earlier supervised Mac guest used the same DLL with a Windows host. The Mac showed shared combat, and the guest reported progress resumed after reconnecting. That session exposed an earlier launcher log limit. The reader fix was tested offline. Paired gameplay and progress retention through this package, exact Windows health and phase agreement, and sustained reliability are still unverified.

RC2 also passed 28 offline checks. Its revised Steam history check accepts a completed same-account cache evaluation after an explicitly disabled, clean exit. An unknown, conflicting or active Cloud state still stops setup or launch. This GitHub repack preserves all nine executable and script files byte for byte. It updates documentation, notices and manifests. The repack was checked offline without launching the game. See [exact file identities](BINARIES.md).

## Before setup

- Use Apple Silicon running native macOS with a standard local user home, APFS, native Python 3.11 or newer with the standard library, and the system sandbox-exec tool. Keep that Python installation available after setup. Leave room for a temporary game copy and saved generations. The helper requires more than 3 GiB free on the scratch volume.
- Use the Steam version of Silksong **1.1.33339**, build and target build **27278562**, in the default Steam library. Use one unambiguous local Steam profile for this title. A separate Windows host needs the [stock Jade v0.7.1 release](https://github.com/JadeWithinInk/SSMP/releases/tag/v0.7.1) on the same game build. Jade v0.7.2, Intel Macs, Rosetta and other storefronts are outside this candidate.
- This assumes a previously used Steam installation, a synchronized local cache and a completed, clean previous exit with per-game Cloud disabled. After a client restart, RC2 also checks any subsequent cache initialization and evaluation for successful completion and the same Steam user. An evaluation alone cannot replace the previous disabled exit. The current Play click must provide a fresh disabled launch scan. A new account, rotated history, unresolved Cloud state or an updated game may block setup. Never edit Steam metadata or logs to make a check pass.
- Close Silksong and leave Steam signed in. Back up the entire solo folder `~/Library/Application Support/unity.Team-Cherry.Silksong/` and any existing co-op profile to private storage outside Steam Cloud. Check that the backups are readable. Use disposable progress for testing. On a PC the usual solo folder is under `%USERPROFILE%\AppData\LocalLow\Team Cherry\Hollow Knight Silksong`. The host must independently protect all real saves and isolate the disposable profile. A free slot alone cannot isolate shared data.
- Confirm the Library shows no pending transfer, error or conflict. In **Silksong → Properties → General**, record the existing options and Cloud switch. This candidate requires blank Launch Options. Leave existing options untouched if occupied. Turn off Steam Cloud for this game only before setup and verify it remains off. Keep it off while the option is installed. This also pauses solo Cloud backups. Both players need verified protection before joining. Steam can sync before the helper starts and after it exits. The helper cannot reverse an earlier sync.

## Network and privacy

This is an online mod. These disclosures come from source review. Cloud off controls save sync only.

- The helper reads local Steam settings and history and binds the profile to your account. The game initializes Steam and its relay. Even before a private invite, Jade can contact `mms.ssmp.gg/health` over HTTPS to check protocol compatibility. The service can see your IP and request metadata. No switch was found for this check. Other matchmaking menus may use HTTPS, WebSockets and UDP discovery.
- **Automatically try direct UDP** defaults to on. The mod may contact Cloudflare STUN and disclose your public address to peers. For Jade’s Steam relay path, turn that option off on the Steam connection panel before accepting an invite each launch. This does not disable the matchmaking check or guarantee anonymity.
- A host can receive your player name, a persistent mod authentication key and addon information. Peers can receive a derived identifier. Participants exchange gameplay, chat and shared progress. Only join people you trust. Keep settings, logs, receipts and backups private.
- The optional upstream GitHub report dialog includes diagnostics by default. Opening a draft can send versions, scene and connection details to GitHub before posting. Turn off attached diagnostics before opening or skip it entirely. Avoid exporting diagnostics into the working profile, which can block save commits. For Mac issues, share only a redacted description with the Mac maintainer.

## Install once

1. Manually download the Mac binary ZIP, verify its SHA-256 against `SHA256SUMS` on the release page with `shasum -a 256 JadeCoop-Mac-v0.7.1-rc2.zip`, then extract it into a new local folder. The separate source download is for review. From [BepInEx 5.4.23.6](https://github.com/BepInEx/BepInEx/releases/tag/v5.4.23.6), save **BepInEx_macos_universal_5.4.23.6.zip** in Downloads. Leave it zipped. Do not put files in the game or Cogfly.
2. In Terminal, type `cd` and a space, drag in the extracted folder containing Setup.py and press Return. Run this once as your normal user.

   `python3 -I -B -S Setup.py "$HOME/Downloads/BepInEx_macos_universal_5.4.23.6.zip"`

3. Only if setup succeeds, paste its printed line into **Silksong → Properties → General → Launch Options**. Include the quotes and `%command%`. Reopen Properties to verify the line and Cloud off. The helper installs under `~/Applications/JadeCoopRC2/`. New co-op data lives under `~/Library/Application Support/JadeCoopRC2/Coop/`. Fresh setup starts empty. No solo or prototype progress is imported. An intact RC2 store for this account is reused after a helper-only uninstall. Keep the extracted Helper directory free of extra files and never edit the installed helper or notices.
4. Click **Play** in the Steam Library, check **Start Multiplayer**, back out and quit normally. Once Play returns, verify a fresh `~/Library/Application Support/JadeCoopRC2/last-run.json` shows `status=clean-exit`, `cpu=arm64`, `jade=1`, `inits=1`, `returncode=0`, true for `menu`, `guard`, `parked`, `unity_save_folder`, `steam_success` and `scratch_removed`, and false for `session` and `hosting`. Check the solo folder stayed intact and no Cloud error appeared. If the ordinary game opens, quit without selecting a save. A missing or mistyped option can bypass the helper.

Keep the exact setup line for subsequent use. The first startup check is menu-only. No invite, host action or save selection is needed. A successful receipt is only one check. Verify Steam’s Cloud status separately after exit. If setup stops, leave the regular install alone. Never change security settings to force a launch.

## Everyday use after qualification

After both players verify their setup, use Steam **Play** and open **Start Multiplayer** before accepting a trusted Windows host’s private invitation. Avoid invites that launch a closed game. Read the direct connection setting above first. Hosting, an early invitation, changes to protected files or Steam settings can end a run. Do not attempt to host.

Quit normally and let Steam finish. A clean exit can commit changes to a new save generation. Retain backups and check free space. A crash, missing prior slot or failed safety check can leave recovery files and prevent progress from becoming current. If startup stops, inspect the latest receipt if available. A stale receipt cannot confirm this run. A recovery text file may point to temporary data. It is not a backup. Do not merge saves or edit the profile pointer.

No Terminal or separate launcher window is needed for daily Play. Steam, the helper and the configured Python interpreter are still required. Do not edit the installed Markdown files or add files under Helper, including Finder metadata. The launcher checks the installation each time.

## Switch back to solo or uninstall

1. With both game and helper closed and Play available, clear **only Silksong's Launch Options** and verify it is blank. This restores the original entry. Keep the dedicated co-op folder for later. To uninstall, move only `~/Applications/JadeCoopRC2/` to the Trash after clearing the option. Never remove the normal game or Cogfly.
2. Keep the separate `JadeCoopRC2` Application Support folder and back it up privately. It holds the account binding, save generations, receipts and any recovery records. Removing it discards co-op progress. An interrupted installation can leave this folder behind. If incomplete, preserve it for inspection.
3. Restore the prior Cloud setting only when the game and helper have exited, the normal solo folder is verified intact, test data is outside all Cloud paths, scratch cleanup is confirmed and no sync or conflict is pending. If uncertain, leave Cloud off. Do not pick a conflict winner by guesswork.

To return to co-op while the helper is installed, first repeat the Cloud, backup and profile checks with the game closed. Restore only the exact line setup printed into a blank Launch Options field. An existing helper blocks a second setup. A helper-only uninstall followed by a fresh setup with blank options can reuse that account’s intact RC2 store. It does not reset progress.

## Credits and licenses

- [Extremelyd1](https://github.com/Extremelyd1/SSMP) wrote the original SSMP, copyright 2026 Extremelyd1. [Candy-649](https://github.com/Candy-649/SSMP) / [Faustine649](https://www.nexusmods.com/hollowknightsilksong/mods/1368) developed the shared-save fork. [JadeWithinInk](https://www.nexusmods.com/hollowknightsilksong/mods/1482?tab=description) maintains the [v0.7.1 base used here](https://github.com/JadeWithinInk/SSMP/tree/24d6ac392aa131c56204f951ce37648451d46326).
- Modified SSMP is [LGPL-2.1-or-later](https://github.com/JadeWithinInk/SSMP/blob/24d6ac392aa131c56204f951ce37648451d46326/LICENSE). See the matching Mac source download and bundled change and license notices for the December 12, 2026 edit. Component terms apply separately, including [Bouncy Castle 2.7.0](https://www.nuget.org/packages/BouncyCastle.Cryptography/2.7.0) by the Legion of the Bouncy Castle.
- Legacy interface and data files trace to [Extremelyd1’s HKMP](https://github.com/Extremelyd1/HKMP), copyright 2023 Extremelyd1. The [SSMP resource history](https://github.com/JadeWithinInk/SSMP/tree/24d6ac392aa131c56204f951ce37648451d46326/SSMP/Resource) also credits Liparakis for registry work. Generated plugin metadata uses [AutoPlugin 2.1.0](https://www.nuget.org/packages/Hamunii.BepInEx.AutoPlugin/2.1.0) by Hamunii and BepInEx and [Roslyn](https://github.com/dotnet/roslyn) by the .NET Foundation and contributors.
- Thanks to [BepInEx](https://github.com/BepInEx/BepInEx) and [UnityDoorstop](https://github.com/NeighTools/UnityDoorstop) for the external loader. Silksong is by Team Cherry. Steam is by Valve. No endorsement is implied.
- OpenAI Codex generated the Mac compatibility changes, setup and launch tools, documentation and listing under human direction. The upstream projects remain credited to their authors.

The [original Mac tools](Licenses/MAC-TOOLS.md) use LGPL-2.1-or-later. [Component notices](Licenses/INDEX.md) and the [dated change record](Licenses/SSMP-CHANGES.md) apply separately. In the matching source ZIP, see `SOURCE-STATUS.md`, `RESOURCE-ORIGINS.csv` and `DEPENDENCIES.csv` for the reproduction procedure, asset history and dependency hashes. Never post receipts, full logs, settings, game files or saves.
