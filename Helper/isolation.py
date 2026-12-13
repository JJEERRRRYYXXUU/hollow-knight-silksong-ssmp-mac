"""Prepare a private, parked ARM64 game copy. This module never starts the game."""

import ctypes
import hashlib
import io
import os
from pathlib import Path
import plistlib
import re
import stat
import struct
import subprocess
import sys
import zipfile

TITLE = 'Hollow Knight Silksong'
APPNAME = TITLE + '.app'
PLAYER = Path('Contents/MacOS') / TITLE
LOADER_HASH = '2e711e21f6570da964fce4654b1976500dbe043f61778bce0008500078564638'
GUARD_HASH = '7d0bf1415cc67c8dcc0ba43368b2d2504c0fc7d026371e44f3bec1ce4bc04759'
PLUGIN = Path('BepInEx/plugins/Jade')
JADE_HASH = '8592502bd3eb43883f7c89f3c45089f257a42b4277b37d5a34ee2f2c9aa3e776'
BC_HASH = 'd61c1f2ba929a230a58e101ccd850e21f2675fa6b9814ec279633e8a089c3495'
GAME = {
    'MacOS/' + TITLE: 'd064a1bb2a165f928759cb2a13950ea1432b2b98e116e32ddf5830b236bd31a0',
    'Frameworks/UnityPlayer.dylib': '79675d0617c79528e340898f81f5654432de9f64fb25f26942ce66db9073d36f',
    'Frameworks/libmonobdwgc-2.0.dylib': '13ad96c731e2f6d7489aa29c5da15a773824346d3e2c45f2f8b5410af9a94779',
    'PlugIns/steam_api.bundle/Contents/MacOS/libsteam_api.dylib':
        'fef6bd7a0bb606e8f3556eee203bd04c5590525add592158b788c8af5c109ba6',
    'Resources/Data/Managed/Assembly-CSharp.dll':
        'f3ae240751b7d332f1f13845a670a04af549d497b5456865ec7f663b84dcf4be',
    'Resources/Data/Managed/com.rlabrecque.steamworks.net.dll':
        '2856ce4313c671023aa5486a74f085b2ba4e3cd84df82d1074f8b11f9c148722',
    'Resources/Data/Managed/mscorlib.dll':
        '8aadcbf89503cf1a1fbd856fb38720cdc327f655a2b8fbef93b3e0904642b04d',
    'Resources/Data/Managed/netstandard.dll':
        'bf0b7eac9010b75413e4ec1a07a3453bc6a68eeb8e916fbed7c1f2777841f7c7',
    'MonoBleedingEdge/etc/mono/config':
        '5776169973a26a387b8b3e5c0f2301a7ab9a6dd7c7d3efa22a96abc47fbf8662',
    'PlugIns/steam_api.bundle/Contents/Info.plist':
        '3f81fdc5495358b02ffe576fd525843c84aa65fb98bd95843dada18f2ea56232',
}
CLIENT = 'Steam.AppBundle/Steam/Contents/MacOS'
BINARIES = (
    'steamclient.dylib', 'libtier0_s.dylib', 'libvstdlib_s.dylib', 'libaudio.dylib',
    'crashhandler.dylib', 'Frameworks/Breakpad.framework/Versions/A/Breakpad',
    'Frameworks/Breakpad.framework/Versions/A/Resources/breakpadUtilities.dylib',
)
REFERENCES = """
0Harmony Assembly-CSharp Assembly-CSharp-firstpass BepInEx BouncyCastle.Cryptography
Mono.Cecil MonoMod.RuntimeDetour MonoMod.Utils Newtonsoft.Json PlayMaker TeamCherry.Localization
TeamCherry.NestedFadeGroup TeamCherry.SharedUtils TeamCherry.TK2D Unity.Addressables
Unity.ResourceManager Unity.TextMeshPro UnityEngine.AnimationModule UnityEngine.AudioModule
UnityEngine.CoreModule UnityEngine.IMGUIModule UnityEngine.ImageConversionModule
UnityEngine.InputLegacyModule UnityEngine.ParticleSystemModule UnityEngine.Physics2DModule
UnityEngine.PhysicsModule UnityEngine.TextCoreFontEngineModule UnityEngine.TextRenderingModule
UnityEngine.UI UnityEngine.UIModule UnityEngine.UnityWebRequestModule
UnityEngine.UnityWebRequestTextureModule com.rlabrecque.steamworks.net netstandard
""".split()


