#!/bin/sh
# ./all.sh LINE.json BVMAP_CACHE PHOTO_CACHE : everything in ground/ but the materials (mats.py)
cd "$(dirname "$0")"; PY=${PY:-python3}; $PY build.py $1 $2 ../../ground && $PY facade.py ../../plateau/名古屋.glb /tmp/ng/plan.pkl ../../ground && $PY light.py /tmp/ng/plan.pkl /tmp/ng/bld.pkl $3 ../../ground
