#!/bin/bash
# Paper B master queue (resumable; every step skips finished work). Run with: nohup bash experiments/paperB_queue.sh &
cd "$(dirname "$0")/.."
R=results/paperB
L=$R/queue.log
log(){ echo "$(date -u +%FT%TZ) $*" >> $L; }
until grep -q POOL2_DONE $R/pool_replay.log 2>/dev/null; do bash experiments/paperB_pool_queue.sh; sleep 5; done
[ -f $R/rl_stats.json ] || { log rlstats; python manet/rlstats.py >> $L 2>&1; }
run_design(){ # algo-name comm seed
  f=$R/design_$1_s$3.json
  until [ -f $f ]; do log "design $1 s$3"; python manet/design.py --comm $2 --seed $3 >> $R/design_$1_s$3.out 2>&1 || sleep 10; done
}
run_design mabilina free 0
# DRL training: 6 kinds x 3 seeds, 4 in parallel
log "drl training"
for s in 0 1 2; do for k in IDQN PressLight FRAP MPLight CoLight MA2C; do echo "$k $s"; done; done | \
  xargs -P 4 -L 1 bash -c 'until python manet/train.py $0 --seed $1 >> results/paperB/drl/train_$0_$1.log 2>&1; do sleep 10; done'
run_design mabilina free 1
run_design mabilina free 2
run_design mabilina-nocomm none 0
run_design mabilina-fullcomm full 0
log "evaluation"
until python experiments/paperB_eval.py --procs 4 >> $R/eval.log 2>&1; do sleep 10; done
log QUEUE_DONE
