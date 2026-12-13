"""Read-only Steam checks. Only the numeric public application/build constants are distributed."""
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import time

from profiles import check, regular, SUB

APP = '1030300'
BUILD = '27278562'
TITLE = 'Hollow Knight Silksong'
KEY = ('software','valve','steam','apps',APP)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def lines(path):
    regular(path,64*1024*1024)
    with path.open(encoding='utf-8', errors='replace') as f:
        yield from f


def fields(path):
    stack=[]
    key=None
    for line in lines(path):
        line=line.strip()
        if not line or line.startswith('//'):continue
        if line=='{':
            check(key is not None,'Malformed Steam block')
            stack.append(key)
            key=None
        elif line=='}':
            check(stack and key is None,'Malformed Steam braces')
            stack.pop()
        else:
            parts=re.findall(r'"((?:[^"\\]|\\.)*)"',line)
            check(key is None and len(parts) in (1,2),'Unsupported Steam preference format')
            if len(parts)==1:key=parts[0].casefold()
            else:yield tuple(stack)+(parts[0].casefold(),),parts[1]
    check(not stack and key is None,'Truncated Steam data')


def fresh(event):
    return -1<=time.time()-time.mktime(time.strptime(event[:21],'[%Y-%m-%d %H:%M:%S]'))<=90


EXIT='Starting sync (AC Exit,Sync Disabled,)'
LAUNCH='Starting sync (AC Launch,Sync Disabled,)'
INIT='Starting sync (init,)'
EVAL='Starting sync (eval,)'
USER='AutoCloud checking local state for user '
SYNCED=re.compile(r"Currently already synced to global change number '[0-9]+', should be nothing to download")
CACHE=re.compile(r"YldWriteCacheDirectoryToFile - saved to '.+'")
CLOUD_ROW=re.compile(r'\[(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d)\] (?:\[U:1:([0-9]+)\] )?\[AppID '+APP+r'\][ \t]+([^\x00\r\n]+)\n')
UNSAFE=re.compile(r'conflict|pending|fail|error|cancel|offline|logged out|signed out|transfer|'
                  r'upload|downloading|downloaded|download queued|syncing|sync disabled by|'
                  r'out of sync|silk-p2-|JadeCoopRC\d+|SilksongJade|[\x00\ufffd]',re.I)


def scan(events,launch=False,account=None):
    """Validate every phase since the most recent exit. No fallback across a bad phase."""
    # Do not ignore init/eval records. Require their own positive completions,
    # same local account and an explicit prior disabled exit, including on setup.
    exits=[i for i,x in enumerate(events) if '] Starting sync (AC Exit,' in x]
    check(exits,'No prior disabled Steam exit')
    phases=[]
    last=None
    for line in events[exits[-1]:]:
        match=CLOUD_ROW.fullmatch(line)
        check(match is not None,'Malformed Silksong Cloud record')
        stamp,owner,message=match.groups()
        check(owner is None or (account is not None and owner==account),'Unexpected Cloud record owner')
        tick=time.mktime(time.strptime(stamp,'%Y-%m-%d %H:%M:%S'))
        check((last is None or tick>=last) and tick<=time.time()+2,'Unordered Steam history')
        last=tick
        check(not UNSAFE.search(message),'Review Cloud history')
        if message.startswith('Starting sync'):
            check(message in (EXIT,INIT,EVAL,LAUNCH),'Unsupported Cloud operation')
            phases.append((message,line,[]))
        else:
            check(phases,'Missing Cloud start')
            phases[-1][2].append(message)
    check(phases and phases[0][0]==EXIT,'Need an explicit disabled Steam exit')
    exit_rows=phases[0][2]
    check(exit_rows.count('AutoCloud complete')==1,'Need a completed previous Steam exit')
    for row in exit_rows:
        check(row=='AutoCloud complete' or row.startswith((
            'Running AutoCloud on exit. Looking for new and updated files','Evaluating rule ',
            'Found ','Persisting file ','Skipping un-modified file ')) or
            SYNCED.fullmatch(row) or CACHE.fullmatch(row),'Unexpected exit activity')
    actions=phases[1:]
    if launch:
        check(actions and actions[-1][0]==LAUNCH and fresh(actions[-1][1]),
              'Missing fresh disabled launch scan')
    waiting=False
    identity=account
    for index,(action,_,rows) in enumerate(actions):
        check(action in (INIT,EVAL) or (launch and action==LAUNCH and index==len(actions)-1),
              'Unexpected Cloud operation between exit and launch')
        check(rows and rows[0].startswith(USER),'Missing Steam user in Cloud check')
        who=rows[0][len(USER):]
        if identity is None:identity=who
        check(who.isascii() and who.isdecimal() and identity==who,'Cloud account changed')
        if action==INIT:
            check(not waiting and rows[1:]==['Init cache request complete'],'Incomplete Cloud initialization')
            waiting=True
            continue
        if action==LAUNCH:
            check(not waiting,'Missing evaluation after initialization')
        body=[x for x in rows[1:] if not CACHE.fullmatch(x)]
        check(len(body)>=2 and SYNCED.fullmatch(body[0]),'Steam did not confirm synchronized files')
        if action==EVAL:
            check(body[-1]=='Eval complete' and all(x.startswith('File is in sync ') for x in body[1:-1]),
                  'Incomplete or unexpected Cloud evaluation')
            waiting=False
        else:
            check(re.fullmatch(r'AutoCloud done\. Watching [0-9]+ files?',body[-1]) and all(
                x.startswith('Watching file ') or x=='Running AutoCloud on launch. Looking for existing files to watch:'
                for x in body[1:-1]),'Incomplete disabled Cloud launch')
    check(not waiting,'Missing evaluation after initialization')
    return True


