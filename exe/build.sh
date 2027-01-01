#!/bin/bash
# Baut DerGelbeSalon.exe aus dem Stand von HEAD. Aufruf: bash exe/build.sh
set -e; cd "$(dirname "$0")"; W=$(git rev-parse --show-toplevel)
rm -rf game dist; mkdir game; git -C "$W" archive HEAD adventure | tar -x -C game --strip-components=1
python3 - "$W" <<'P'
import subprocess,json,sys
w=sys.argv[1]
sha=subprocess.check_output(['git','-C',w,'rev-parse','HEAD:adventure'],text=True).strip()
d={}
for l in subprocess.check_output(['git','-C',w,'-c','core.quotepath=off','ls-tree','-r','HEAD:adventure'],text=True).splitlines():
    a,p=l.split('\t',1); d[p]=a.split()[2]
json.dump({'sha':sha,'dateien':d},open('tree.json','w'))
print('Grundstand',sha[:7],len(d),'Dateien')
P
npx electron-builder --win nsis --x64
ls -la dist/*.exe
