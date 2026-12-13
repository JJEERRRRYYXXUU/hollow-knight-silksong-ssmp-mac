"""Offline read-only comparison of the stock build to the official Jade release or RC2 plugin.

The retained identity fields differ by compiler/build path. This verifier never
changes them. It rejects any other byte difference for this exact version.
"""
from pathlib import Path
import argparse
import hashlib
import struct
import zipfile

ARCHIVE = 'b45b51296b1134936cefa02b9fb3c4f231487f7dbd72156e600411dbc699e1f3'
OFFICIAL = '83a1b6e0e4828811fec165a5a41bb3d15643237a744a06e16bf3233b027f8052'
GUEST = '8592502bd3eb43883f7c89f3c45089f257a42b4277b37d5a34ee2f2c9aa3e776'
CALL = bytes.fromhex('281b010006')

def expect(test, reason):
    if not test:
        raise SystemExit(reason)

def sha(data):
    return hashlib.sha256(data).hexdigest()

def read(path, maximum):
    expect(path.is_file() and not path.is_symlink() and path.stat().st_size <= maximum,
           'Expected a bounded regular file')
    return path.read_bytes()

def metadata(image):
    # These offsets belong only to the reviewed 0.7.1 CLI layout.
    u32 = lambda pos: struct.unpack_from('<I', image, pos)[0]
    expect(len(image) == 4205056 and u32(60) == 128 and image[128:132] == b'PE\0\0', 'PE header')
    cli = 1502632
    expect(image[cli:cli+4] == b'BSJB' and image[cli+84:cli+90] == b'#GUID\0'
           and cli+u32(cli+76)==3595516 and u32(cli+80)==16, 'Module identifier')
    debug = 4203040
    expect(u32(debug+12)==2 and u32(debug+16)==67 and u32(debug+24)==4203124
           and u32(debug+40)==19 and u32(debug+44)==39 and u32(debug+52)==4203191,
           'Unexpected CodeView or PDB checksum layout')
    expect(image[4203124:4203128]==b'RSDS' and image[4203191:4203198]==b'SHA256\0','Debug signatures')
    expect(image[4203148:4203191].replace(b'\\',b'/') == b'source/obj/Release/netstandard2.1/SSMP.pdb\0',
           'Unrecognized debug path')
    ranges = [('PE timestamp',136,4),('module GUID',3595516,16),('debug stamp',4203044,4),
              ('PDB GUID',4203128,16),('PDB checksum',4203198,32)]
    return {p:key for key,start,size in ranges for p in range(start,start+size)} | {
        p:'path separators' for p in (4203154,4203158,4203166,4203181)}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stock_build',type=Path,help='Stock SSMP.dll built with .NET 11.0.101')
    parser.add_argument('official_zip',type=Path,help='Original v0.7.1 ZIP, opened only for the stock DLL')
    parser.add_argument('--guest',type=Path,help='Optional prepatched DLL from the Mac RC2 ZIP')
    args=parser.parse_args()
    actual=read(args.stock_build,4205056)
    expect(sha(read(args.official_zip,7000000))==ARCHIVE,'Wrong official archive')
    with zipfile.ZipFile(args.official_zip) as z:
        stock=z.read('silksong-coop-mod-0.7.1/SSMP/SSMP.dll')
    expect(sha(stock)==OFFICIAL and stock[2471:2476]==CALL,'Wrong upstream binary')
    known=metadata(stock)
    expect(metadata(actual)==known,'Changed PE layout')
    delta=[n for n,(a,b) in enumerate(zip(actual,stock)) if a!=b]
    expect(all(n in known for n in delta),'Build differs outside the approved identity and debug fields')
    print('Clean stock build SHA-256',sha(actual))
    print('Stock bytes identical',actual==stock)
    print('Differing identity/debug bytes',len(delta))
    adjusted=actual[:2471]+bytes(5)+actual[2476:]
    patched=stock[:2471]+bytes(5)+stock[2476:]
    expect(sha(patched)==GUEST,'Transformation failed')
    expect([i for i,(a,b) in enumerate(zip(adjusted,patched)) if a!=b]==delta,'Change mismatch')
    if args.guest:
        expect(read(args.guest,4205056)==patched,'Guest DLL is different')
        print('Official input transformed to exact supplied guest bytes', True)
    print('Stock rebuild after same five-byte edit identical to RC2',adjusted==patched)
    print('No file was changed.')

if __name__=='__main__':
    main()
