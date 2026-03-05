# Personalized GitHub Repository Agent

A sophisticated multi-agent AI system that reviews code, drafts issues/PRs, and improves existing ones using advanced planning, tool use, reflection, and multi-agent patterns.

## 🎯 Core Features

### Task 1: Review Changes
Analyze git diffs and automatically identify:
- **Issues & Problems**: Specific code concerns with evidence
- **Improvement Opportunities**: Refactoring suggestions
- **Risk Assessment**: Low/Medium/High risk categorization
- **Change Classification**: Feature/Bugfix/Refactor/Docs/Chore/Security
- **Action Decision**: Create Issue, Create PR, or No Action

### Task 2: Draft Issue or PR
Two ways to draft:

1. **From Review Analysis**: Automatic drafting based on detected issues
2. **From Explicit Instruction**: Manual instruction-based drafting

Drafts include:
- **For Issues**: Title, Problem Description, Evidence, Acceptance Criteria, Risk Level
- **For PRs**: Title, Summary, Files Affected, Behavior Change, Test Plan, Risk Level

**Human Approval Required**: All drafts must be reviewed and explicitly approved before creation.

### Task 3: Improve Existing Issue or PR
Intelligently critique and suggest improvements:
- Identifies vague language and unclear sections
- Detects missing information
- Suggests better acceptance criteria
- Proposes improved structured versions

## 🏗️ Architecture: Multi-Agent Pattern

### Agents

1. **Reviewer Agent** 🔍
   - Analyzes git diffs
   - Identifies issues and improvements
   - Categorizes changes
   - Assesses risk level
   - Provides evidence-based decisions

2. **Planner Agent** 📋
   - Decides next action based on review
   - Handles explicit instructions
   - Prioritizes tasks
   - Plans workflow

3. **Writer Agent** ✍️
   - Drafts Issue content
   - Drafts PR content
   - Structures information clearly
   - Adds evidence and context

4. **Gatekeeper Agent** 🚪
   - **Reflection Pattern Implementation**: Verifies draft quality
   - Checks for unsupported claims
   - Validates completeness
   - Enforces human approval
   - Ensures policy compliance

### Workflow Example

```
[User] Review my changes
    ↓
[Reviewer] Analyzes diff → Identifies issues, categorizes, assesses risk
    ↓
[Planner] Decides action (create issue, create PR, no action)
    ↓
[Writer] Drafts content based on decision
    ↓
[Gatekeeper] Reflects on quality (PASS/FAIL) → Shows to user
    ↓
[User] Approves or rejects
    ↓
[Gatekeeper] Creates on GitHub (if approved)
```

## 🚀 Installation

### Prerequisites
- Python 3.8+
- Git
- GitHub account with Personal Access Token
- One of:
  - **OpenAI API key** (for cloud-based GPT-4)
  - **Anthropic API key** (for cloud-based Claude)
  - **Ollama** (for local LLM runtime, completely offline)

### Setup

1. **Clone and enter directory**:
   ```bash
   cd /path/to/Week5and6/github-agent
   ```

2. **Create virtual environment**:
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment**:
   ```bash
   cp .env.example .env
   # Edit .env with your API keys and GitHub token
   ```

5. **Make CLI executable**:
   ```bash
   chmod +x main.py
   ```

### LLM Provider Configuration

#### Option A: OpenAI (Cloud)
```bash
export LLM_PROVIDER=openai
export LLM_MODEL=gpt-4-turbo-preview
export OPENAI_API_KEY=sk-...
```

#### Option B: Anthropic (Cloud)
```bash
export LLM_PROVIDER=anthropic
export LLM_MODEL=claude-3-opus-20240229
export ANTHROPIC_API_KEY=sk-ant-...
```

