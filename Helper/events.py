"""Incremental event monitor. The game never receives log-derived arguments."""
import os, re, stat

BUILD="0.7.1.0+24d6ac392aa131c56204f951ce37648451d46326"

def require(ok,reason):
    if not ok: raise RuntimeError(reason)

def guard_text(path):
    if not path.exists():return ""
    s=path.lstat()
    require(path.resolve()==path and stat.S_ISREG(s.st_mode) and s.st_uid==os.getuid() and
            s.st_nlink==1 and s.st_size<=16,"Invalid guard receipt")
    return path.read_text(encoding="ascii")

_logs={}
def read_events(p):
    # Retain only observed events. A long session may write tens of MB of stack traces.
    if not p.exists():
        require(p not in _logs and not p.is_symlink(),'Lost log')
        return ''
    require(p.resolve()==p and stat.S_ISREG(p.lstat().st_mode),'Unsafe log path')
    fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK)
    try:
        st=os.fstat(fd)
        require(stat.S_ISREG(st.st_mode) and st.st_nlink==1 and st.st_uid==os.getuid(),'Unsafe log')
        key=(st.st_dev,st.st_ino)
        ident,pos,tail,events=_logs.get(p,(key,0,b'',{}))
        require(ident==key and pos<=st.st_size,'Log replaced or truncated')
        # A truncate-and-refill can retain the inode and reach the old size.
        # Never stitch a marker across an observed change to the overlap.
        if tail:
            require(os.pread(fd,len(tail),pos-len(tail))==tail,'Log overlap changed')
        while pos<st.st_size:
            block=os.pread(fd,min(st.st_size-pos,262144),pos)
            require(block,'Short log read')
            data=tail+block
            # Read positive evidence only from complete, bounded records of the
            # pinned plugin. All accepted lines fit inside the overlap.
            for match in STARTUP.finditer(data):
                if match.end()<=len(tail):continue
                token=STARTUP_KEYS[match.lastgroup]
                events[token]=min(2,events.get(token,0)+1)
            for match in EVENTS.finditer(data):
                if match.end()<=len(tail):continue
                token=match.group().decode('ascii')
                if token.endswith('Exception:') and token not in KNOWN_ERRORS:
                    token='OtherException:'
                events[token]=min(2,events.get(token,0)+1)
            pos+=len(block)
            tail=data[-256:]
        _logs[p]=(key,pos,tail,events)
        return '\n'.join(k for k,n in events.items() for _ in range(n))
    finally:os.close(fd)
STARTUP_KEYS=dict(build='Running build: '+BUILD,init='Initializing SSMP',
                  steam='Steam: Initialized successfully',menu='Multiplayer menu opened')
STARTUP=re.compile(
    rb'^\[Info {1,8}: {1,12}SSMP\] \d\d:\d\d:\d\d\.\d{3} (?:'
    rb'(?P<build>\[SSMPPlugin\] Plugin SSMP \(ssmp\) has loaded! Running build: '+re.escape(BUILD.encode())+rb')|'
    rb'(?P<init>\[SSMPPlugin\] Initializing SSMP)|'
    rb'(?P<steam>\[SteamManager\] Steam: Initialized successfully \([^\x00\r\n]{1,120}\))|'
    rb'(?P<menu>\[UiManager\] Multiplayer menu opened))\r?\n',re.M)
KNOWN_ERRORS={'NullReferenceException:','InvalidOperationException:','InvalidProgramException:',
              'KeyNotFoundException:','ArgumentNullException:','DllNotFoundException:',
              'BadImageFormatException:','FileNotFoundException:','TypeLoadException:'}
EVENTS=re.compile(b'|'.join(re.escape(s.encode()) for s in (
    'Steam: Exception during initialization','SteamAPI.Init() failed','Steam: could not hook',
    'Steam: Exception in timer','DllNotFoundException: steam_api','Failed to load steamclient',
    'Unable to load library steamclient','Steam lobby requested:',
    'Starting NetServer','Accepting lobby invite:','Joined lobby successfully:',
    'Received server info from server','Enemy health on this server:','state changed to: Shutdown.',
    'Loaded All Assemblies'))+rb'|\b\w{1,128}Exception:')
def flags(root):
    chain=read_events(root/'BepInEx/LogOutput.log')
    player=read_events(root/'Player.log')
    both=chain+'\n'+player+'\n'+read_events(root/'console')
    return dict(guard=guard_text(root/'BepInEx/cache/P2Launch.ok')=='verified',
        jade=chain.count('Running build: '+BUILD),inits=chain.count('Initializing SSMP'),
        steam_success='Steam: Initialized successfully' in chain,
        steam_failure='Steam: Exception during initialization' in both or 'SteamAPI.Init() failed' in both,
        hook_error='Steam: could not hook' in both or 'Steam: Exception in timer' in both,
        library_error='DllNotFoundException: steam_api' in both,
        client_load_error='Failed to load steamclient' in both or 'Unable to load library steamclient' in both,
        menu='Multiplayer menu opened' in chain,
        hosting='Steam lobby requested:' in both or 'Starting NetServer' in both,
        received_invite='Accepting lobby invite:' in both,
        lobby_entered='Joined lobby successfully:' in both,
        guest_info='Received server info from server' in both and 'Enemy health on this server:' in both,
        session=any(x in both for x in ('Steam lobby requested:', 'Accepting lobby invite:', 'Joined lobby successfully:', 'Received server info from server', 'Starting NetServer')),
        shutdown='state changed to: Shutdown.' in player,unity='Loaded All Assemblies' in player,
        unity_save_folder=(root/'profile/Library/Application Support/unity.Team-Cherry.Silksong').is_dir(),
        errors=sorted(set(re.findall(r'\b\w+Exception(?=:)',both))))
