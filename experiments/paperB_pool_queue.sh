#!/bin/bash
# Resumable: finished replay chunks are skipped.
cd "$(dirname "$0")/.."
until python manet/pool.py replay --H 900 --procs 4 >> results/paperB/pool_replay.log 2>&1; do sleep 5; done
python manet/pool.py finalise --H 900 >> results/paperB/pool_replay.log 2>&1
echo POOL2_DONE >> results/paperB/pool_replay.log