def _check(ok, reason):
    if not ok:
        raise RuntimeError(reason)


def _directory(path):
    _check(path.is_absolute() and path.resolve(strict=True) == path and path.is_dir(),
           'Directory is missing or redirected')


def _regular(path):
    s = path.lstat()
    _check(path.resolve(strict=True) == path and stat.S_ISREG(s.st_mode) and s.st_nlink == 1,
           'Unsafe input file')
    return s


def _tree(root):
    """Reject special files and links, including links on directories."""
    _directory(root)
    result = {}

    def fail(error):
        raise error

    for parent, dirs, files in os.walk(root, onerror=fail, followlinks=False):
        for name in dirs + files:
            path = Path(parent) / name
            s = path.lstat()
            if stat.S_ISDIR(s.st_mode):
                continue
            _check(stat.S_ISREG(s.st_mode) and s.st_nlink == 1, 'Linked or special file')
            result[path.relative_to(root)] = (s.st_dev, s.st_ino, s.st_size)
    return result


def _pinned(path, digest, limit=128 * 1024**2):
    _check(_regular(path).st_size <= limit, 'Unexpected input size')
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), 'rb') as f:
        data = f.read(limit + 1)
    _check(hashlib.sha256(data).hexdigest() == digest, 'Input digest mismatch')
    return data


def _arm64(image):
    """Require a real arm64 Mach-O header in a thin image or a bounded fat slice."""
    total = _regular(image).st_size
    endian = {b'\xca\xfe\xba\xbe': '>IIIII', b'\xbe\xba\xfe\xca': '<IIIII',
              b'\xca\xfe\xba\xbf': '>IIQQII', b'\xbf\xba\xfe\xca': '<IIQQII'}
    with image.open('rb') as f:
        magic = f.read(4)
        offsets = [0]
        if magic in endian:
            spec = struct.Struct(endian[magic])
            count = struct.unpack(endian[magic][0] + 'I', f.read(4))[0]
            _check(1 <= count <= 64, 'Invalid universal image')
            offsets = []
            for _ in range(count):
                cpu, subtype, offset, size, *_ = spec.unpack(f.read(spec.size))
                _check(8 + count * spec.size <= offset and size >= 32 and offset + size <= total,
                       'Invalid Mach-O slice bounds')
                if cpu == 0x0100000C and (subtype & 0xffffff) == 0:
                    offsets.append(offset)
        _check(len(offsets) == 1 and total >= 32, 'Missing unique ARM64 slice')
        f.seek(offsets[0])
        magic, cpu, subtype = struct.unpack('<III', f.read(12))
        _check(magic == 0xFEEDFACF and cpu == 0x0100000C and (subtype & 0xffffff) == 0,
               'Unexpected native image')


def process_cpu(pid: int, exe: Path):
    """Require the PID's real executable path before accepting its running architecture."""
    lib = ctypes.CDLL('/usr/lib/libproc.dylib')
    buf = ctypes.create_string_buffer(4096)
    if lib.proc_pidpath(pid, buf, len(buf)) <= 0 or buf.value != os.fsencode(exe):
        return None
    arch = (ctypes.c_int * 2)()
    if lib.proc_pidinfo(pid, 19, 0, arch, 8) != 8:
        return None
    return {0x100000C: 'arm64', 0x1000007: 'x86_64'}.get(arch[0], 'other')


def verify_bundle(bundle: Path):
    _check(bundle.name == APPNAME, 'Unexpected target bundle')
    _tree(bundle)
    contents = bundle / 'Contents'
    props = plistlib.loads((contents / 'Info.plist').read_bytes())
    _check(props.get('CFBundleShortVersionString') == '1.1.33339'
           and props.get('CFBundleExecutable') == TITLE, 'Unrecognized Silksong version')
    for name, digest in GAME.items():
        _pinned(contents / name, digest)
        if name == 'MacOS/' + TITLE or name.endswith('.dylib'):
            _arm64(contents / name)
    return True


