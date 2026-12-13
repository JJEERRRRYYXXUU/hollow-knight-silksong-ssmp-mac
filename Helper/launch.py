"""Steam-dispatched guest helper. Never forward a command or run the registered game."""
import json
import os
from pathlib import Path
import pwd
import re
import shutil
import subprocess
import sys
import tempfile
import time

import events
import isolation as iso
import profiles as saves
from profiles import check
from steam_guard import Steam, APP


def idle():
    processes=subprocess.check_output(['/bin/ps','-A','-ww','-o','comm='],timeout=10).decode(errors='replace')
    check(not any(line.rstrip().endswith(('/held-player',iso.TITLE)) for line in processes.splitlines()),
          'Close other Silksong sessions')


def record(audit):
    saves.atomic(saves.STATE/'last-run.json',json.dumps(audit,sort_keys=True).encode())


def validate(f,audit,done=False):
    check(f['jade']<=1 and f['inits']<=1,'Duplicate plugin initialization')
    check(not any(f[k] for k in ('steam_failure','library_error','hook_error','client_load_error','hosting')),
          'Steam startup failed or unsupported host mode')
    ready=(audit['cpu']=='arm64' and audit['parked'] and f['unity'] and f['guard'] and
           f['steam_success'] and f['jade']==f['inits']==1 and f['unity_save_folder'])
    check(not f['session'] or (ready and f['menu']),'Guest session without verified startup')
    if done:
        check(ready and f['shutdown'] and audit['returncode']==0,'Incomplete shutdown or startup')


def supervise(root,steam,policy,account,previous,verify,audit):
    prefix,env=policy
    exe=root/iso.APPNAME/iso.PLAYER
    held=root/'held-player'
    target=root/'profile'/saves.SUB
    check(policy==iso._policy(root,steam.steam,steam.bundle),'Isolation inputs changed')
    check(saves.inspect(target,account)==previous[1] and not os.path.lexists(exe)
          and (root/'steam_appid.txt').read_bytes()==APP.encode(),'Bad launch target')
    for name,pin in [('BepInEx/patchers/Guard.dll',iso.GUARD_HASH),
                     (iso.PLUGIN/'SSMP.dll',iso.JADE_HASH),
                     (iso.PLUGIN/'BouncyCastle.Cryptography.dll',iso.BC_HASH),
                     ('held-player',iso.GAME['MacOS/'+iso.TITLE])]:
        iso._pinned(root/name,pin)
    check(not any(os.path.lexists(root/name) for name in (
        'BepInEx/cache/P2Launch.ok','console','Player.log','BepInEx/LogOutput.log')),'Stale launch data')
    args=prefix+['/bin/sh',str(root/'run_bepinex.sh'),str(exe),'-screen-fullscreen','0',
                 '-screen-width','960','-screen-height','540','-logFile',str(root/'Player.log')]
    audit.update(status='starting',cpu=None,parked=False)
    record(audit)
    child=None
    verify()
    try:
        held.chmod(0o700)
        held.rename(exe)
        with (root/'console').open('xb') as f:
            child=subprocess.Popen(args,cwd=root,env=env,stdin=subprocess.DEVNULL,stdout=f,stderr=f)
            start=time.monotonic()
            next_check=0
            last=None
            while child.poll() is None:
                elapsed=time.monotonic()-start
                if not audit['cpu']:
                    audit['cpu']=iso.process_cpu(child.pid,exe)
                check(audit['cpu'] in (None,'arm64'),'Incorrect process architecture')
                flags=events.flags(root)
                if audit['cpu']=='arm64' and flags['unity'] and not audit['parked']:
                    exe.rename(held)
                    held.chmod(0o600)
                    audit['parked']=True
                validate(flags,audit)
                check(elapsed<45 or (audit['parked'] and flags['guard']),'Unverified startup')
                if elapsed>=next_check:
                    verify()
                    next_check=elapsed+3
                if last!=flags:
                    audit.update(flags)
                    record(audit)
                    last=flags
                time.sleep(.25)
    finally:
        if child is not None:
            if child.poll() is None:
                child.terminate()
                try:child.wait(6)
                except subprocess.TimeoutExpired:
                    child.kill()
                    child.wait()
            audit['returncode']=child.returncode
        if exe.exists():exe.rename(held)
        held.chmod(0o600)
    flags=events.flags(root)
    audit.update(flags)
    validate(flags,audit,True)
    verify()


def drop(root,identity):
    saves.private(root)
    check(root.parent==Path('/private/tmp') and re.fullmatch('silk-p2-[a-z0-9_]{8}',root.name)
          and (root.stat().st_dev,root.stat().st_ino)==identity and shutil.rmtree.avoids_symlink_attacks,
          'Scratch identity changed')
    shutil.rmtree(root)


def expected_paths(root):
    return all(p.is_relative_to(saves.SUB) for p in iso._tree(root/'profile'))


def play(steam,account_pin,argv,env):
    saves.configure(steam.home)
    with saves.lock():
        audit=dict(status='checking',utc=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()))
        record(audit)
        root=None
        keep=False
        try:
            saves.regular(saves.STATE/'binding',128)
            check((saves.STATE/'binding').read_text()==account_pin,'Profile binding changed')
            idle()
            account,verify=steam.begin(account_pin,argv,env)
            previous=saves.current(account)
            check(shutil.disk_usage('/private/tmp').free>3*1024**3,'Low scratch space')
            root=Path(tempfile.mkdtemp(prefix='silk-p2-',dir='/private/tmp'))
            identity=(root.stat().st_dev,root.stat().st_ino)
            policy=iso.stage(root,steam.bundle,steam.kit,steam.kit/'Loader.zip',steam.steam)
            target=root/'profile'/saves.SUB
            verify()
            saves.copy_tree(previous[0],target,account,previous[1])
            keep=True
            supervise(root,steam,policy,account,previous,verify,audit)
            check(expected_paths(root),'Unexpected profile writes')
            audit['new_generation']=saves.commit(target,account,previous,verify)
            keep=False
            audit['status']='clean-exit'
        except Exception as error:
            audit.update(status='stopped',reason=str(error) if isinstance(error,RuntimeError)
                         else type(error).__name__)
        finally:
            if root is not None:
                if keep:
                    recovery=saves.STORE/('recovery-'+str(time.time_ns()))
                    try:
                        items=saves.inspect(target,account)
                        saves.copy_tree(target,recovery,account,items)
                        audit['recovery_copy_verified']=True
                        keep=not expected_paths(root)
                    except Exception:
                        audit['recovery_copy_verified']=False
                    if keep:
                        saves.atomic(saves.STATE/(recovery.name+'.txt'),str(root).encode())
                        audit['uncommitted_copy_held']=True
                if not keep:
                    try:
                        drop(root,identity)
                        audit['scratch_removed']=True
                    except Exception:
                        audit.update(scratch_removed=False,status='cleanup-incomplete')
            record(audit)
        return int(audit['status']!='clean-exit')


def main(kit,account_pin,argv):
    os.umask(0o077)
    check(sys.platform=='darwin' and os.uname().machine=='arm64' and os.getuid()!=0 and
          sys.version_info>=(3,11) and sys.flags.isolated and sys.flags.no_site and
          sys.dont_write_bytecode,'Unsupported Python')
    home=Path(pwd.getpwuid(os.getuid()).pw_dir)
    check(home.parent==Path('/Users') and kit==home/'Applications/JadeCoopRC2' and
          Path(__file__).resolve()==kit/'Helper/launch.py','Wrong helper location')
    return play(Steam(home,kit),account_pin,argv,os.environ)
