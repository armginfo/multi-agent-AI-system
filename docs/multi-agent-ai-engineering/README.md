# Multi-Agent AI Engineering · CSIP practice guide

Start with one synthetic customer request and decide which team owns each part. Then check that the code actually advertises the tools those teams need.

> Is the example member eligible, and what is the status of the example claim?

## First 15 minutes on Ubuntu

From the root of this repository, run the following with Python 3.10 or newer. The check uses only the standard library. It runs without containers, a model, an API key, a database or a network connection.

```bash
python3 --version
git rev-parse --short HEAD
python3 -I -B -S docs/multi-agent-ai-engineering/check_contracts.py
```

The [check](check_contracts.py) builds the five local A2A cards with placeholder URLs, adds them to the [card registry](../../agents/core/a2a_agent_card.py), and reads the Python source of each MCP server to find its tool declarations. For this revision the last three lines should be

```text
check_eligibility -> member_services_team
claim_status -> claims_services_team
PASS  5 teams | 25 skills | 23 MCP tools
```

The two additional skills are `claim_adjudication` and `pa_recommendation`. They appear on the agent cards as decision capabilities. They have no matching standalone MCP tools. A passing check establishes that the declarations agree. Live planning, authorization, network connectivity and answer quality still need separate tests.

## Trace the request

| Question | Expected owner | Compare the declaration with its implementation |
| --- | --- | --- |
| Is the member eligible? | Member Services | [Agent card](../../agents/teams/member_services/member_services_a2a_agent_card.py) and [check_eligibility](../../agents/teams/member_services/mcp_tools/mcp_server.py) |
| What is the claim status? | Claims Services | [Agent card](../../agents/teams/claims_services/claims_services_a2a_agent_card.py) and [claim_status](../../agents/teams/claims_services/mcp_tools/mcp_server.py) |

1. Read the [central supervisor](../../agents/central_supervisor.py) and [plan schema](../../agents/core/plan_schema.py). Sketch two goals and identify what information each team needs. The exercise requires only lookups.
2. Compare your sketch with `test_member_and_claims` in the [multi-team routing tests](../../tests/functional/test_multi_team_routing.py). The live test needs a running stack. Its relaxed team assertion makes it worth reviewing the actual execution path too.
3. When a local test deployment is ready, record both teams visited, the tools used, any error and elapsed time. If only one lookup succeeds, identify which part remains unanswered. Keep raw prompts, member records and credentials out of the repository.

For the first session, stop after the offline check and code walkthrough. The current [provider factory](../../llm_providers/llm_provider_factory.py) implements OpenAI, Anthropic and Bedrock. A local Ollama integration needs separate configuration or adaptation. This supplement leaves provider settings untouched.

## Reading map

The four PDF files are reference material. Page numbers count from the first page in each PDF. Start with B, then use the others as needed.

| Appendix | Where to start | Use in this project |
| --- | --- | --- |
| [B · Engineering toolkit](packt/Appendix%20B%20-%20The%20Multi-Agent%20EngineeringToolkit.pdf) | pp. 11–17 on agent contracts, pp. 36–41 on failure analysis | Document the inputs, allowed action, output and failure response for each lookup above. |
| [C · Agent benchmarks](packt/Appendix%20C%20-%20A%20Field%20Guide%20to%20PublishedAgent%20Benchmarks.pdf) | pp. 10–11 on tool use and pp. 16–17 on coordination | Score correct tool selection separately from whether both parts of the request were answered. |
| [D · Case studies](packt/Appendix%20D%20-%20Additional%20Case%20Studies.pdf) | pp. 34–41 on governed handoffs, pp. 13–25 on coding agents | Compare where a decision is made with where a change is authorized. Review the [human approval tests](../../tests/unit/test_control5_circuit_breaker_hitl.py). |
| [A · Bibliography](packt/Appendix%20A%20-%20Bibliography.pdf) | Start with the A2A entries on p. 1 | Look up the original references when checking a protocol assumption. |

## Source and license

The six files in [packt/](packt/) reproduce the [Packt Publishing companion repository at 4a14739e](https://github.com/PacktPublishing/Multi-Agent-AI-Engineering/tree/4a14739e1e0f4ba6982a11d86885b0287f1f14af) unchanged, including its [MIT license](packt/LICENSE). Copyright © 2026 Packt. This guide and the offline check are additions for CSIP.