def _write(path, data):
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    with path.open('xb') as f:
        f.write(data)
    _check(_regular(path).st_size == len(data) and path.read_bytes() == data, 'Staging mismatch')


def _policy(root, steam, bundle):
    home = steam.parents[2]
    _check(steam == home / 'Library/Application Support/Steam' and home != Path('/')
           and not root.is_relative_to(home), 'Unexpected Steam client location')
    # Never interpolate untrusted syntax into sandbox rules.
    for path in (root, steam, bundle):
        _check(not re.search(r'["\\\x00-\x1f\x7f]', str(path)), 'Unsupported path')
    app = root / APPNAME
    profile = root / 'profile'
    client = steam / CLIENT
    reads = ' '.join(f'(literal "{client/name}")' for name in BINARIES)
    policy = f'''(version 1)
    (allow default)
    (deny appleevent-send user-preference-write)
    (deny mach-lookup (global-name "com.apple.lsd.open"))
    (deny file-read* (subpath "/Users") (subpath "{home}") (subpath "{bundle}")
          (literal "{app}/Contents/PlugIns/libGalaxy.dylib"))
    (allow file-read* {reads})
    (deny file-write*)
    (allow file-write* (subpath "{profile}") (literal "/dev/null") (literal "{root}/Player.log")
          (literal "{root}/BepInEx/LogOutput.log") (subpath "{root}/BepInEx/config")
          (subpath "{root}/BepInEx/cache") (subpath "{root}/BepInEx/SSMP-logs")
          (literal "{root/PLUGIN}/whitelist.json") (literal "{root/PLUGIN}/authorized.json")
          (literal "{root/PLUGIN}/banned.json"))
    (deny process-exec)
    (allow process-exec (literal "/bin/sh") (literal "/bin/bash") (literal "/usr/bin/arch")
          (literal "/usr/bin/dirname") (literal "/usr/bin/basename") (literal "/usr/bin/file")
          (literal "/usr/bin/uname") (literal "{app/PLAYER}"))'''
    env = dict(PATH='/usr/bin:/bin', LANG='en_US.UTF-8', HOME=str(profile),
               CFFIXED_USER_HOME=str(profile), TMPDIR=str(profile) + '/', SILK_P2_ROOT=str(root))
    return ['/usr/bin/sandbox-exec', '-p', policy], env


def _confirm(root, steam, bundle, prefix, env):
    # Only the temporary tree receives writes. Real paths are checked for denied access.
    profile = root / 'profile'
    support = steam.parent
    outside = root / 'outside-profile'
    _write(outside, b'control')
    fake = profile / 'Library/Application Support/unity.Team-Cherry.Silksong'
    fake.mkdir(mode=0o700)
    test = '''set -eu
test "$PWD" = "$1" && test "$HOME" = "$1/profile" || exit 12
test "$HOME" = "$CFFIXED_USER_HOME" && test "$TMPDIR" = "$HOME/" || exit 13
test ! -r "$2" && test ! -r "$3" && test ! -r "$4" && test ! -r "$5" || exit 14
test -r "$6" && test ! -w "$6" && test -r "$7" && test ! -w "$7" || exit 15
if (echo invalid > "$1/outside-profile") 2>/dev/null; then exit 16; fi
printf disposable > "$HOME/Library/Application Support/unity.Team-Cherry.Silksong/test.dat"
'''
    try:
        subprocess.run([*prefix, '/bin/sh', '-c', test, 'check', root,
                        support / 'unity.Team-Cherry.Silksong', steam / 'steamapps/appmanifest_1030300.acf',
                        bundle / PLAYER, support / 'Cogfly/profiles', steam / CLIENT / 'steamclient.dylib',
                        root / 'steam_appid.txt'], env=env, cwd=root, stdin=subprocess.DEVNULL,
                       check=True, timeout=10)
        _check(outside.read_bytes() == b'control' and (fake / 'test.dat').read_bytes() == b'disposable',
               'Containment unavailable')
    finally:
        (fake / 'test.dat').unlink(missing_ok=True)
        fake.rmdir()
        outside.unlink()
    _check(not _tree(profile), 'Working home was not reset')


