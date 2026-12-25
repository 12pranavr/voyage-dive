#!/bin/zsh
# tools/overlay.sh NEW.app: the new overlay app takes the place of the old one, which is kept in build/before. It only draws and holds no permission, so nobody has to allow anything again.
# Then the running one ends, and jarvis.py opens the new one by itself. Build it in another worktree with ./build-app stage.
set -e
N=${1:A}; cd "$(dirname "$0")/.."
[ -d "$N" ] || { echo "which app? tools/overlay.sh /path/Voyage Stage.app"; exit 1 }
[ "$N" != "$PWD/Voyage Stage.app" ] || { echo "that is the one that is here already"; exit 1 }
codesign --verify --strict "$N"
mkdir -p build/before; mv "Voyage Stage.app" "build/before/Voyage Stage $(date +%H%M%S).app"; cp -R "$N" "Voyage Stage.app"; codesign --verify --strict "Voyage Stage.app" && echo "the new overlay is in place"
/usr/bin/python3 -I - <<'END'
import os, socket
s = socket.socket(socket.AF_UNIX); s.settimeout(3)
try: s.connect(os.path.expanduser('~/Library/Application Support/VoyageDive/stage.sock')); s.sendall(b'{"id":1,"op":"quit"}\n'); s.recv(200); print('the old one has ended')
except OSError: print('none was running')
END
