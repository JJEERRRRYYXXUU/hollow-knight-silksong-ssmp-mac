# License and provenance index · Apple Silicon guest

[Original Mac tools](MAC-TOOLS.md) are LGPL-2.1-or-later. The [matching source ZIP](https://github.com/JJEERRRRYYXXUU/jade-ssmp-mac/releases/tag/v0.7.1-rc2) is provided alongside the binary. Component-specific grants and notices apply independently. No endorsement is claimed.

## Included notices

| Material | Record and disposition |
| --- | --- |
| Modified JadeWithinInk SSMP v0.7.1 | [Dated changes, credits and file identities](SSMP-CHANGES.md). The [author's copyright and warranty notice](SSMP-Upstream-Notice.txt) is reproduced from the pinned [English README](https://github.com/JadeWithinInk/SSMP/blob/24d6ac392aa131c56204f951ce37648451d46326/README.en.md#copyright-and-license), including the historical HKMP name. [SSMP-LGPL-2.1.txt](SSMP-LGPL-2.1.txt) preserves the official release archive’s LICENSE byte for byte. Its normalized text matches the [pinned source license](https://github.com/JadeWithinInk/SSMP/blob/24d6ac392aa131c56204f951ce37648451d46326/LICENSE). The declaration is LGPL-2.1-or-later. |
| BouncyCastle.Cryptography 2.7.0 | The unchanged .NET assembly has a separate license. [BouncyCastle-MIT.md](BouncyCastle-MIT.md) reproduces the release archive’s LICENSE-BouncyCastle.md verbatim. Its normalized text matches the [C# source license](https://github.com/bcgit/bc-csharp/blob/4007498b13582d90ee1eda5d9920c324428b98b3/LICENSE.md). [Component credits](BC-ACKNOWLEDGEMENTS.md) identify the separate JCraft, Luchini, Falcon, Serpent, DES and Apache materials. |
| BZip2 | [Apache-2.0.txt](Apache-2.0.txt) uses the complete [SPDX license text](https://github.com/spdx/license-list-data/blob/cc4fe1ac462bd3ad3c81a07234baf7d9541ee871/text/Apache-2.0.txt). [Apache-Ant-NOTICE.txt](Apache-Ant-NOTICE.txt) is an exact copy of [this Apache Ant revision](https://github.com/apache/ant/blob/582c378662c1aa18d9d7aee3e988b01c42748eb2/NOTICE). No separate root NOTICE was identified in the .NET release. The exact ancestor revision of its BZip2 code remains unconfirmed. |
| Build-time generator | [Hamunii.BepInEx.AutoPlugin 2.1.0](https://www.nuget.org/packages/Hamunii.BepInEx.AutoPlugin) is listed as LGPL-3.0-or-later. [Reference text for LGPLv3 and GPLv3](AutoPlugin-REFERENCE-LGPL-3.0-with-GPL-3.0.txt) reproduces the [SPDX text of version 3](https://github.com/spdx/license-list-data/blob/cc4fe1ac462bd3ad3c81a07234baf7d9541ee871/text/LGPL-3.0-only.txt) for review. The matching source archive includes the original generator project and emitted declarations. Retain the [generator and Roslyn notices](additional/ATTRIBUTION.md). The runtime has no generator DLL. |

## Earlier contributions and source

The [2023 HKMP notice](HKMP-Notice.txt) preserves the [original notice](https://github.com/Extremelyd1/HKMP/blob/b20abb3ee3b129c5033222a4e9265687eb3917e4/README.md#copyright-and-license) alongside the 2026 SSMP notice. See `RESOURCE-ORIGINS.csv` in the source ZIP for the lineage through Extremelyd1, Liparakis, Candy-649 and JadeWithinInk.

See `SOURCE-STATUS.md` in the source companion for the build and patch evidence. The Bouncy Castle DLL and license files match the official NuGet inputs. Retain the license, attribution and warranty notices. See [release information](../DISTRIBUTION-HOLD.md) and [file inventory](../BINARIES.md).