def stage(root: Path, bundle: Path, kit: Path, loader: Path, steam: Path):
    """Return the verified sandbox command prefix and environment. Player remains parked."""
    _check(sys.platform == 'darwin' and os.uname().machine == 'arm64', 'Use native Apple Silicon')
    _directory(root)
    s = root.lstat()
    _check(root.parent == Path('/private/tmp') and re.fullmatch('silk-p2-[a-z0-9_]{8}', root.name)
           and s.st_uid == os.getuid() and stat.S_IMODE(s.st_mode) == 0o700
           and not any(root.iterdir()), 'Expected an empty private scratch directory')
    _directory(kit)
    _directory(steam)
    prefix, env = _policy(root, steam, bundle)
    verify_bundle(bundle)
    for name in BINARIES:
        _arm64(steam / CLIENT / name)
    archive = _pinned(loader, LOADER_HASH, 1024**2)
    plugins = {
        PLUGIN / 'SSMP.dll': _pinned(kit / 'Plugins/Jade/SSMP.dll', JADE_HASH),
        PLUGIN / 'BouncyCastle.Cryptography.dll': _pinned(kit / 'Plugins/Jade/BouncyCastle.Cryptography.dll', BC_HASH),
        Path('BepInEx/patchers/Guard.dll'): _pinned(kit / 'Helper/Guard.dll', GUARD_HASH),
    }
    app = root / APPNAME
    before = _tree(bundle)
    subprocess.run(['/bin/cp', '-cR', bundle, app], check=True, stdin=subprocess.DEVNULL,
                   env={'PATH': '/usr/bin:/bin', 'LANG': 'en_US.UTF-8'})
    copied = _tree(app)
    _check(before == _tree(bundle) and copied.keys() == before.keys()
           and all(copied[k][2] == before[k][2] for k in before)
           and set(x[:2] for x in copied.values()).isdisjoint(x[:2] for x in before.values()),
           'Clone isolation failed')
    verify_bundle(app)
    (app / PLAYER).rename(root / 'held-player')
    (root / 'held-player').chmod(0o600)
    _check(not os.access(root / 'held-player', os.X_OK) and not os.path.lexists(app / PLAYER),
           'Player was not parked')
    for d in ('Library/Logs', 'Library/Application Support'):
        (root / 'profile' / d).mkdir(mode=0o700, parents=True)
    with zipfile.ZipFile(io.BytesIO(archive)) as z:
        for item in z.infolist():
            rel = Path(item.filename)
            _check(not rel.is_absolute() and '..' not in rel.parts and not item.is_dir(), 'Unexpected loader layout')
            _write(root / rel, z.read(item))
    _check((root / '.doorstop_version').read_text().strip() == '4.6.0', 'Unsupported Doorstop')
    _arm64(root / 'libdoorstop.dylib')
    for d in ('config', 'cache', 'SSMP-logs'):
        (root / 'BepInEx' / d).mkdir(mode=0o700)
    for name, data in plugins.items():
        _write(root / name, data)
    _write(root / 'steam_appid.txt', b'1030300')
    (root / 'steam_appid.txt').chmod(0o400)
    refs = (app / 'Contents/Resources/Data/Managed', root / 'BepInEx/core', root / PLUGIN)
    _check(all(any((folder / (name + '.dll')).is_file() for folder in refs) for name in REFERENCES),
           'Missing managed dependencies')
    files = _tree(root)
    _check({k for k in files if k.parts[:2] in [('BepInEx', 'plugins'), ('BepInEx', 'patchers')]}
           == set(plugins), 'Unexpected injected files')
    _confirm(root, steam, bundle, prefix, env)
    return prefix, env
