"""One-time Jade Mac guest setup. No game launch, network or edits to Steam."""
import hashlib
import json
import os
from pathlib import Path
import pwd
import re
import shlex
import shutil
import stat
import sys

SOURCE = Path(__file__).resolve().parent
FILES = ('Helper/launch.py','Helper/events.py','Helper/profiles.py','Helper/isolation.py',
         'Helper/steam_guard.py','Helper/Guard.dll','Plugins/Jade/SSMP.dll',
         'Plugins/Jade/BouncyCastle.Cryptography.dll')


def check(ok, msg):
    if not ok:raise RuntimeError(msg)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def regular(p):
    s=p.lstat()
    check(p.resolve()==p and stat.S_ISREG(s.st_mode) and s.st_uid==os.getuid() and
          s.st_nlink==1 and not s.st_mode&0o022,'Unexpected file or permissions')
    return s


def inputs(base):
    regular(base/'SHA256SUMS')
    result={}
    for row in (base/'SHA256SUMS').read_text().splitlines():
        digest,name=row.split('  ',1)
        check(re.fullmatch('[0-9a-f]{64}',digest) and re.fullmatch('[A-Za-z0-9_./-]+',name) and
              not Path(name).is_absolute() and '..' not in Path(name).parts and name not in result,
              'Invalid checksum manifest')
        path=base/name
        regular(path)
        check(sha(path.read_bytes())==digest,'Package checksum mismatch')
        result[name]=digest
    check(set(FILES)|{'Setup.py','README.md','DISTRIBUTION-HOLD.md','Licenses/INDEX.md'}<=set(result),
          'Incomplete candidate')
    return result


# Pin the installed runtime before importing any code from its directory.
# The Play file is generated locally, so the installer's interpreter path
# is never embedded in a release.
BOOT = """import os,sys,json,hashlib,stat
from pathlib import Path
def need(ok):
    if not ok:raise SystemExit(65)
def read(path):
    st=path.lstat()
    need(stat.S_ISREG(st.st_mode) and st.st_nlink==1 and path.resolve()==path and
         st.st_uid==os.getuid() and not st.st_mode&0o022)
    return path.read_bytes()
kit=Path(sys.argv[1]).parent
need(kit.resolve()==kit and kit.stat().st_uid==os.getuid() and not kit.stat().st_mode&0o077)
need(hashlib.sha256(read(kit/"Play")).hexdigest().encode()==read(kit/"Play.sha256"))
idx=read(kit/'runtime.json')
need(hashlib.sha256(idx).hexdigest()=='INDEX_DIGEST')
meta=json.loads(idx)
for name,digest in meta['files'].items():
    need(hashlib.sha256(read(kit/name)).hexdigest()==digest)
folder=kit/'Helper'
need({p.name for p in folder.iterdir()}=={Path(p).name for p in meta['files'] if p.startswith('Helper/')})
sys.path.insert(0,str(folder))
import launch
sys.exit(launch.main(kit,meta['account'],sys.argv[2:]))
"""


def wrapper(py,index):
    check(py.is_absolute() and '\n' not in str(py) and os.access(py,os.X_OK),'Python is unavailable')
    return ('#!/bin/sh\nset -efu\nexec /usr/bin/env -i PATH=/usr/bin:/bin LANG=en_US.UTF-8 '
            '"SteamAppId='+'$'+'{SteamAppId-}" "SteamGameId='+'$'+'{SteamGameId-}" '
            '/usr/bin/arch -arm64 '+shlex.quote(str(py))+' -I -B -S -c '+
            shlex.quote(BOOT.replace('INDEX_DIGEST',index))+' "$0" "$@"\n').encode()


def write(path,data,mode=0o400):
    path.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
    with path.open('xb') as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    path.chmod(mode)
    check(path.read_bytes()==data,'Install readback failed')


