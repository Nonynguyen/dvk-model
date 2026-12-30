#!/bin/bash
# Chay lai toan bo track Thanh: bash a17_run.sh [tex] ; can venv co numpy scipy opencv scikit-image fast-simplification
_d="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"; while [ ! -f "$_d/.dvk_root" ] && [ "$_d" != / ]; do _d="$(dirname "$_d")"; done; . "$_d/moi_truong.sh"
cd "$(dirname "$0")/../.."; export PYTHONUTF8=1; V="${A17_VENV:?dat A17_VENV = python cua venv}"; O="${A17_TMP:?dat A17_TMP = thu muc npz tam}"; B="$DVK_BLENDER"
[ "$1" = tex ] && "$V" models/moi-truong/script/a17_01_texture.py $2
"$V" models/moi-truong/script/a17_01b_ivy.py "$O"; "$V" models/moi-truong/script/a17_02_geom.py "$O" $A17_ONLY | grep -v voxel
"$B" -b --factory-startup --disable-autoexec --python-exit-code 1 -P models/moi-truong/script/a17_03_build.py -- "$O" 2>&1 | grep -E "KIT|Error|line"
python models/moi-truong/script/a17_04_place.py
"$B" -b --factory-startup --disable-autoexec models/moi-truong/blender/CastleKit.blend --python-exit-code 1 -P models/moi-truong/script/a17_06_render.py -- "$PWD/kit/reports/A17/01" $A17_VIEWS 2>&1 | grep -E "RENDER|Error|line"
