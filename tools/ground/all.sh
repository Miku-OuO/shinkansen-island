#!/bin/sh
# PLACE=ng ./all.sh LINE.json BVMAP_CACHE PHOTO_CACHE : everything in ground/ for one place but the materials (mats.py)
cd "$(dirname "$0")"; PY=${PY:-python3}; export PLACE=${PLACE:-ng}; case $PLACE in ng) G=名古屋;; tk) G=東京;; esac
$PY build.py $1 $2 ../../ground && $PY facade.py ../../plateau/$G.glb /tmp/$PLACE/plan.pkl ../../ground && $PY light.py /tmp/$PLACE/plan.pkl /tmp/$PLACE/bld.pkl $3 ../../ground
