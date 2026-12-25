# Only after the owner said yes, and with them at the Mac: a new Voyage Advance costs the two Mac switches. End jarvis.py first, it starts the hands again by itself.
# the new Voyage Advance takes the place of the old one, which is kept in build/before
set -e
P=/Users/voyagefilmmakers/Downloads/voyage-dive; N=$P/.claude/worktrees/next; cd "$P"
which() { plutil -extract CFBundleShortVersionString raw "$1/Contents/Info.plist"; }
codesign --verify --strict "$N/Voyage Advance.app"
[ "$(plutil -extract VoyageEars raw "$N/Voyage Advance.app/Contents/Info.plist")" = "$(codesign -d -r- Jarvis.app 2>&1 | sed -n 's/^.*designated => //p')" ] || { echo "the ears do not fit"; exit 1; }
mkdir -p build/before; rm -rf "build/Voyage Advance.app"; cp -R "$N/Voyage Advance.app" build/; codesign --verify --strict "build/Voyage Advance.app"     # whole before the old one goes
for p in $(pgrep -f "$P/Voyage Advance.app/Contents/MacOS/VoyageAdvance"); do kill $p; done; sleep 1
mv "Voyage Advance.app" "build/before/Voyage Advance $(which "Voyage Advance.app") $(date +%H%M%S).app"; mv "build/Voyage Advance.app" .
codesign --verify --strict "Voyage Advance.app" && echo "new hands in place: $(which "Voyage Advance.app")"