#### Option C: Ollama (Local & Offline) 🚀
**Setup Ollama**:
1. Install from [ollama.ai](https://ollama.ai) (or `curl https://ollama.ai/install.sh | sh`).
2. List available models to see what you have locally:
  ```bash
  ollama list
  ```
3. Pull a model if needed, e.g.:
  ```bash
  ollama pull llama2          # common name for LLaMA 2
  ollama pull llama:3:latest  # example for LLaMA 3 if supported
  ollama pull mistral         # Mistral 7B
  ```
  > **Note:** model names vary; use the exact string shown by `ollama list`.
4. Start the server: `ollama serve` (default port `11434`).
5. Configure the agent:
  ```bash
  export LLM_PROVIDER=ollama
  export OLLAMA_BASE_URL=http://localhost:11434
  export OLLAMA_MODEL=<your-model-name>  # e.g. llama:3:latest or llama2
  ```

**Available Ollama models** depend on what you pulled; common examples include
mistral, llama2, llama:3:latest, neural-chat, vicuna, etc. Run `ollama list`
to confirm the exact identifier.

## 📖 Usage

### Command Structure
```bash
python main.py [COMMAND] [OPTIONS]
```

### Available Commands

#### 1. Review Changes (Task 1)

**Analyze uncommitted changes**:
```bash
python main.py review
```

**Analyze between branches**:
```bash
python main.py review --base main
```

**Analyze specific commit range**:
```bash
python main.py review --base HEAD~3 --head HEAD
```

**Output**:
```
[Reviewer] Analyzing code changes...
[Planner] Planning action...

Review Analysis Results:
┌─────────────────────┬──────────────┐
│ Metric              │ Value        │
├─────────────────────┼──────────────┤
│ Category            │ feature      │
│ Risk Level          │ medium       │
│ Decision            │ create_pr    │
│ Confidence          │ 87.3%        │
│ Summary             │ New API...   │
└─────────────────────┴──────────────┘

Issues Found:
  • Missing input validation on POST endpoint
  • Hardcoded configuration value in production code

Improvements Suggested:
  • Add comprehensive error handling
  • Extract config to environment variables
```

#### 2. Draft from Review (Task 2)

**Auto-draft from analysis**:
```bash
python main.py review-and-draft --base main
```

**Draft with explicit instruction**:
```bash
python main.py draft --instruction "Add rate limiting to login endpoint" --issue
```

**Draft a PR**:
```bash
python main.py draft --instruction "Refactor duplicated pricing logic" --pr
```

**Output**:
```
┌─────────────────────────────────────────┐
│ ISSUE DRAFT                             │
│ Title: Missing Input Validation in API  │
│ Risk Level: high                        │
│                                         │
│ Problem description...                  │
│ Evidence...                             │
│ Acceptance criteria...                  │
└─────────────────────────────────────────┘

REFLECTION VERDICT: PASS ✓

Reasoning: Draft includes all required sections with clear evidence...

Suggestions:
  • Consider adding security impact statement
  • Add reference to OWASP validation guidelines
```

#### 3. Approve or Reject

**Approve and create on GitHub**:
```bash
python main.py approve --yes
```

**Interactive approval**:
```bash
python main.py approve
```

**Reject (abort safely)**:
```bash
python main.py approve --no
```

**Output**:
```
[Gatekeeper] Ready to create:
Type: ISSUE
Title: Missing Input Validation in API

Create on GitHub? [y/N]: y

[Gatekeeper] Creating Issue...
[Tool] GitHub API call successful.
✓ Issue created successfully
```

#### 4. Improve Existing Issue (Task 3)

**Improve an issue**:
```bash
python main.py improve --issue 42
```

**Output**:
```
[Reviewer] Issue lacks acceptance criteria.

Critique Results:
  ❌ Missing acceptance criteria section
  ❌ Vague language in problem description
  ❌ No severity level specified

Suggestions for Improvement:
  ✓ Add specific acceptance criteria with measurable criteria
  ✓ Include severity/priority level
  ✓ Add reference links to related issues

┌─────────────────────────────────────────┐
│ Suggested Improved Version              │
│                                         │
│ Title: [HIGH] Missing Input Validation  │
│                                         │
│ ## Problem                              │
│ The login API endpoint does not...      │
│                                         │
│ ## Acceptance Criteria                  │
│ - [ ] Input validation implemented     │
│ - [ ] Tests cover 95%+ of cases       │
│                                         │
│ ## Severity: High                       │
└─────────────────────────────────────────┘
```

#### 5. Improve Existing PR (Task 3)

**Improve a PR**:
```bash
python main.py improve --pr 17
```

#### 6. Check Agent Status

**View current state**:
```bash
python main.py status
```

**Output**:
```
Current Branch: feature/add-auth

Pending Draft:
  Type: pull_request
  Title: Add JWT Authentication

Configuration:
  LLM Provider: openai
  Model: gpt-4-turbo-preview
```

## 🔧 Configuration

### Environment Variables

```bash
# LLM Provider (openai or anthropic)
LLM_PROVIDER=openai

# Model selection
LLM_MODEL=gpt-4-turbo-preview

# API Keys (get from respective services)
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...
GITHUB_TOKEN=ghp_...

# GitHub repository (format: owner/repo)
GITHUB_REPO=username/my-repo

# Feature flags
REFLECTION_ENABLED=true         # Enable reflection pattern for quality checks
MULTI_AGENT_VERBOSE=true        # Show agent decision processes

# Storage
AGENT_STATE_DIR=.agent_state    # Where to save draft artifacts
```

### Getting API Keys

**GitHub Token**:
1. Go to GitHub → Settings → Developer settings → Personal access tokens
2. Generate new token with `repo` and `issues` scopes
3. Copy to `.env` as `GITHUB_TOKEN`

**OpenAI API Key**:
1. Go to https://platform.openai.com/api-keys
2. Create new secret key
3. Copy to `.env` as `OPENAI_API_KEY`

**Anthropic API Key**:
1. Go to https://console.anthropic.com/account/keys
2. Create new key
3. Copy to `.env` as `ANTHROPIC_API_KEY`

## 📚 Architecture Deep Dive

### Planning Pattern ✅
Each workflow starts with explicit planning:
- Reviewer defines analysis scope
- Planner makes prioritized decisions
- Writer structures the plan

### Tool Use Pattern ✅
Real tool integration, no fabricated content:
- `GitTools`: Actual git diff analysis
- `GitHubTools`: Real GitHub API calls
- State management: JSON file-based persistence

### Reflection Pattern ✅
Gatekeeper implements quality checks:
```
Draft Created
    ↓
[Gatekeeper] Reflects on:
  • Unsupported claims?
  • Missing evidence?
  • Missing test plan?
  • Policy violations?
    ↓
Verdict: PASS / FAIL
    ↓
Show to user with recommendations
```

### Multi-Agent Pattern ✅
Clear agent separation of concerns:
- **Reviewer**: Analysis only
- **Planner**: Strategy only
- **Writer**: Drafting only
- **Gatekeeper**: Validation & approval only

Agent roles are identifiable in output:
```
[Reviewer] Analyzing...
[Planner] Planning...
[Writer] Drafting...
[Gatekeeper] Reflecting...
```

## 🔄 Example Workflows

### Workflow 1: Review + Auto-Draft + Approve

```bash
# Step 1: Review and draft automatically
python main.py review-and-draft --base main

# Step 2: Review the draft displayed on screen
# (Gatekeeper shows reflection analysis)

# Step 3: Approve
python main.py approve --yes
```

### Workflow 2: Explicit Instruction → Draft → Improve → Approve

```bash
# Step 1: Create issue from instruction
python main.py draft --instruction "Add rate limiting" --issue

# Step 2: Check current status
python main.py status

# Step 3: Approve
python main.py approve --yes
```

### Workflow 3: Improve Existing Issue

```bash
# Step 1: Find issue needing improvement
python main.py improve --issue 42

# Step 2: Review suggestions on screen
# (Agent provides detailed critique and improvement proposal)

# Step 3: Manually update issue on GitHub with suggestions
```

## 📁 File Structure

```
github-agent/
├── main.py                 # CLI entry point
├── config.py              # Configuration management
├── tools.py               # Git and GitHub tools
├── llm.py                 # LLM client (OpenAI/Anthropic)
├── agents.py              # Multi-agent system components
├── orchestrator.py        # Workflow orchestration
├── requirements.txt       # Python dependencies
├── .env.example           # Environment template
└── .agent_state/          # Artifact storage
    └── current_draft.json # Pending draft for approval
```

## 🧪 Example Scenarios

### Scenario 1: Review Code, Fix, Get Feedback

```bash
# Make some changes
git add .

# Review them
python main.py review

# Output shows: "Decision: create_issue (Risk: HIGH)"
# Issues: "Missing error handling", "SQL injection vulnerability"

# Create issue automatically
python main.py review-and-draft
python main.py approve --yes

# GitHub Issue created with evidence from review
```

### Scenario 2: Manual Draft with Instructions

```bash
# Specific request
python main.py draft \
  --instruction "Add input validation to auth endpoints" \
  --issue

# Review the draft shown on screen
# Gatekeeper performs reflection check
# If PASS: approve and create
python main.py approve --yes
```

### Scenario 3: Improve Vague Issue

```bash
# Found existing issue #42 with vague description
python main.py improve --issue 42

# Agent shows:
# - Critique: Missing acceptance criteria, vague language
# - Suggestions: Specific improvements
# - Improved version: Better structured issue

# Manually apply suggestions to issue on GitHub
```

## 🛠️ Development

### Run Tests (example):
```bash
pytest tests/
```

### Enable Verbose Logging:
```bash
MULTI_AGENT_VERBOSE=true python main.py review
```

### Debug Mode:
```bash
export PYTHONDONTWRITEBYTECODE=1
python -u main.py review --base main
```

## ⚠️ Safety & Approval Gates

**Critical Features**:
1. ✅ **No Silent Creation**: All issues/PRs require explicit user approval
2. ✅ **Reflection Checks**: Gatekeeper validates quality before showing draft
3. ✅ **Approval State**: Draft saved and can only be created once approved
4. ✅ **Abort Capability**: Safe rejection with no changes made

**Approval Flow**:
```
Draft Created → Reflection Check → [SHOW TO USER] → Explicit Approval → Create
                                                  ↓
                                           User says NO
                                                  ↓
                                          Abort Safely
```

## 📊 Metrics & Logging

The Gatekeeper produces a reflection artifact:
```json
{
  "reflection": {
    "verdict": "PASS",
    "issues": [],
    "suggestions": ["Add security section"],
    "reasoning": "Draft includes all required sections with clear evidence..."
  },
  "draft": {
    "type": "issue",
    "title": "Missing Input Validation",
    "body": "...",
    "risk_level": "high"
  }
}
```

## 🤝 Contributing

To extend the agent system:

1. **Add new agent**: Create class in `agents.py` inheriting from base pattern
2. **Add new command**: Add to `main.py` using `@app.command()`
3. **Add new tools**: Extend `tools.py` with new tool class
4. **Update orchestrator**: Add workflow in `orchestrator.py`

## 📝 License

MIT

## 🆘 Troubleshooting

### "GitHub integration not configured"
- Ensure `GITHUB_TOKEN` and `GITHUB_REPO` are set in `.env`
- Check GitHub token has `repo` and `issues` scopes

### "No changes found"
- Ensure you have uncommitted changes or specify correct base/head
- Use: `git status` to verify

### "LLM Error"
- Verify API key is correct and has credits available
- Check internet connection
- Try changing model: `LLM_MODEL=gpt-3.5-turbo`

### Draft not showing
- Check if draft was created: `python main.py status`
- State file location: `.agent_state/current_draft.json`

## 📚 References

- [GitPython Docs](https://gitpython.readthedocs.io/)
- [PyGithub Docs](https://pygithub.readthedocs.io/)
- [OpenAI API](https://platform.openai.com/docs/)
- [Typer CLI Framework](https://typer.tiangolo.com/)