def install(home,loader,py):
    check(home.resolve()==home and home.stat().st_uid==os.getuid() and
          not re.search(r"[\"'\\%$\x60\x00-\x1f]",str(home)),'Unsupported home path')
    kit=home/'Applications/JadeCoopRC2'
    check(not os.path.lexists(kit) and kit.parent.resolve()==kit.parent,
          'Installed helper already exists or is redirected')
    index=inputs(SOURCE)
    check({p.name for p in (SOURCE/'Helper').iterdir()}==
          {Path(f).name for f in FILES if f.startswith('Helper/')},'Unexpected helper inputs')
    sys.path.insert(0,str(SOURCE/'Helper'))
    import profiles as saves
    import isolation
    import steam_guard
    import launch
    saves.configure(home)
    check(saves.STATE.parent.resolve()==saves.STATE.parent and saves.STATE.parent.is_dir(),
          'Unsafe Application Support path')
    steam=steam_guard.Steam(home,kit)
    launch.idle()
    steam.registration()
    isolation.verify_bundle(steam.bundle)
    account,_=steam.preferences(False)
    history=steam.cloud()
    steam_guard.scan(history,account=account)
    before=steam.protected()
    def verify():
        steam.registration()
        check(steam.preferences(False)[0]==account and steam.cloud()==history
              and steam.protected()==before,'Steam or protected paths changed')
    check(regular(loader).st_size==663129,'Supply the intact macOS universal BepInEx ZIP')
    blob=loader.read_bytes()
    check(sha(blob)==isolation.LOADER_HASH,'Wrong macOS loader')
    check(index['Plugins/Jade/SSMP.dll']==isolation.JADE_HASH and
          index['Plugins/Jade/BouncyCastle.Cryptography.dll']==isolation.BC_HASH and
          index['Helper/Guard.dll']==isolation.GUARD_HASH,'Unexpected binaries')
    # Never read solo save contents or use them to initialize the co-op store.
    account_pin=sha(account.encode())
    if os.path.lexists(kit.parent):
        check(kit.parent.is_dir() and kit.parent.stat().st_uid==os.getuid() and
              not kit.parent.stat().st_mode&0o022,'Unsafe Applications directory')
    if os.path.lexists(saves.STATE):
        saves.private(saves.STATE)
        with saves.lock():
            saves.regular(saves.STATE/'binding')
            check((saves.STATE/'binding').read_text()==account_pin,'Other user profile')
            saves.current(account)
    else:
        verify()
        saves.STATE.mkdir(mode=0o700)
        saves.STORE.mkdir(mode=0o700)
        write(saves.STATE/'binding',account_pin.encode())
        write(saves.STATE/'play.lock',b'',0o600)
        with saves.lock():
            initial=saves.STORE/('g-'+'0'*19)
            initial.mkdir(mode=0o700)
            saves.atomic(saves.STORE/'current.json',json.dumps(
                dict(generation=initial.name,digest=saves.digest({}))).encode())
            check(saves.current(account)[1]=={},'Initial profile not empty')
    verify()
    kit.parent.mkdir(mode=0o700,exist_ok=True)
    check(kit.parent.stat().st_uid==os.getuid() and not kit.parent.stat().st_mode&0o022,
          'Unsafe Applications directory')
    kit.mkdir(mode=0o700)
    # Write Play last. Incomplete installs cannot dispatch the game.
    runtime={}
    for key in index:
        if key not in FILES and not key.startswith('Licenses/') and key not in (
            'README.md','DISTRIBUTION-HOLD.md','RESOURCES.csv','BINARIES.md'):continue
        b=(SOURCE/key).read_bytes()
        check(sha(b)==index[key],'Input changed')
        write(kit/key,b)
        runtime[key]=index[key]
    write(kit/'Loader.zip',blob)
    runtime['Loader.zip']=isolation.LOADER_HASH
    raw=json.dumps(dict(files=runtime,account=account_pin),sort_keys=True).encode()
    write(kit/'runtime.json',raw)
    verify()
    startup=wrapper(py,sha(raw))
    write(kit/'Play.sha256',sha(startup).encode())
    write(kit/'Play',startup,0o500)
    return steam.option


def main():
    os.umask(0o077)
    check(sys.platform=='darwin' and os.uname().machine=='arm64' and os.getuid()!=0
          and sys.version_info>=(3,11) and sys.flags.isolated and sys.flags.no_site
          and sys.dont_write_bytecode, 'Run natively on Apple Silicon with Python 3.11+ and -I -B -S')
    check(len(sys.argv)==2,'Supply exactly one BepInEx ZIP')
    home=Path(pwd.getpwuid(os.getuid()).pw_dir)
    check(home.parent==Path('/Users') and Path(__file__).absolute()==SOURCE/'Setup.py',
          'Use a standard local Mac home and an extracted kit')
    print(install(home,Path(sys.argv[1]).absolute(),Path(sys.executable).resolve()))


if __name__=='__main__':
    try:main()
    except Exception as error:
        print('Setup stopped.',str(error) if isinstance(error,RuntimeError) else type(error).__name__,
              file=sys.stderr)
        sys.exit(1)
