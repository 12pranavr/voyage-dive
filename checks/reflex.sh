# The reflex on a page in a window far outside the screen, without any permission. reflex.sh [SECONDS for each page] [arena.html, for its click test as well] [SECONDS for that]
cd "$(dirname "$0")/.."; T=$(mktemp -d "${TMPDIR:-/tmp}/reflex.XXXXXX") || exit 1; trap 'rm -rf "$T"' EXIT
{ nice -n 15 swiftc -O -wmo -swift-version 5 -parse-as-library -module-name HandsCore -enable-testing -emit-module -emit-module-path "$T/HandsCore.swiftmodule" -emit-library -static -o "$T/libHandsCore.a" Sources/HandsCore/*.swift &&
  nice -n 15 swiftc -O -wmo -swift-version 5 -parse-as-library -module-name Proof -I "$T" -L "$T" -lHandsCore Sources/VoyageHands/Screen.swift Sources/VoyageHands/Support.swift checks/reflex.swift -o "$T/proof"; } 2> "$T/said" || { cat "$T/said"; exit 1; }
"$T/proof" "${1:-8}" ${2:+"$2"} ${3:+"$3"}
