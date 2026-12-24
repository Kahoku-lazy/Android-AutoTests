from __future__ import annotations

from pathlib import Path

from engines.ae_harness.workflow.team import TeamResult, TeamRole, run_team
from engines.backend_bridge.reports import REPORT_ROOT
from engines.backend_bridge.workflow.bound_roles import (
    RoleBinding,
    binding_attribution,
    build_bound_agent,
)
from engines.backend_bridge.workflow.cancel import cancel_controls
from engines.backend_bridge.workflow.team_breakdown import run_team_breakdown

__all__ = ["run_bound_team"]


def _team_verdict(text: str) -> dict:
    result = run_team_breakdown(text)
    passed = bool(result.get("passed"))
    reason = str(result.get("reason") or "").strip()
    verdict = "通过" if passed else (f"未通过：{reason}" if reason else "未通过")
    return {"ok": passed, "verdict": verdict, "source": "team"}


async def run_bound_team(
    task: str,
    leader: RoleBinding,
    members: list[tuple[RoleBinding, str]],
    *,
    report_root: Path | None = None,
    task_id: int = 0,
) -> TeamResult:
    controls = cancel_controls(task_id)
    leader_bundle, observer = await build_bound_agent(
        leader, controls=controls, kind="requirement_breakdown"
    )
    roles: list[TeamRole] = []
    role_attributions = {leader_bundle.agent.name: binding_attribution(leader)}
    for binding, description in members:
        member, _ = await build_bound_agent(
            binding, observer=observer, controls=controls, kind="requirement_breakdown"
        )
        roles.append(TeamRole(agent=member.agent, description=description))
        role_attributions[member.agent.name] = binding_attribution(binding)
    return await run_team(
        leader_bundle.agent,
        roles,
        task,
        log_dir=report_root if report_root is not None else REPORT_ROOT,
        api_key_env=leader_bundle.api_key_env,
        attribution=binding_attribution(leader),
        role_attributions=role_attributions,
        observations=observer.records,
        verdict_of=_team_verdict,
    )
