#!/bin/bash
# Fischer26MEDEVAC V5 casevac UGV
# RIGHTS OWNER: Fischer Ventures EOOD, Bulgaria. Copyright (c) 2026 Fischer Ventures EOOD. All rights reserved.
# INVENTOR AND DESIGNER: Jan Fischer.
# All rights in this document, in the vehicle design it describes and in the software of this package belong to
# Fischer Ventures EOOD. No reproduction, disclosure, manufacture or use without written permission of Fischer Ventures EOOD.
#
# Regenerates everything and assembles the delivery folder and zip.
# Delivered file names carry the prefix "Fischer26MEDEVAC V".
set -e
cd "$(dirname "$0")"
ROOT=$(pwd)
# Naming standard: package "Fischer26MEDEVAC V<revision>", documents "Fischer26MEDEVAC - <Title>".
PKG="Fischer26MEDEVAC V5"
PFX="Fischer26MEDEVAC"
OUT="$ROOT/../$PKG"

# 0. rights-and-inventorship block in every document and script (idempotent)
python3 tools_apply_rights.py >/dev/null
# 1. model chain
( cd model && python3 calc.py >/dev/null && python3 structural.py >/dev/null && python3 electrical.py >/dev/null && python3 mast.py >/dev/null && { [ -f plate_fe.py ] && python3 plate_fe.py >/dev/null || true; } && { [ -f blast_sdof.py ] && python3 blast_sdof.py >/dev/null || true; } )
# 2. proofs (report written even when claims fail; failures are listed, not hidden)
python3 model/proofs.py > model/proofs_console.txt 2>&1 || true
python3 model/audit_crosscheck.py > model/audit_console.txt 2>&1 || true
# 3. drawings and CAD
( cd drawings && python3 drawings.py >/dev/null && for f in GA_side GA_plan GA_section; do rsvg-convert -w 1600 $f.svg -o $f.png; done )
( cd cad && python3 build_cad.py >/dev/null 2>&1 )
# 4. documents
./build_docs.sh >/dev/null 2>&1

# 5. delivery folder
rm -rf "$OUT"; mkdir -p "$OUT/Documents" "$OUT/Drawings" "$OUT/CAD" "$OUT/Source"
title() { echo "$1" | sed -E 's/^([0-9]+)_/\1 /; s/_/ /g'; }
for f in docs/pdf/*.pdf; do
  b=$(basename "$f" .pdf)
  case "$b" in
    Fischer26MEDEVAC_V5_complete) cp "$f" "$OUT/$PFX - Complete Engineering Package.pdf" ;;
    00_README) cp "$f" "$OUT/$PFX - 00 README.pdf" ;;
    *) cp "$f" "$OUT/Documents/$PFX - $(title "$b").pdf" ;;
  esac
done
for v in side plan section; do
  cp drawings/GA_$v.svg "$OUT/Drawings/$PFX - GA $v.svg"
  cp drawings/GA_$v.png "$OUT/Drawings/$PFX - GA $v.png"
done
cp cad/assembly_iso.png "$OUT/Drawings/$PFX - CAD assembly isometric.png"
cp -r cad/step "$OUT/CAD/STEP"; cp -r cad/dxf "$OUT/CAD/DXF"
cp cad/plate_schedule.csv "$OUT/CAD/$PFX - plate schedule.csv"
cp model/bom.csv "$OUT/$PFX - bill of materials.csv"
cp model/proofs_report.json "$OUT/$PFX - proofs report.json"
cp model/proofs_console.txt "$OUT/$PFX - proofs results.txt"
cp LICENSE_PROPRIETARY.txt "$OUT/$PFX - LICENSE PROPRIETARY.txt"
# full regenerable source tree (scripts keep their names: the chain calls them by name)
tar --exclude='./docs/pdf' --exclude='__pycache__' --exclude='*.pyc' -cf - . | tar -xf - -C "$OUT/Source/"

cd "$OUT/.."
rm -f "$PKG.zip"
zip -qr "$PKG.zip" "$PKG"
echo "$OUT.zip"
