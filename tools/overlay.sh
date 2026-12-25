# main becomes the tested version, and the new overlay app takes the place of the old one, which is kept in build/before
set -e
P=/Users/voyagefilmmakers/Downloads/voyage-dive; N=$P/.claude/worktrees/next; cd "$P"
[ -z "$(git status --short)" ] || { echo "main has open changes"; exit 1; }
[ "$(git rev-parse --abbrev-ref HEAD)" = main ] || { echo "not on main"; exit 1; }
git merge --ff-only next | tail -1
mkdir -p build/before; mv "Voyage Stage.app" "build/before/Voyage Stage $(date +%H%M%S).app"; cp -R "$N/Voyage Stage.app" .; codesign --verify --strict "Voyage Stage.app" && echo "overlay in place"
git log -1 --format='%h %s'
