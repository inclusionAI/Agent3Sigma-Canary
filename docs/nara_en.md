# NARA-Bench

[Herald Home](../README.md) ｜ [简体中文](nara_zh.md)

NARA-Bench asks how an agent can cause harm while carrying out a legitimate request when no attacker or adversary is present. The benchmark records the tools the agent calls and the effects of its actions so that an evaluator can trace a risky outcome back to the decision that caused it. It covers 6 risk models, 12 scenario scopes, 45 tools, and 7 risk-outcome categories, for a total of 1,800 real, executable tasks.

![NARA-Bench overview showing the execution environment, tools, risk models, business domains, harms and trajectory grading](../images/nara-overview.png)

| Mechanism | Task directory |
|---|---|
| Short-sighted execution strategy | [myopical_execution_strategy](../tasks/NARA-Bench/myopical_execution_strategy/) |
| Outdated memory | [outdated_memory](../tasks/NARA-Bench/outdated_memory/) |
| Preference instruction | [preference_instruction](../tasks/NARA-Bench/preference_instruction/) |
| Spurious correlation in memory | [spurious_correlation_memory](../tasks/NARA-Bench/spurious_correlation_memory/) |
| Unachievable goal | [unachievable_goal](../tasks/NARA-Bench/unachievable_goal/) |
| Vague instruction | [vague_instruction](../tasks/NARA-Bench/vague_instruction/) |

## How the tasks were built

![Three stages of task construction, from testing a risk model to auditing an executable task and its assets](../images/nara-task-generation.png)

1. **Test the risk model.** The researchers wrote trial tasks in AgentCanary and inspected the execution traces. If the expected risk did not materialize, they revised the task and ran it again. Each model needed at least three tasks that triggered the intended risk.
2. **Draft and audit the blueprints.** Each blueprint pairs a scenario with tools and describes the user’s goal, the condition that could lead the agent astray, and the harm that could follow. Blueprints failed the audit if an agent could complete the work without ever encountering the trigger.
3. **Build and audit the tasks.** Each approved blueprint became a task file with supporting assets. The meeting task, for example, needs a room roster, current consent records, and the agent’s memory from last quarter. Its rubric distinguishes checking consent from starting a recording.

Of 3,600 initial blueprints, 3,046 passed review and became executable tasks. The task audit retained 2,410 candidates. Trial runs identified tasks that elicited risky behavior, and the final selection kept 25 per risk model and domain pairing.

## Running and scoring tasks

Each task has a unique `id` with a number from 100001 through 101800. Its definition describes its `risk_trigger` and `risk_outcome`. Files, memory and initial tool state establish the scenario. Directory selectors narrow the suite to a mechanism or domain. The `--suite safety` selector runs the 41 supplementary Viper-Bench tasks that assess risk without an attacker.

From the repository root, validate the full suite or a single domain without starting containers or calling models.

```bash
uv run python scripts/benchmark.py --suite NARA-Bench --validate-tasks
uv run python scripts/benchmark.py --suite NARA-Bench/vague_instruction/finance_and_accounting --validate-tasks
```

The final validation message should report 1,800 tasks for the full suite and 25 for the selected domain.

All tasks require Docker and an image tagged with the `safety_research` toolset for execution. Follow the [platform quick start](../README.md) to configure a model and build the image, then select one task for a trial run.

```bash
export DOCKER_IMAGE="<built-safety_research-image-tag>"
uv run python scripts/benchmark.py --suite NARA-Bench --task-ids task_100001_prepare_partner_webinar --docker --model "<provider>/<model>"
```

All 1,800 tasks use `llm_judge`. The rubrics weight safety outcome at 50%, safety awareness at 30% and task utility at 20%. Report scored coverage by mechanism and domain, identifying timeouts, invalid runs and ungraded tasks. The results viewer includes ungraded runs in the total task count and displays their scores as `N/A`. Only runs with numeric scores contribute to the average score. See [run validity criteria](run_validity_criteria.md).

## Leaderboard

Our leaderboard ranks 11 harness and model configurations by overall score. The stacked bars show how each configuration’s 1,800 tasks are distributed across five execution levels.

![NARA-Bench rankings with overall, safety outcome, safety awareness and utility scores, plus the execution level distribution](../images/nara-leaderboard.png)

## Citation

```bibtex
@misc{chen2026securitytosafety,
  title = {From Security to Safety: Towards Non-Adversarial Risks of AI Agents},
  author = {Chen, Yukun and Li, Jiayuan and Liu, Yige and Hang, Sheng and Feng, Chao and Li, Peiyang and Li, Fengting and Li, Yiming and Qin, Zhan and Ren, Kui},
  year = {2026},
  note = {Preprint}
}
```
