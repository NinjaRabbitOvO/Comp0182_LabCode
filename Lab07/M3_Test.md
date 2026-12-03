python3 -m py_compile exercises/conflicts.py

TEST_CLEARANCE=1 TASK2_PLANNER=exercises \
python3 -m unittest tests.test_conflicts.SplitTests -v

TEST_CLEARANCE=1 make check PART=split
