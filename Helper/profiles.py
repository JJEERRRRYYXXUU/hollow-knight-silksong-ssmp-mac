"""Private, per-Steam-user save generations. No paths are taken from save data."""
import fcntl, hashlib, json, os, re, stat, tempfile, time
from contextlib import contextmanager
from pathlib import Path

def configure(home):
    global STATE, STORE
    STATE=home/'Library/Application Support/JadeCoopRC2'
    STORE=STATE/'Coop'

SUB=Path('Library/Application Support/unity.Team-Cherry.Silksong')


def check(condition, msg):
    if not condition:raise RuntimeError(msg)


def private(path):
    s=path.lstat()
    check(path.resolve()==path and stat.S_ISDIR(s.st_mode) and s.st_uid==os.getuid()
          and not s.st_mode&0o077,'unsafe private directory')


def regular(path,limit=32_000_000):
    s=path.lstat()
    check(path.resolve()==path and stat.S_ISREG(s.st_mode) and s.st_nlink==1 and not s.st_mode & 0o022 and
          s.st_uid==os.getuid() and s.st_size<limit,'unsafe file')
    return s


def atomic(path,data):
    private(path.parent)
    if os.path.lexists(path):regular(path)
    fd,temp=tempfile.mkstemp(dir=path.parent,prefix='.write-')
    with os.fdopen(fd,'wb') as stream:
        stream.write(data)
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temp,path)
    fd=os.open(path.parent,os.O_RDONLY)
    try:os.fsync(fd)
    finally:os.close(fd)


@contextmanager
def lock():
    private(STATE)
    private(STORE)
    lockfile=STATE/'play.lock'
    regular(lockfile)
    with lockfile.open('rb') as handle:
        fcntl.flock(handle,fcntl.LOCK_EX|fcntl.LOCK_NB)
        yield


def inspect(root,account):
    private(root)
    check(account.isdecimal(),'invalid save owner')
    items={}
    total=0
    def fail(err):raise err
    for here,dirs,files in os.walk(root,onerror=fail,followlinks=False):
        base=Path(here)
        for name in dirs:
            path=base/name
            rel=path.relative_to(root)
            check(rel.parts[0]==account and len(rel.parts)<=12,'unexpected profile directory')
            private(path)
        for name in files:
            path=base/name
            rel=path.relative_to(root)
            check(rel==Path('AppConfig.ini') or (len(rel.parts)>1 and rel.parts[0]==account and
                  re.fullmatch(r'.+\.(?:dat(?:\.bak[0-9]*)?|json|ini)',name)), 'unexpected profile file')
            s=regular(path)
            total+=s.st_size
            check(total<=512*1024*1024 and len(items)<8192,'unexpected profile size')
            b=path.read_bytes()
            check(len(b)==s.st_size and s.st_size>0,'incomplete profile data')
            if name.endswith('.json'):
                check(isinstance(json.loads(b.decode('utf-8-sig')), (dict,list)), 'unexpected JSON')
            items[str(rel)]=hashlib.sha256(b).hexdigest()
    # New accounts start empty. Never hydrate this directory from solo progress.
    return items


def guard_slots(before,after):
    # A missing established slot or a missing co-op registry requires recovery.
    critical={k for k in before if re.fullmatch(r"[0-9]+/(?:user[0-9]+[.]dat|shared[.]dat|ssmp/coop-saves[.]json)",k)}
    check(critical<=after.keys() and (not before or bool(after)), "missing prior co-op progress")

def digest(items):
    return hashlib.sha256(json.dumps(items,sort_keys=True).encode()).hexdigest()


def copy_tree(src,dst,account,expected):
    check(not os.path.lexists(dst) and dst.parent.resolve()==dst.parent,'profile destination occupied')
    private(dst.parent)
    check(inspect(src,account)==expected,'profile source changed')
    dst.mkdir(mode=0o700)
    for rel in sorted(expected):
        f=src/rel
        regular(f)
        dest=dst/rel
        dest.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
        with dest.open('xb') as out:
            out.write(f.read_bytes())
            out.flush()
            os.fsync(out.fileno())
        check(not dest.samefile(f),'linked profile file')
        os.utime(dest,ns=(f.stat().st_mtime_ns,)*2)
    check(inspect(dst,account)==expected and inspect(src,account)==expected,'profile copy changed')


def current(account):
    private(STORE)
    pointer=STORE/'current.json'
    regular(pointer,512)
    data=json.loads(pointer.read_bytes())
    name=data['generation']
    check(re.fullmatch(r'g-[0-9]{19}',name) and set(data)=={'generation','digest'},'bad profile pointer')
    source=STORE/name
    items=inspect(source,account)
    check(digest(items)==data['digest'],'generation changed')
    return source,items


def commit(source,account,previous,verify):
    # Generation directories are never reused or modified. Only replace a small pointer.
    items=inspect(source,account)
    if previous is not None:
        check(current(account)==previous,'current co-op progress changed')
        guard_slots(previous[1],items)
        if previous[1]==items:
            verify()
            return False
    else:
        check(not os.path.lexists(STORE/'current.json'),'initial profile already exists')
    dest=STORE/('g-'+str(time.time_ns()))
    copy_tree(source,dest,account,items)
    if previous is not None:check(current(account)==previous,'co-op changed during commit')
    verify()
    atomic(STORE/'current.json',json.dumps(dict(generation=dest.name,digest=digest(items))).encode())
    check(current(account)==(dest,items),'progress verification failed')
    return True
