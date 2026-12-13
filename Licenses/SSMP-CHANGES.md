# Modified library notice · SSMP.dll

**Changed 12 December 2026 for native Apple Silicon startup. Packaged for GitHub prerelease on 13 December 2026.** This is an unofficial Mac modification. The original upstream assembly metadata remains intact. Do not identify this binary by the version string alone.

The Apple Silicon compatibility project modified the managed library in `Plugins/Jade/SSMP.dll` from [JadeWithinInk v0.7.1](https://github.com/JadeWithinInk/SSMP/releases/tag/v0.7.1). The base build is `0.7.1.0+24d6ac392aa131c56204f951ce37648451d46326`. The [upstream project](https://github.com/JadeWithinInk/SSMP/blob/24d6ac392aa131c56204f951ce37648451d46326/SSMP/SSMP.csproj) declares LGPL-2.1-or-later. This modification to the library follows those terms. See [the upstream copyright and warranty notice](SSMP-Upstream-Notice.txt) and [the complete LGPL 2.1 text](SSMP-LGPL-2.1.txt).

## Credits

- Original [SSMP](https://github.com/Extremelyd1/SSMP) by Extremelyd1, copyright (C) 2026 Extremelyd1.
- Shared-save fork by [Candy-649](https://github.com/Candy-649/SSMP) / [Faustine649](https://www.nexusmods.com/hollowknightsilksong/mods/1368).
- [JadeWithinInk](https://www.nexusmods.com/hollowknightsilksong/mods/1482?tab=description) maintains the [pinned fork](https://github.com/JadeWithinInk/SSMP/tree/24d6ac392aa131c56204f951ce37648451d46326).

## Exact modification

For this exact input assembly only, the five bytes at offset 2471 in [SSMPPlugin.Awake](https://github.com/JadeWithinInk/SSMP/blob/24d6ac392aa131c56204f951ce37648451d46326/SSMP/SSMPPlugin.cs#L47-L71) were replaced with five CIL no-ops. This omits the call to [StackOverflowRecovery.Apply](https://github.com/JadeWithinInk/SSMP/blob/24d6ac392aa131c56204f951ce37648451d46326/SSMP/Util/StackOverflowRecovery.cs#L52-L59) at IL_009b. The Windows recovery feature does not run in this Mac build. One byte was already zero, so exactly four bytes differ. There are no other binary changes. The companion Bouncy Castle DLL is unchanged.

| File | SHA-256 |
| --- | --- |
| Original GitHub release archive | `b45b51296b1134936cefa02b9fb3c4f231487f7dbd72156e600411dbc699e1f3` |
| Original SSMP.dll | `83a1b6e0e4828811fec165a5a41bb3d15643237a744a06e16bf3233b027f8052` |
| Modified SSMP.dll | `8592502bd3eb43883f7c89f3c45089f257a42b4277b37d5a34ee2f2c9aa3e776` |
| BouncyCastle.Cryptography.dll | `d61c1f2ba929a230a58e101ccd850e21f2675fa6b9814ec279633e8a089c3495` |

These links identify the upstream base. The upstream tag alone does not contain this modification. The [release source](https://github.com/JJEERRRRYYXXUU/jade-ssmp-mac/releases/tag/v0.7.1-rc2) includes this change, build scripts and [component notices](INDEX.md).
