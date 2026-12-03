"""Conflict-Based Search for multi-agent path planning."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from exercises.conflicts import AgentRule

from exercises.supplied.constraints import (
    VertexConstraint,
    EdgeConstraint,
)

from exercises.supplied.grid import (
    Cell,
    Grid,
    checked_grid,
)

from exercises.supplied.paths import (
    Path,
    check_separation,
    sum_of_costs,
)

from exercises.supplied.planner_api import (
    validate_problem,
    plan_agent,
)

if TYPE_CHECKING:
    from nav2_msgs.msg import Costmap


# ======================================================
# 1. CBS Search Node
# ======================================================

@dataclass
class CBSNode:

    """A candidate schedule and its accumulated constraints."""

    paths: dict[str, Path]

    constraints: frozenset[AgentRule]

    @property
    def cost(self) -> int:

        """Total moves and waits until final arrival."""

        return sum_of_costs(self.paths)


# ======================================================
# 2. Conflict-Based Search
# ======================================================

@dataclass
class CBS:

    nav2_cost_map: Costmap

    starts: dict[str, Cell]

    goals: dict[str, Cell]

    low_level: Callable[..., Path]

    max_expansions: int = 10000

    min_separation_m: float = 0.0

    grid: Grid = field(init=False)

    # ==================================================
    # 2.1 Input validation
    # ==================================================

    def __post_init__(self):

        self.grid = checked_grid(
            self.nav2_cost_map
        )

        validate_problem(
            self.grid,
            self.starts,
            self.goals,
            self.max_expansions,
        )

        check_separation(
            self.grid.resolution,
            self.min_separation_m,
        )

    # ==================================================
    # M4.1 - Generate the root node
    # ==================================================

    def root_node(self) -> CBSNode | None:

        """Plan an independent path for every robot."""

        paths: dict[str, Path] = {}

        # Deterministic planning order
        for agent in sorted(self.starts):

            path = plan_agent(
                self.low_level,
                self.nav2_cost_map,
                self.grid,
                self.starts[agent],
                self.goals[agent],
            )

            # The root is infeasible if any robot
            # cannot independently reach its goal.
            if not path:
                return None

            paths[agent] = path

        # The root initially has no constraints.
        return CBSNode(
            paths=paths,
            constraints=frozenset(),
        )

    # ==================================================
    # M4.2 - Generate a replanned child node
    # ==================================================

    def replan_child(
        self,
        parent: CBSNode,
        alternative: AgentRule,
    ) -> CBSNode | None:

        """Add one constraint and replan only its robot."""

        # ----------------------------------------------
        # 1. Extract the affected robot and constraint
        # ----------------------------------------------

        agent, constraint = alternative

        if agent not in self.starts:

            raise ValueError(
                f"Unknown agent: {agent}"
            )

        if not isinstance(
            constraint,
            (VertexConstraint, EdgeConstraint),
        ):

            raise ValueError(
                f"Invalid constraint: {constraint}"
            )

        # ----------------------------------------------
        # 2. Inherit all parent constraints
        # ----------------------------------------------

        child_constraints = (
            parent.constraints
            | frozenset({alternative})
        )

        # ----------------------------------------------
        # 3. Collect constraints for the affected robot
        # ----------------------------------------------

        vertices = []

        edges = []

        for owner, rule in child_constraints:

            # Constraints belonging to other robots
            # must not be passed to this robot.
            if owner != agent:
                continue

            if isinstance(rule, VertexConstraint):

                vertices.append(rule)

            elif isinstance(rule, EdgeConstraint):

                edges.append(rule)

        # Deterministic constraint ordering
        vertices.sort(
            key=lambda rule: (
                rule.step,
                rule.cell,
            )
        )

        edges.sort(
            key=lambda rule: (
                rule.step,
                rule.source,
                rule.target,
            )
        )

        # ----------------------------------------------
        # 4. Replan only the constrained robot
        # ----------------------------------------------

        new_path = plan_agent(
            self.low_level,
            self.nav2_cost_map,
            self.grid,
            self.starts[agent],
            self.goals[agent],
            vertices=vertices,
            edges=edges,
        )

        # Discard infeasible child nodes.
        if not new_path:
            return None

        # ----------------------------------------------
        # 5. Preserve the parent and other robot paths
        # ----------------------------------------------

        child_paths = {
            name: path.copy()
            for name, path in parent.paths.items()
        }

        child_paths[agent] = new_path

        # ----------------------------------------------
        # 6. Return the new candidate node
        # ----------------------------------------------

        return CBSNode(
            paths=child_paths,
            constraints=child_constraints,
        )

    # ==================================================
    # M5 - High-level CBS search (Next Stage)
    # ==================================================

    def plan(self) -> dict[str, Path] | None:

        """Search for a conflict-free schedule."""

        raise NotImplementedError(
            "Complete CBS.plan in cbs.py"
        )


# ======================================================
# 3. Public CBS planner interface
# ======================================================

def cbs_plan(
    *,
    nav2_cost_map: Costmap,
    starts: dict[str, Cell],
    goals: dict[str, Cell],
    low_level: Callable[..., Path],
    max_expansions: int = 10000,
    min_separation_m: float = 0.0,
) -> dict[str, Path] | None:

    return CBS(
        nav2_cost_map=nav2_cost_map,
        starts=starts,
        goals=goals,
        low_level=low_level,
        max_expansions=max_expansions,
        min_separation_m=min_separation_m,
    ).plan()
