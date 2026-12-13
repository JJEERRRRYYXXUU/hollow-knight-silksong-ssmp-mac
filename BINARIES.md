# File and dependency inventory · 13 December 2026

The runtime ZIP contains three managed assemblies. SHA-256 identities below apply to exact bytes. The source companion contains their applicable build records and the Mac helper scripts. No managed assembly is supplied by the source ZIP.

| Runtime file | Origin and change | SHA-256 and disposition |
| --- | --- | --- |
| Plugins/Jade/SSMP.dll | [Jade v0.7.1](https://github.com/JadeWithinInk/SSMP/releases/tag/v0.7.1), commit 24d6ac392aa131c56204f951ce37648451d46326. Five-byte Windows recovery call in Awake replaced with no-ops on 12 December. No gameplay or protocol edits. | `8592502bd3eb43883f7c89f3c45089f257a42b4277b37d5a34ee2f2c9aa3e776`. LGPL-2.1-or-later. Official-to-Mac patch reproduced exactly. |
| Plugins/Jade/BouncyCastle.Cryptography.dll | Unchanged required companion from the same pinned release, 2.7.0+4007498b13. See [component notices](Licenses/BC-ACKNOWLEDGEMENTS.md). | `d61c1f2ba929a230a58e101ccd850e21f2675fa6b9814ec279633e8a089c3495`. NuGet and release bytes match. Retain all component notices. |
| Helper/Guard.dll | Original Mac startup check from the earlier isolated test. Checks working directory, public application ID and redirected home before the plugin runs. The source companion supplies Mac/Guard.cs and Mac/build-guard.sh with deterministic build instructions. | `7d0bf1415cc67c8dcc0ba43368b2d2504c0fc7d026371e44f3bec1ce4bc04759`. Two exact guard rebuilds passed. [LGPL-2.1-or-later](Licenses/MAC-TOOLS.md). |

[Stock assembly and release hashes](Licenses/SSMP-CHANGES.md) identify the exact input. [RESOURCES.csv](RESOURCES.csv) accounts for each managed SSMP resource, its upstream path, source and assembly hashes and attribution status. The 22 PNGs and 8 UI background data files match exactly. Seven JSON registries match after Windows line-ending conversion. These are integral build inputs. None is a player save. The other two DLLs have no CLI ManifestResource rows. Standard PE version metadata is integral to each assembly. The source ZIP includes provenance records for these items.

## External requirements and exclusions

- The separately supplied [BepInEx macOS universal 5.4.23.6](https://github.com/BepInEx/BepInEx/releases/expanded_assets/v5.4.23.6) ZIP is 663129 bytes, SHA-256 `2e711e21f6570da964fce4654b1976500dbe043f61778bce0008500078564638`. Setup retains a local copy. Each launch extracts it privately, including [Doorstop 4.6.0](https://github.com/NeighTools/UnityDoorstop/releases/tag/v4.6.0), Harmony, Mono.Cecil and MonoMod. No loader or loader script is redistributed.
- The legitimate Mac Steam game, Steam client, Steamworks, Unity, Mono, framework and game assemblies remain external. The helper pins the essential game images and checks the client architecture. The installed game supplies the temporary copy. Current Steam client files are never bundled. Python and macOS utilities are external system requirements.
- The setup and five helper Python files are source. No compiled Python or interpreter is included. The local Play wrapper is generated for the installing user. No account binding, configured path, Steam log, settings, profile or signed-in client state is shipped.
- No Windows installer, updater, PDB, Player Color, optional masks, cosmetic packs, promotional media, original Windows DLL or original ZIP. All other build packages are external. The source companion includes AutoPlugin source and generated snapshots for review. See the source ZIP's SOURCE-STATUS.md, locked references and installation scripts for the developer recipe.