def stamp(path):
    info=path.lstat()
    return info.st_dev,info.st_ino,info.st_mtime_ns,info.st_ctime_ns,info.st_size


def safe_directory(path):
    check(path.is_dir() and path.resolve()==path and path.stat().st_uid==os.getuid(),
          'Unsafe Steam directory')


class Steam:
    def __init__(self,home,kit):
        self.home=home
        self.support=home/'Library/Application Support'
        self.steam=self.support/'Steam'
        self.apps=self.steam/'steamapps'
        self.game=self.apps/'common'/TITLE
        self.bundle=self.game/(TITLE+'.app')
        self.kit=kit
        self.option='"'+str(kit/'Play')+'" %command%'
        self.solo=home/SUB

    def registration(self):
        safe_directory(self.apps)
        safe_directory(self.bundle)
        libraries={}
        matches=[]
        for key,value in fields(self.apps/'libraryfolders.vdf'):
            if len(key)<3 or key[0]!='libraryfolders':continue
            if key[2:]==('path',):
                check(key[1] not in libraries,'Duplicate Steam library')
                libraries[key[1]]=value
            if key[2:]==('apps',APP):matches.append(key[1])
        check(len(matches)==1 and libraries.get(matches[0])==str(self.steam),'Require default Steam library')
        required={'appid':APP,'buildid':BUILD,'targetbuildid':BUILD,'installdir':TITLE}
        found=[(k[1],v) for k,v in fields(self.apps/('appmanifest_'+APP+'.acf'))
               if len(k)==2 and k[0]=='appstate' and k[1] in required]
        check(len(found)==len(required) and dict(found)==required,'Unqualified Silksong build')

    def preferences(self,installed):
        users=self.steam/'userdata'
        safe_directory(users)
        caches=[]
        for u in users.iterdir():
            if not u.name.isdecimal():continue
            safe_directory(u)
            if os.path.lexists(u/APP/'remotecache.vdf'):caches.append(u)
        # Read preferences only for the one account with this title's cache.
        # Current Steam Cloud records must agree with that identity as well.
        check(len(caches)==1,'Missing or ambiguous Steam account')
        user=caches[0]
        prefix=('userlocalconfigstore',)+KEY
        values=[(p[len(prefix):],v) for p,v in fields(user/'config/localconfig.vdf')
                if p[:len(prefix)]==prefix]
        check(values,'Missing Steam profile for this title')
        regular(user/APP/'remotecache.vdf',64*1024*1024)
        shared=user/'7/remote/sharedconfig.vdf'
        original=stamp(shared)
        enabled=[v for p,v in fields(shared) if p==('userroamingconfigstore',)+KEY+('cloudenabled',)]
        sync=[v.casefold() for k,v in values if k==('cloud','last_sync_state')]
        options=[v for k,v in values if k==('launchoptions',)]
        check(enabled==['0'] and sync==['synchronized'] and stamp(shared)==original,
              'Silksong Cloud must be off with no pending sync')
        if installed:
            check(options==[json.dumps(self.option,ensure_ascii=False)[1:-1]],'Unexpected Launch Options')
        else:
            check(options in ([],['']),'Existing Launch Options are protected')
        # Do not trust a save marker from another Steam account. A fresh profile
        # need not have any prior solo slot or Cloud marker.
        if os.path.lexists(self.solo):
            safe_directory(self.solo)
            for item in self.solo.iterdir():
                if item.name.isdecimal():
                    check(item.name==user.name,'Multiple solo accounts')
                    safe_directory(item)
        return user.name,original

    def cloud(self):
        return [x for x in lines(self.steam/'logs/cloud_log.txt') if '[AppID '+APP+']' in x]

    def dispatch(self,argv,env):
        check(argv==[str(self.bundle)] and env.get('SteamAppId')==APP and
              env.get('SteamGameId')==APP,'Use the original Steam Play button without extra arguments')
        check(subprocess.run(['/usr/bin/pgrep','-a','-x','-u',str(os.getuid()),'steam_osx'],
              stdout=subprocess.DEVNULL).returncode==0,'Steam unavailable')
        expected=(f'AppID {APP} adding PID {os.getpid()} as a tracked process '
                  + '""'+str(self.kit/'Play')+'" '+chr(39)+str(self.bundle)+chr(39)+'"')
        deadline=time.monotonic()+6
        while True:
            latest=''
            for line in lines(self.steam/'logs/gameprocess_log.txt'):
                if 'AppID '+APP+' adding PID ' in line and 'as a tracked process' in line:latest=line
            if latest.rstrip().endswith(expected) and fresh(latest):return
            check(time.monotonic()<deadline,'Steam command or PID not recognized')
            time.sleep(.25)

    def protected(self):
        # Metadata plus Steam's marker digest only. No solo slot content or identifiers exported.
        records=[]
        for root in (self.game,self.solo,self.support/'Cogfly/profiles',self.support/'Cogfly/settings.json',
                     self.home/'Library/Logs/Team Cherry'/TITLE,
                     self.home/'Library/Preferences/unity.Team-Cherry.Silksong.plist'):
            if not os.path.lexists(root):continue
            stack=[root]
            while stack:
                p=stack.pop()
                s=p.lstat()
                if stat.S_ISDIR(s.st_mode):
                    stack.extend(p.iterdir())
                if root==self.solo:
                    check(not stat.S_ISLNK(s.st_mode),'Linked solo path')
                change=s.st_mtime_ns
                if root==self.solo and p.name=='steam_autocloud.vdf':
                    # Steam touches the marker even on disabled Cloud scans.
                    check(p.parent.parent==root and p.parent.name.isdecimal(),'Misplaced Cloud marker')
                    regular(p,4096)
                    change=sha(p.read_bytes())
                records.append((str(p),s.st_dev,s.st_ino,s.st_size,s.st_mode,change))
        return sha(repr(sorted(records)).encode())

    def begin(self,account_pin,argv,env):
        self.dispatch(argv,env)
        self.registration()
        account,stamp_before=self.preferences(True)
        check(sha(account.encode())==account_pin,'Steam profile mismatch')
        history=self.cloud()
        scan(history,launch=True,account=account)
        before=self.protected()
        def verify():
            self.registration()
            check(self.preferences(True)==(account,stamp_before) and self.cloud()==history,
                  'Steam or Cloud state changed')
            check(self.protected()==before,'Protected paths changed')
        verify()
        return account,verify
