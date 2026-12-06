#!/bin/sh
# Apply this package's engine patches to a clean Basalt checkout.
#   sh tools/apply-patches.sh /path/to/basalt          # 001-003 (003 is optional in practice)
#   sh tools/apply-patches.sh /path/to/basalt --all    # also 004 (converter) and 005 (research)
set -eu
target=${1:-}
mode=${2:-}
[ -n "$target" ] || { echo "usage: $0 /path/to/basalt [--all]" >&2; exit 2; }
here=$(cd "$(dirname "$0")" && pwd)
[ -f "$target/CMakeLists.txt" ] || { echo "$target does not look like the Basalt tree (no CMakeLists.txt)" >&2; exit 2; }
list="$here/../patches/001-grammar-control-tokens.patch $here/../patches/002-grammar-nested-key-order.patch $here/../patches/003-host-memory-thresholds.patch"
[ "$mode" = "--all" ] && list="$list $here/../patches/004-converter-mtp-widths.patch $here/../patches/005-phase-aware-sampling.patch"
cd "$target"
for patch_file in $list; do
    [ -f "$patch_file" ] || { echo "missing $patch_file" >&2; exit 1; }
    printf 'checking %s ... ' "$(basename "$patch_file")"
    if git apply --check "$patch_file" 2>/dev/null; then
        git apply "$patch_file"; echo applied
    elif git apply --reverse --check "$patch_file" 2>/dev/null; then
        echo "already applied, skipped"
    else
        echo "FAILED (tree is not the base commit, or conflicts)"; exit 1
    fi
done
echo "done; now build with -DCMAKE_CUDA_ARCHITECTURES=89 -DBASALT_MODELS=qwen4exp"
