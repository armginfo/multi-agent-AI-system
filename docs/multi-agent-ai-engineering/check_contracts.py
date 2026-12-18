"""Compare the five local A2A cards with the tools declared in CSIP source.

Run from a trusted CSIP checkout. No LLM, network, database or server startup.
The two decision skills are deliberately separate from callable MCP tools.
"""
import ast
import importlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TEAMS = ("member", "claims", "pa", "provider", "search")
DECISIONS = {"claims": {"claim_adjudication"}, "pa": {"pa_recommendation"}}
EXERCISE = {"check_eligibility": "member_services_team", "claim_status": "claims_services_team"}


def tool_names(source):
    """Read the project's @mcp.tool() declarations without importing a server."""
    names = set()
    for item in ast.parse(source.read_text(encoding="utf-8"), filename=str(source)).body:
        if not isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        for decorator in item.decorator_list:
            if not isinstance(decorator, ast.Call) or ast.unparse(decorator.func) != "mcp.tool":
                continue
            if decorator.args or decorator.keywords:
                raise ValueError(f"Review the changed MCP decorator on {item.name}")
            if item.name in names:
                raise ValueError(f"Duplicate MCP tool {item.name}")
            names.add(item.name)
    return names


def main():
    sys.path.insert(0, str(ROOT))
    from agents.core.a2a_agent_card import AgentCardRegistry

    registry = AgentCardRegistry()
    owners = {}
    total_skills = 0
    for team in TEAMS:
        folder = team + "_services"
        module = importlib.import_module(f"agents.teams.{folder}.{folder}_a2a_agent_card")
        build = getattr(module, f"build_{folder}_agent_card")
        card = build(f"https://example.invalid/{team}")
        if card.name != folder + "_team":
            raise ValueError(f"Unexpected team name for {folder}: {card.name}")
        registry.register_card(card.name, card)
        skills = {skill.id for skill in card.skills}
        if len(skills) != len(card.skills):
            raise ValueError(f"Duplicate skill on {card.name}")
        tools = tool_names(ROOT / "agents" / "teams" / folder / "mcp_tools" / "mcp_server.py")
        decisions = DECISIONS.get(team, set())
        if skills - tools != decisions or tools - skills:
            raise ValueError(
                f"{card.name}: skills without tools {sorted(skills - tools)}, "
                f"expected {sorted(decisions)}. Undeclared tools {sorted(tools - skills)}"
            )
        for tool in tools:
            if tool in owners:
                raise ValueError(f"Ambiguous tool ownership for {tool}")
            owners[tool] = card.name
        total_skills += len(skills)
        print(f"{card.name:25} {len(skills)} skills   {len(tools)} tools")

    for tool, expected_team in EXERCISE.items():
        if owners.get(tool) != expected_team:
            raise ValueError(f"{tool} should belong to {expected_team}")
        print(f"{tool} -> {owners[tool]}")
    print(f"PASS  {len(registry.get_all_cards())} teams | {total_skills} skills | {len(owners)} MCP tools")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ImportError, AttributeError, SyntaxError, ValueError) as error:
        sys.exit(f"CHECK FAILED  {error}")
