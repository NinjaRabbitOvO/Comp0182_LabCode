pwd
ls

python3 -m py_compile exercises/space_time_astar.py

make check PART=space_time

TASK2_PLANNER=exercises python3 -m unittest \
    tests.test_space_time -v

mkdir -p results

set -o pipefail

TASK2_PLANNER=exercises python3 -m unittest \
    tests.test_space_time -v 2>&1 \
    | tee results/M1_space_time_test.log
    
