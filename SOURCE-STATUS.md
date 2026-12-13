# How to check the Mac guest build

13 December 2026 · v0.7.1 RC2 · GitHub prerelease · matching Mac source

The supplied Mac plugin comes from an exact binary edit to the [official Windows v0.7.1 assembly](https://github.com/JadeWithinInk/SSMP/releases/tag/v0.7.1). The stock assembly plus the edit reproduces the Mac plugin **byte for byte**. Building the library from its C# sources gives a close comparison with separately generated build identifiers. The source outputs have never replaced the tested plugin.

The [binary inventory](BINARIES.md), [dated change notice](Licenses/SSMP-CHANGES.md), [raw results](BUILD-RESULTS.json) and [release information](DISTRIBUTION-HOLD.md) belong with this report. No game or Steam session ran during the build review.

## Inputs and scope

- [JadeWithinInk/SSMP at 24d6ac392aa131c56204f951ce37648451d46326](https://github.com/JadeWithinInk/SSMP/tree/24d6ac392aa131c56204f951ce37648451d46326), version `0.7.1.0`. The [commit archive](https://codeload.github.com/JadeWithinInk/SSMP/zip/24d6ac392aa131c56204f951ce37648451d46326) reviewed here had SHA-256 `0cb3b54fbda7e4958cbabf696bf1141bdf5fab266cdb8c04ec3ba4551bbcda9b`. The commit comment, CRC and 746 selected inputs were checked. [JadeSSMP.sha256](JadeSSMP.sha256) covers the full library project, license and editor configuration in this tree. Restoring one documented call and removing its two dated source comments returns the exact upstream inputs.
- The [Windows workflow](https://github.com/JadeWithinInk/SSMP/blob/24d6ac392aa131c56204f951ce37648451d46326/.github/workflows/publish.yml) requests SDK 9.x and the [packaging script](https://github.com/JadeWithinInk/SSMP/blob/24d6ac392aa131c56204f951ce37648451d46326/installer/pack-npm.ps1#L78-L109) specifies a Release rebuild and preview language version. See [release run](https://github.com/JadeWithinInk/SSMP/actions/runs/48944506289). The effective upstream SDK is unknown. No pinned global.json was found. [SDK selection](https://learn.microsoft.com/en-us/dotnet/core/versions/selection) can prefer a newer installed version. The [generator documentation](BuildInputs/AutoPlugin/README.md) requests 10+. We tested 9, 10 and 11 separately. Neither the release workflow nor its Nexus automation is in this tree.
- The [lock](JadeSSMP/SSMP/packages.lock.json) resolves the wildcard GameLibs reference to `1.2.0-silksong1.0.30000`. [DlcReference.targets](JadeSSMP/SSMP/DlcReference.targets) uses Mono.Cecil to prepare a 1.1.33339 compile reference in the build directory. Never install, extract for redistribution or publish that reference. The target concatenates its paths, so the explicit NuGetPackageRoot needs the trailing directory separator. The runtime still requires the exact Steam build 27278562. The compile-time BepInEx.Core reference is 5.4.21. The external loader is macOS universal 5.4.23.6.
- [DEPENDENCIES.csv](DEPENDENCIES.csv) lists all 40 locked packages, sources, raw archive SHA-256 and content SHA-512. The archive bytes agreed across four clean package caches. Each unsigned NuGet content hash was reconstructed and checked against its lock, including exclusion of an appended package signature when present. This comparison alone does not establish certificate trust. The SDK may additionally fetch the implicit NETStandard.Library.Ref 2.1.0 targeting pack. No NuGet archives are included.
- [AutoPlugin sources](BuildInputs/AutoPlugin) reproduce the generator project files from [commit 29243a5](https://github.com/Hamunii/BepInEx.AutoPlugin/tree/29243a5e058fa399edbf2f8aa7fbdcb7dd8aa078). Its archive SHA-256 was `98022e929588f04aae17382fa106b9a14f4d0ad11004872b288402e69d3310d1`. [Generated snapshots](BuildInputs/Generated) match both SDK 11 variants and both repeat runs. They are for inspection. Do not compile them a second time. The locked analyzer produced the outputs. We have not rebuilt the analyzer binary itself. See [template credits](Licenses/additional/ATTRIBUTION.md).
- [Resource comparison](RESOURCES.csv) covers 22 PNGs, eight border records and seven JSON registries. [History by resource](RESOURCE-ORIGINS.csv) distinguishes matching bytes from permission. The seven text resources require Windows line endings for an exact embedded match. All 37 match between the official and patched assemblies.

## Reproduce the build in a disposable workspace

Use the **source** ZIP on macOS arm64 with Python 3.11+ and a dedicated [SDK 11.0.101](https://dotnet.microsoft.com/en-us/download/dotnet/11.0). Validate the archive against the independently supplied digest. Review the MSBuild task, feeds and analyzer code before building. Use a private clean parent without inherited MSBuild properties, deployment targets or NuGet overrides. Restore requires access to the [configured public feeds](JadeSSMP/SSMP/nuget.config). Do not create LocalBuildProperties.props. No game installation is needed for this build.

From the extracted source root, set `SDK11` to the SDK root and `WORK` to a new absolute directory outside the tree. Set `JADE_ZIP` to the original official `silksong-coop-mod-0.7.1.zip` and `KIT` to the separately extracted Mac **binary** ZIP for comparison. The verifier reads the official ZIP as data. Never run the Windows installer.

```sh
shasum -a 256 -c SHA256SUMS
python3 -I -B -S Mac/rebuild.py "$SDK11/dotnet" "$WORK"
python3 -I -B -S Mac/check_stock.py "$WORK/stock/bin/Release/netstandard2.1/SSMP.dll" "$JADE_ZIP" --guest "$KIT/Plugins/Jade/SSMP.dll"
```

[rebuild.py](Mac/rebuild.py) prepares separate Windows-line-ending trees using [prepare_source.py](Mac/prepare_source.py), verifies the lock stays unchanged, restores in locked mode without HTTP cache, and rebuilds Release with preview C#, the pinned revision and compiler-generated file output. The two variants share the run’s fresh package cache. Outputs live beneath `stock` and `mac`. [check_stock.py](Mac/check_stock.py) compares every byte to the official DLL, allowing differences only at validated build identity and debugging locations. It rejects altered instructions. No identifier is copied onto the rebuild.

| SDK on Apple Silicon | Stock vs official, differing method bodies | Mac source vs tested, differing method bodies | Result |
| --- | ---: | ---: | --- |
| 9.0.321 | 147 | 148 | Both compiled despite the generator's SDK guidance |
| 10.0.405 | 134 | 135 | Both compiled |
| 11.0.101 | 0 | 1 | Both compiled twice with repeatable SHA-256 per variant |

Each build issued two CS0618 warnings in HarpoonWatch.cs, lines 193 and 292, and zero errors. A metadata-only Mono.Cecil inspection compared 15,622 method bodies, with symbolic operands, branch targets, locals and exception handlers. All stock SDK 11 fingerprints matched the official DLL, including 34 assembly references and all embedded data. The two 4,205,056-byte stock files differ at exactly 76 bytes in the PE stamp (4), module GUID (16), debug stamp (4), CodeView GUID (16), PDB path separators (4) and PDB checksum (32). The Mac source omits the call at compile time. The shipped edit pads it with no-ops. The single differing body, SSMPPlugin.Awake, matched after ignoring that padding. **None of the six source builds is byte-identical to its released reference.** These checks do not establish runtime behavior or identify the upstream compiler.

## Reproduce the exact shipped change

Use `STOCK_DLL` for the original `silksong-coop-mod-0.7.1/SSMP/SSMP.dll` obtained as data from the official ZIP, and `PATCH_OUTPUT` for a nonexistent private directory outside the game. The [recipe](Mac/postbuild.py) checks both DLL hashes and the five-byte instruction at file offset 2471, then writes a new file. Four bytes actually change. A fresh source rebuild will fail the exact input pin.

```sh
python3 -I -B -S Mac/postbuild.py "$STOCK_DLL" "$PATCH_OUTPUT"
cmp "$PATCH_OUTPUT/SSMP.dll" "$KIT/Plugins/Jade/SSMP.dll"
```

The comparison passed. BouncyCastle.Cryptography.dll is the unchanged netstandard2.0 library from the locked 2.7.0 NuGet package and the official ZIP. All six builds copied the same bytes.

## Rebuild the startup guard

Use a separate SDK 10.0.405 installation, the read-only `Contents/Resources/Data/Managed` directory from a legitimately installed matching Mac game, and `BepInEx/core` from the [pinned universal ZIP](BINARIES.md). Set `GUARD_OUTPUT` to a new path. The [script](Mac/build-guard.sh) checks the hashes of [Guard.cs](Mac/Guard.cs), mscorlib, netstandard, Mono.Cecil and the result. It compiles with Roslyn directly.

```sh
sh Mac/build-guard.sh "$SDK10" "$GAME_MANAGED" "$BEPINEX_CORE" "$GUARD_OUTPUT"
cmp "$GUARD_OUTPUT/Guard.dll" "$KIT/Helper/Guard.dll"
```

Two fresh outputs matched the shipped guard exactly. [Setup.py](Setup.py) and the five [helper modules](Helper) match the binary ZIP as source. Setup generates the account-bound Play wrapper locally. Run setup only from the separate binary ZIP as described in the [README](README.md). Never deploy the contents of a compiler output directory. See the [Mac tools license](Licenses/MAC-TOOLS.md) and [component notices](Licenses/INDEX.md).

## Data and historical tools

The editing inputs for this port are the [C# project](JadeSSMP/SSMP) and its checked-in [JSON resources](JadeSSMP/SSMP/Resource). The Mac change is confined to startup. To change a rule, edit the corresponding JSON in the prepared Mac developer tree before compilation. The resource entries in the [project file](JadeSSMP/SSMP/SSMP.csproj) embed those files directly. To inspect the single-line host rules in a readable format, run `python3 -m json.tool JadeSSMP/SSMP/Resource/coop-host-sync.json` from the source root. Reformatting a file changes the binary hash. The exact-byte verifier is for unmodified release inputs.

Candy-649’s [separate historical tools](https://github.com/Candy-649/silksong_mod/tree/45589867045829eb23324887702cf9037036d50c/tools) include coop_world_items.py, coop_story_flags.py, coop_story_items.py and coop_host_sync.py. The upstream comments describe how earlier lists were extracted. Jade subsequently changed the data in [the world rules](https://github.com/JadeWithinInk/SSMP/commit/7f454f74b252727f0693b7a0916bd78767581609), [story flags](https://github.com/JadeWithinInk/SSMP/commit/5b619bbe9e2e55a1d524092d6b452622c8b089bc) and [item and merge rules](https://github.com/JadeWithinInk/SSMP/commit/98fbd7edcc81827215f58bfb48917a78567d9dcd). The published [Candy 1.1 extraction work](https://github.com/Candy-649/silksong_mod/commit/cf2432eb69513d4d9553d6098510b8edd9e9b91e) is separate from these Jade revisions. BossRoomCoop.DebugFights.cs also mentions a historical fight discovery script and describes subsequent edits to its arrays.

The four tables in this archive are the exact Jade inputs, including the guest merge rules. The build and setup use no extraction tools or game data dumps. Those historical tools and dumps are excluded. This source package does not claim to recreate an upstream data-mining workflow or contain unpublished authoring materials.
