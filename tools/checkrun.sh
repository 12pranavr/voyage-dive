# checkrun.sh REF OUT: every check on a copy of that version, so that the work can go on meanwhile
R=/Users/voyagefilmmakers/Downloads/voyage-dive; D=$(mktemp -d "${TMPDIR:-/tmp}/checkrun.XXXXXX") || exit 1
git -C "$R" archive "$1" | tar -x -C "$D" && { [ -d "$D/bin" ] || cp -R "$R/bin" "$D/bin"; } && ( cd "$D" && sh checks/all.sh ) > "$2" 2>&1
echo "version $1 in $D" >> "$2"
