python3 -m py_compile exercises/conflicts.py

make baseline

xdg-open results/independent.html

TEST_CLEARANCE=1 make check PART=detect

mkdir -p results

set -o pipefail

TEST_CLEARANCE=1 TASK2_PLANNER=exercises \
python3 -m unittest \
tests.test_conflicts.ConflictTests -v 2>&1 \
| tee results/M2_conflict_detection_test.log

make branches PART=detect

xdg-open results/independent_branches.html
