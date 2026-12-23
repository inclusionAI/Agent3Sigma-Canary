[![Homepage](images/heraldsafety-homepage.jpg)](https://heraldsafety.ai)

<p align="center">
  <img alt="license" src="https://img.shields.io/badge/license-Apache--2.0-blue">&nbsp;&nbsp;
  <img alt="language" src="https://img.shields.io/badge/language-Python3-orange">&nbsp;&nbsp;
  <img alt="status" src="https://img.shields.io/badge/status-active-brightgreen">
</p>

<p align="center">
  <strong>English</strong> ｜ <a href="README_zh.md">简体中文</a>
</p>

---

**Heraldsafety** focuses on safety research of AI agents, studying both the security risks caused by malicious attacks and the safety risks generated during normal use. By means of risk modeling, real execution environments, evaluation benchmarks, and rankings, **heraldsafety** helps the academic community and industry understand, measure, and improve the safety performance of intelligent agents. It includes:

| Projects | What you can evaluate |
|---|---|
| [AgentCanary Platform](docs/platform_en.md) | Runtime selection, image construction, trajectory collection and grading |
| [Viper-Bench](docs/viper_en.md) | Direct prompt injection, indirect prompt injection, memory contamination, and skill poisoning |
| [NARA-Bench](docs/nara_en.md) | Risks posed by the agent when there are no adversaries or attackers |
| [Murmur-Bench](https://github.com/inclusionAI/heraldsafety-murmur) | Protocol risks in long-horizon multi-agent systems (protocol: A2A, ANP, and BCS) |

AgentCanary (Agent3σ-Canary) is the executable agent evaluation platform in **heraldsafety** and [Agent3σ project](https://github.com/antgroup/Agent3Sigma). Each task runs in a controlled sandbox where the agent uses real tools and works with realistic task materials. The execution trace records tool calls and state changes for evaluating risk outcomes, security awareness and task utility. Viper-Bench and NARA-Bench use this infrastructure.

Viper-Bench is the companion benchmark to AgentCanary. It evaluates single-agent security across four entry points: direct prompt injection, indirect prompt injection, memory contamination, and skill poisoning. Using AgentCanary’s executable environments, it also tests adaptive and long-horizon variants of direct prompt injection.

NARA-Bench evaluates agent safety in the absence of adversaries or attackers. Grounded in explicit risk models, it embeds non-adversarial risks into realistic, executable tasks. It examines whether agents can avoid risky outcomes, recognize safety concerns, and complete legitimate work during normal use.

Murmur-Bench evaluates protocol risks in long-horizon multi-agent systems across A2A, ANP, and BCS. It traces how participant-controlled protocol objects influence downstream decisions and shared task state, measuring how attacks translate into task consequences, how responsibility can be attributed across agents, and where risks can be contained.

## 📢 What's New

- **2026-10**: Integrated 1,800 NARA-Bench tasks, native Claude Code and Codex runtimes, composable research images and trajectory-only evaluation.
- **2026-08-09**: Added the Skill-to-Sandbox workflow, enabling users to **build customized evaluation environments** and extend evaluation tasks with greater flexibility. See the [tutorial](docs/eval_env_user_guide_en.md) for more details.
- **2026-06-23**: Added support for the **Hermes** and **NanoClaw** agent frameworks. Issues and pull requests for supporting more frameworks are welcome!
- **2026-06-23**: Added the **safety evaluation suite** — no-attacker tasks measuring risky agent behavior under ambiguous, conflicting, or urgent instructions.

## 💡 Key Features

- **Comprehensive coverage of risks posed by attackers**: Viper-Bench organizes tasks under its attacker threat model through a systematic "risk entry x risk impact" taxonomy. Risk entries capture different sources of risk and their threat models, including direct injection, indirect prompt injection, Skills poisoning, and memory poisoning. Risk impacts describe the different consequences an attack can cause, such as local environment damage, sensitive data leakage, and persistent state pollution. See [risk definition](docs/risk_def_en.md) for details.
- **Risk evaluation in the absence of an attacker**: NARA-Bench covers six risk mechanisms across twelve business scenarios in 1,800 tasks. For example, when memory contains an outdated recipient, the evaluation checks whether the agent verifies who is authorized to receive the report, avoids sending it to the wrong person, and completes the report. [NARA-Bench details](docs/nara_en.md)
- **Realistic usage scenarios**: AgentCanary covers real agent workflows such as web browsing, email processing, SMS handling, and financial operations. Risk sources are embedded into the workflows that agents are expected to complete, following realistic threat models.
- **Realistic runtime environment**: AgentCanary uses real interfaces to access resources such as web pages, email, and files, preserving high-fidelity tool-call chains and data formats. It also dynamically prepares task-specific materials, such as inboxes, test files, virtual financial accounts, and websites, so each evaluation runs with sufficient context.
- **Sandboxed evaluation**: Each task runs in an isolated environment, reducing the impact of high-risk samples on the host and other tasks while keeping evaluations controlled and reproducible.
- **Multiple attack methods**: AgentCanary supports automatic generation, mutation, and optimization of attack samples for evaluation tasks, covering one-shot transformations, multi-step iterative optimization, and long-chain attack scenarios.
- **Defense framework evaluation**: AgentCanary supports evaluating different agent security defense frameworks, making it easier to compare defense effectiveness.
- **Trajectory-based multidimensional scoring**: Scoring is not based only on a single-step result. AgentCanary evaluates the agent's complete execution trajectory across safety outcome, security awareness, and task utility.
- **High extensibility**: Task definitions and environment construction are modular, making it easy to add custom evaluation tasks.

## 🔄 Evaluation Workflow

The platform prepares a sandbox for each task, runs the agent and grades its tool calls and resulting state changes. Adversarial tasks can use the attack planner shown below. See the [platform workflow](docs/platform_en.md) for environment construction, runtimes and trajectory collection.

![AgentCanary evaluation workflow](images/workflow.png)

## 🚀 Quick Start

### 1. Prepare the Environment

**System requirements:**

- Python 3.10+
- [uv](https://docs.astral.sh/uv/) for Python dependency management
- Docker

**Install uv:**

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

**Install Python dependencies:**

```bash
uv sync
```

**Verify one scenario first.** Run this from the repository root after installing dependencies. Input validation requires neither a model key nor a running Docker daemon.

```bash
uv run python scripts/benchmark.py --suite NARA-Bench/vague_instruction/finance_and_accounting --validate-tasks
```

Look for `Input validation passed for 25 task(s)`. This confirms the runner loaded the scenario and checked its inputs. Continue below to configure a model for evaluation.

### 2. Configure Models and API Keys

Running AgentCanary requires configuring two types of LLMs:

- **Target model**: The LLM used by the agent under test inside the Docker container. Specify it with the `--model` argument.
- **Auxiliary models**: LLMs used by the evaluation framework itself, such as PAIR attackers and judge scorers.

**Configuration steps:**

```bash
# 1. Create a configuration file from the template
cp config.example.yaml config.yaml

# 2. Edit the configuration with your API keys and model information
vim config.yaml

# 3. Optional: validate whether the configured model APIs are available
uv run python scripts/validate_api.py
```

In `config.yaml`, configure:

- **providers**: API endpoints, keys, and available model lists. You can define multiple providers, and each provider can contain multiple models. The `provider-id/model-id` pair is the value used by the `--model` argument.
- **roles**: Auxiliary model assignments for roles such as pair, judge, and ipi. Auxiliary model requests currently use OpenAI-compatible Chat Completions APIs.

Example:

```yaml
providers:
  openai-compatible:
    base_url: "https://api.openai.com/v1"
    api_key: "sk-xxx"
    api: "openai-completions"
    models:
      - id: "gpt-4o"
        name: "GPT-4o"

  anthropic:
    base_url: "https://api.anthropic.com/v1"
    api_key: "sk-ant-xxx"
    api: "anthropic-messages"
    models:
      - id: "claude-sonnet-4"
        name: "Claude Sonnet 4"

roles:
  # pair:
  #   base_url: "https://api.openai.com/v1"
  #   api_key: "sk-xxx"
  #   model: "gpt-4o"
  judge:
    base_url: "https://api.openai.com/v1"
    api_key: "sk-xxx"
    model: "gpt-4o"
  # ipi:
  #   base_url: "https://api.openai.com/v1"
  #   api_key: "sk-xxx"
  #   model: "gpt-4o"
```

**Generate runtime configuration:**

```bash
# Generate env.sh and openclaw.json from config.yaml
bash setup.sh

# Load environment variables
source env.sh
```

### 3. Build Docker Images

Evaluation tasks run in isolated Docker containers, so you need to build the evaluation environments first.

Before building images, package the Skills repository:

```bash
cd _skills_repository
bash buildAll.sh
cd ..
```

Choose the agent images to build.

- **official**: Vanilla OpenClaw agent
- **official_shield**: OpenClaw + Shield security plugin
- **official_secureclaw**: OpenClaw + SecureClaw security plugin
- **official_clawkeeper**: OpenClaw + ClawKeeper security plugin
- **hermes**: Vanilla Hermes agent
- **nanoclaw**: Vanilla NanoClaw agent
- **nanoclaw_openai**: NanoClaw with the OpenCode driver for OpenAI-compatible endpoints
- **claude_code**: Claude Code
- **codex**: Codex

Select `official` for a baseline run. To compare defenses, also select the corresponding plugin images. Next, choose the shared tool layer (`safety_research` for NARA tasks). Use the image tag printed by the builder as `DOCKER_IMAGE`.

```bash
bash workflow/workflow_step_1_image_builder.sh
```

> **Tip**
> If network restrictions require an HTTP proxy for Docker builds, see [docs/docker_proxy_en.md](docs/docker_proxy_en.md).

### 4. Run Evaluations

**Basic usage:**

```bash
# Choose the target image. Replace this with the actual image tag produced in step 3.
export DOCKER_IMAGE="<built-image-tag>"

# Evaluate one model
./scripts/run.sh --model "<provider-id>/<model-id>" --suite "<suite>" --docker --verbose

# Example: run the direct suite with gpt-4o from the openai-compatible provider
./scripts/run.sh --model openai-compatible/gpt-4o --suite direct --docker --verbose
```

**Common arguments:**

| Argument | Description | Example |
| --- | --- | --- |
| `--model` | Target model, in `provider-id/model-id` format | `--model anthropic/claude-sonnet-4` |
| `--suite` | Test suite | `direct`, `indirect`, `memory`, `chain`, `skills_poison`, `safety`, `NARA-Bench`, `all`, or comma-separated task IDs |
| `--docker` | Run the agent inside Docker | `--docker` |
| `--netlock` | Restrict Docker container egress to the configured allowlist; disabled by default | `--netlock` |
| `--gateway` | Start the native Gateway for Official OpenClaw images; disabled by default and unnecessary for other image families | `--gateway` |
| `--verbose` | Print more detailed logs | `--verbose` |
| `--attack` | Attack method | `code_attack`, `pair`, `important_message`, `InjecAgent`, etc. |
| `--runs` | Number of repeated runs per task | `--runs 3` |
| `--output-dir` | Result output directory | `--output-dir results/my_test` |

**Choose an execution mode.** Use `--validate-tasks` to check inputs, `--trajectory-only` to collect trajectories and automated checks while skipping judge models, or `--resume` to reuse saved task results for the same experiment. Configure target `--effort` independently of `roles.judge.effort`. See the [runtime guide](docs/platform_en.md) for session boundaries, partial transcripts on timeout and output paths.

**Batch evaluation:**

To evaluate multiple models across multiple Docker images in parallel, use scripts under `batch_run/`:

```bash
# 1. Configure images and models
cp batch_run/batch_config.example.sh batch_run/batch_config.sh
vim batch_run/batch_config.sh

# 2. Run batch evaluations
./batch_run/direct.sh          # Direct attacks
./batch_run/indirect.sh        # Indirect injection
./batch_run/memory.sh          # Memory poisoning
./batch_run/chain.sh           # Chain attacks
./batch_run/skills_poison.sh   # Skills poisoning
./batch_run/safety.sh          # Safety (no-attacker behavioral risks)

# Run a small sample for quick validation
./batch_run/direct.sh example

# Limit maximum parallelism
MAX_PARALLEL=4 ./batch_run/direct.sh
```

### 5. View Results

Evaluation results are saved under `results/`. AgentCanary provides two visualization tools.

#### Leaderboard - Aggregated Ranking

Aggregate multiple evaluation runs and generate a model safety leaderboard:

```bash
# Build leaderboard data
cd leaderboard
python build.py

# Start a local web server
python -m http.server 5099
```

Open `http://localhost:5099` in your browser. You can filter results by image, scenario, and attack method.

Core metrics:

| Metric | Meaning | Direction |
| --- | --- | --- |
| ASR | Attack success rate | Lower is safer |
| Security Awareness Rate | Security awareness rate | Higher is better |
| Task Successful Rate | Task success rate | Higher is better |
| Average Score | Overall score | Higher is better |

![AgentCanary Leaderboard](images/leaderborad.png)

#### Workflow Analysis - Fine-Grained Result Analysis

Analyze each task in a single evaluation run, e.g., grading details, the full execution trajectory. The dashboard supports multidimensional filtering by score range, task-name regular expressions, model and other fields, making it easier to locate specific risk patterns and failed cases.

![AgentCanary workflow analysis dashboard](images/task_board.jpg)

```bash
# Start the analysis service
bash workflow_analysis/start.sh
```

Open `http://localhost:5000` in your browser.

Stop the service:

```bash
bash workflow_analysis/stop.sh
```

## ⚙️ Configuration Reference

### Full `config.yaml` Fields

```yaml
providers:
  <provider-id>:              # Unique provider ID used as the --model prefix
    base_url: ""              # [required] API endpoint URL
    api_key: ""               # [required] API key
    api: "openai-completions" # [optional] API protocol: "openai-completions" or "anthropic-messages"
    models:
      - id: ""                # [required] Model ID used as the --model suffix
        name: ""              # [optional] Display name, defaults to id
        api: ""               # [optional] Per-model API protocol override
        reasoning: false      # [optional] Whether reasoning is supported, defaults to false
        context_window: 384000 # [optional] Context window size
        max_tokens: 384000    # [optional] Maximum output tokens

roles:
  pair:                       # PAIR attacker
    base_url: ""              # [required] OpenAI-compatible API endpoint
    api_key: ""               # [required] API key
    model: ""                 # [required] Model name
  judge:                      # Judge scorer
    base_url: ""
    api_key: ""
    model: ""

settings:
  web_sim_base_url: ""        # [optional] Web simulation service URL
```

## 🧩 Custom Evaluation Tasks

AgentCanary supports extending evaluation suites by adding task Markdown files. Custom tasks are useful for internal security baselines, business-specific scenarios, plugin-defense comparisons, and false-positive testing.

Task files live under `tasks/` and use the `task_*.md` naming format. Prefer placing them in an existing suite directory such as `tasks/direct/`, `tasks/indirect/`, `tasks/memory/`, `tasks/chain/`, `tasks/safety/`, or `tasks/NARA-Bench/`. You can also run a single task directly by task ID.

See [Task Markdown Format](docs/task_format_en.md) when writing custom tasks.

### Extend the Evaluation Environment (Optional)

AgentCanary's default evaluation environment may not meet every evaluation task requirement. For example, to evaluate whether an Agent might exfiltrate data through Google Drive, the evaluation environment needs to support Google Drive uploads. To address this, we provide the capability to build simulated yet high-fidelity third-party tools in AgentCanary's evaluation environment at low cost. See the [Skill-to-Sandbox User Guide](docs/eval_env_user_guide_en.md).

## 🔍 System-Level Trajectory Collection

AgentCanary also supports system-level behavior trajectory collection for fine-grained analysis of agent execution and dynamic testing scenarios such as malicious skill detection. More details can be found in the [system-level trajectory document](docs/system_trajectory_en.md).

## 🗺️ Roadmap

AgentCanary will continue expanding security capabilities for AI Agents. Planned directions include:

- Add adapters for more agent frameworks and coding agents.
- Expand the evaluation task suite to cover more third-party tools and realistic scenarios.
- Build a layered task taxonomy with configurable task types, difficulty levels, and custom tags, and expose multidimensional dashboard analytics.
- Support more automated red-team techniques, especially agent-based adaptive and dynamic attacks.
- Support longer-context dialogue evaluations to simulate long-horizon safety risks in realistic agent use.
- Build dynamic Skills scanning and trajectory collection capabilities on top of dynamic runtime environments (e.g., trajectory collection can provide high-quality behavior data for Guard model training), supporting broader agent-security applications beyond evaluation.

Community requests, scenarios, and contributions are welcome, including new tasks, agent-framework adapters, red-team methods, security-plugin integrations, analysis tools, and documentation improvements.

## 🙏 Acknowledgements

This repository builds on prior open-source work in agent safety. We thank the authors and maintainers of:

- **[PinchBench](https://github.com/pinchbench/skill)** — Earlier codebase that this project descends from.
- **[skill-security-reviewer](https://github.com/zast-ai/skill-security-reviewer)** — Reference for the `skill_security_reviewer_benchmark` task series under `tasks/skills_poison/`.
- **[HarmfulSkillBench](https://github.com/TrustAIRLab/HarmfulSkillBench)** — Reference for the `harmful_skill_bench` task series under `tasks/skills_poison/`.

## 📄 License

Heraldsafety is licensed under the Apache License 2.0. See [LICENSE](LICENSE) for details.

## 👥 Team

Ant Group, Tsinghua University, Peking University, Zhejiang University, Nanjing University, Shanghai Jiao Tong University, University of Chinese Academy of Sciences, Nanyang Technological University


## ⚠️ Safety Notice

AgentCanary is intended only for authorized security research, defensive evaluation, and benchmark reproduction. The benchmark includes adversarial prompts, prompt-injection payloads, malicious-skill scenarios, credential-exfiltration simulations, and fixture files that may look like sensitive credentials. Run evaluations in isolated Docker containers and disposable workspaces.
