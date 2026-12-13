"""Build this source tree in a fresh local folder using pinned packages, without installing or publishing."""
import argparse
import os
from pathlib import Path
import subprocess
import sys
import hashlib

REVISION='24d6ac392aa131c56204f951ce37648451d46326'
ROOT=Path(__file__).resolve().parents[1]

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('dotnet', type=Path, help='Path to an isolated .NET 11.0.101 dotnet executable')
    parser.add_argument('work', type=Path, help='New private folder outside this source directory')
    args=parser.parse_args()
    os.umask(0o077)
    sdk=args.dotnet.resolve(strict=True)
    work=args.work.resolve()
    if work.is_relative_to(ROOT) or not sdk.is_file() or work.exists() or not work.parent.is_dir():
        parser.error('Use a fresh directory outside the source tree and an existing SDK')
    work.mkdir(mode=0o700)
    for sub in ('cli','packages','http','tmp','plugins','home'):
        (work/sub).mkdir(mode=0o700)
    env={key:os.environ[key] for key in ('SYSTEMROOT','WINDIR','COMSPEC','PATHEXT') if key in os.environ}
    env.update(PATH=str(sdk.parent)+os.pathsep+os.defpath, HOME=str(work/'home'),
               DOTNET_ROOT=str(sdk.parent), DOTNET_CLI_HOME=str(work/'cli'),
               DOTNET_MULTILEVEL_LOOKUP='0', DOTNET_CLI_TELEMETRY_OPTOUT='1', DOTNET_NOLOGO='1',
               DOTNET_GENERATE_ASPNET_CERTIFICATE='false', DOTNET_CLI_WORKLOAD_UPDATE_NOTIFY_DISABLE='1',
               NUGET_PACKAGES=str(work/'packages'), NUGET_HTTP_CACHE_PATH=str(work/'http'),
               NUGET_PLUGINS_CACHE_PATH=str(work/'plugins'), CI='true', MSBUILDDISABLENODEREUSE='1',
               TMPDIR=str(work/'tmp'), TEMP=str(work/'tmp'), TMP=str(work/'tmp'))
    if subprocess.check_output([sdk,'--version'],env=env,cwd=work,text=True).strip()!='11.0.101':
        parser.error('Use the tested SDK 11.0.101')
    for name,flags in [('stock',['--stock']),('mac',[])]:
        directory=work/name
        subprocess.run([sys.executable,'-I','-B','-S',ROOT/'Mac/prepare_source.py',directory,
                        '--windows-eol',*flags],cwd=work,env=env,check=True)
        project=directory/'SSMP'
        lock=project/'packages.lock.json'
        original=lock.read_bytes()
        if (project/'LocalBuildProperties.props').exists():
            raise SystemExit('Local deployment configuration must be absent')
        for command in (
            ['restore','SSMP/SSMP.csproj','--configfile','SSMP/nuget.config','--locked-mode','--no-http-cache','-v:minimal'],
            ['build','SSMP/SSMP.csproj','--no-restore','-c','Release','-p:LangVersion=preview',
             '-p:SourceRevisionId='+REVISION,'-p:NuGetPackageRoot='+str(work/'packages')+os.sep,
             '-t:Rebuild','-tl:off','-v:minimal','--disable-build-servers','-p:EmitCompilerGeneratedFiles=true']):
            subprocess.run([sdk,*command],cwd=directory,env=env,check=True)
            if lock.read_bytes()!=original:
                raise SystemExit('Lockfile changed')
        output=directory/'bin/Release/netstandard2.1/SSMP.dll'
        print(name,hashlib.sha256(output.read_bytes()).hexdigest(),flush=True)

if __name__=='__main__':
    main()
