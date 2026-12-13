#!/bin/sh
# Development only. Use a new isolated output folder and local read-only references.
set -eu
umask 077
if [ "$#" -ne 4 ]; then
    echo "Usage: sh build-guard.sh DOTNET_ROOT GAME_MANAGED BEPINEX_CORE NEW_OUTPUT_DIR" >&2
    exit 64
fi
export DOTNET_ROOT="$1"
managed="$2"
core="$3"
out="$4"
source_dir=$(CDPATH= cd -P "$(dirname "$0")" && pwd)
compiler="$DOTNET_ROOT/sdk/10.0.405/Roslyn/bincore/csc.dll"
check_hash() {
    found=$(shasum -a 256 "$1" | awk '{print $1}')
    [ "$found" = "$2" ] || { echo 'Unexpected source, build reference or output.' >&2; exit 1; }
}
check_hash "$source_dir/Guard.cs" 05ac85431f599d9adb1fad6bc38cb598125ff87ac2133f5f475be013a6ec0f90
check_hash "$managed/mscorlib.dll" 8aadcbf89503cf1a1fbd856fb38720cdc327f655a2b8fbef93b3e0904642b04d
check_hash "$managed/netstandard.dll" bf0b7eac9010b75413e4ec1a07a3453bc6a68eeb8e916fbed7c1f2777841f7c7
check_hash "$core/Mono.Cecil.dll" 7ae470288fff4a402899c254d0a76cefef55877f5c54f96e83c797cc5bb6e2f6
[ -x "$DOTNET_ROOT/dotnet" ] && [ -r "$compiler" ] || exit 1
mkdir "$out"
export DOTNET_CLI_HOME="$out" DOTNET_NOLOGO=1
export DOTNET_CLI_TELEMETRY_OPTOUT=1 DOTNET_GENERATE_ASPNET_CERTIFICATE=false DOTNET_CLI_WORKLOAD_UPDATE_NOTIFY_DISABLE=1
"$DOTNET_ROOT/dotnet" "$compiler" -nologo -noconfig -nostdlib -deterministic -target:library \
    "-out:$out/Guard.dll" "-r:$managed/mscorlib.dll" "-r:$managed/netstandard.dll" \
    "-r:$core/Mono.Cecil.dll" "$source_dir/Guard.cs"
check_hash "$out/Guard.dll" 7d0bf1415cc67c8dcc0ba43368b2d2504c0fc7d026371e44f3bec1ce4bc04759
