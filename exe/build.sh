#!/bin/bash
# Baut DerGelbeSalon-Setup.exe aus dem Stand von HEAD (oder dem Stand in $1). Aufruf: bash exe/build.sh
set -e; cd "$(dirname "$0")"; W=$(git rev-parse --show-toplevel); REF=${1:-HEAD}
rm -rf game dist; mkdir game; git -C "$W" archive "$REF" adventure audio | tar -x -C game
python3 - "$W" "$REF" <<'P'
import subprocess,json,sys
w,ref=sys.argv[1],sys.argv[2]; sha={}; d={}
for o in ('adventure','audio'):
    sha[o]=subprocess.check_output(['git','-C',w,'rev-parse',ref+':'+o],text=True).strip()
    for l in subprocess.check_output(['git','-C',w,'-c','core.quotepath=off','ls-tree','-r',ref+':'+o],text=True).splitlines():
        a,p=l.split('\t',1); d[o+'/'+p]=a.split()[2]
huelle=subprocess.check_output(['git','-C',w,'rev-parse',ref+':exe/huelle'],text=True).strip()
json.dump({'sha':sha,'dateien':d,'huelle':huelle},open('tree.json','w'))
print('Grundstand',sha,len(d),'Dateien')
P
[ "$2" = "nurdaten" ] && exit 0
npx electron-builder --win dir --x64 || true   # NSIS-Ziel von electron-builder braucht Wine; der Installer entsteht mit makensis (apt-get install nsis)
makensis -V2 setup.nsi
ls -la dist/*.exe
