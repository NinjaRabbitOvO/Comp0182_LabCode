# ======================================================
# M3 - Conflict Splitting
# ======================================================

def conflict_to_constraint(
    conflict: Conflict,
) -> tuple[AgentRule, AgentRule]:

    """Convert a conflict into two independent CBS rules."""

    # --------------------------------------------------
    # 1. Validate the conflict record
    # --------------------------------------------------

    validate_conflict(conflict)

    agent_a, agent_b = conflict.agents

    step = conflict.step

    cells = conflict.cells

    # --------------------------------------------------
    # 2. Vertex conflict
    # --------------------------------------------------

    if conflict.kind == "vertex":

        cell = cells[0]

        return (
            (
                agent_a,
                VertexConstraint(cell, step),
            ),
            (
                agent_b,
                VertexConstraint(cell, step),
            ),
        )

    # --------------------------------------------------
    # 3. Edge conflict
    # --------------------------------------------------

    if conflict.kind == "edge":

        a0, a1 = cells

        return (
            (
                agent_a,
                EdgeConstraint(a0, a1, step),
            ),
            (
                agent_b,
                EdgeConstraint(a1, a0, step),
            ),
        )

    # --------------------------------------------------
    # 4. Cross and clearance conflicts
    # --------------------------------------------------

    if conflict.kind in ("cross", "clearance"):

        a0, a1, b0, b1 = cells

        # ==============================================
        # 4.1 Initial-position clearance conflict
        # ==============================================

        if step == 0:

            return (
                (
                    agent_a,
                    VertexConstraint(a0, 0),
                ),
                (
                    agent_b,
                    VertexConstraint(b0, 0),
                ),
            )

        # ==============================================
        # 4.2 Movement-related conflict
        # ==============================================

        return (
            (
                agent_a,
                EdgeConstraint(a0, a1, step),
            ),
            (
                agent_b,
                EdgeConstraint(b0, b1, step),
            ),
        )

    # --------------------------------------------------
    # 5. Unsupported conflict type
    # --------------------------------------------------

    raise ValueError(
        f"Unsupported conflict type: {conflict.kind}"
    )
