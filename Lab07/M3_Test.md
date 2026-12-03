python3 -m py_compile exercises/conflicts.py

TEST_CLEARANCE=1 TASK2_PLANNER=exercises \
python3 -m unittest tests.test_conflicts.SplitTests -v

TEST_CLEARANCE=1 make check PART=split

mkdir -p results

set -o pipefail

TEST_CLEARANCE=1 TASK2_PLANNER=exercises \
python3 -m unittest tests.test_conflicts -v 2>&1 \
| tee results/M3_conflict_split_test.log

make branches PART=split

xdg-open results/independent_branches.html
