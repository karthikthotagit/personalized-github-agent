# GitHub Repository Agent - Architecture Document

## System Overview

The GitHub Repository Agent is a sophisticated multi-agent AI system that combines Planning, Tool Use, Reflection, and Multi-Agent patterns to provide intelligent code review and GitHub automation.

```
┌─────────────────────────────────────────────────────────────┐
│                     USER INTERACTION                         │
│              (CLI Commands, Approvals)                       │
└──────────────────────────┬──────────────────────────────────┘
                           │
        ┌──────────────────┼──────────────────┐
        │                  │                  │
   ┌────▼────┐      ┌──────▼──────┐   ┌─────▼─────┐
   │ GitTools │      │  GitHubTools │   │ LLMClient │
   │          │      │              │   │           │
   │ • diff   │      │ • fetch issue│   │ • OpenAI  │
   │ • files  │      │ • fetch PR   │   │ • Claude  │
   │ • commit │      │ • create     │   │ • Gemini  │
   └────┬────┘      └──────┬───────┘   └─────┬─────┘
        │                  │                  │
        └──────────────────┼──────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────┐
│                   ORCHESTRATOR                              │
│     Coordinates multi-agent workflow                        │
└──────────────────────────┬──────────────────────────────────┘
                           │
        ┌──────────────────┼──────────────────┐
        │                  │                  │
   ┌────▼────────┐  ┌─────▼──────┐  ┌──────▼─────┐
   │  REVIEWER    │  │  PLANNER   │  │  WRITER    │
   │   AGENT      │  │   AGENT    │  │   AGENT    │
   │              │  │            │  │            │
   │ Analyzes     │  │ Plans      │  │ Drafts     │
   │ Issues       │  │ Actions    │  │ Content    │
   │ Categorizes  │  │ Prioritizes│  │ Structures │
   │ Assesses     │  │ Decides    │  │            │
   │ Risk         │  │            │  │            │
   └────┬─────────┘  └─────┬──────┘  └──────┬─────┘
        │                  │                │
        └──────────────────┼────────────────┘
                           │
                    ┌──────▼────────┐
                    │ GATEKEEPER     │
                    │    AGENT       │
                    │                │
                    │ • Reflects     │
                    │ • Validates    │
                    │ • Gates        │
                    │ • Approves     │
                    └──────┬─────────┘
                           │
                    [SHOW TO USER]
                           │
                    [USER APPROVAL]
                           │
              ┌────────────▼─────────────┐
              │  CREATE on GITHUB or      │
              │  ABORT SAFELY             │
              └──────────────────────────┘
```

## Component Architecture

### 1. Tools Layer (`tools.py`)

**GitTools Class**
- Wraps GitPython library
- Provides safe git operations
- Methods:
  - `get_diff()`: Get diffs between commits/branches
  - `get_changed_files()`: List changed files
  - `get_commit_log()`: Get commit messages
  - `read_file()`: Read file contents at specific refs

**GitHubTools Class**
- Wraps PyGithub library
- Manages GitHub API interactions
- Methods:
  - `get_issue()`: Fetch issue by number
  - `get_pull_request()`: Fetch PR by number
  - `create_issue()`: Create new issue
  - `create_pull_request()`: Create new PR

**LLMClient Class**
- Unified interface to multiple LLMs
- Supports OpenAI and Anthropic
- Methods:
  - `generate()`: Generate text response
  - `generate_json()`: Generate structured JSON

**State Management**
- `save_state()`: Persist data to JSON
- `load_state()`: Load persisted data
- Enables approval workflow

### 2. Multi-Agent System (`agents.py`)

#### ReviewerAgent 🔍
**Responsibility**: Code analysis and issue identification

**Input**:
- Git diff content
- List of changed files
- Commit log (optional)

**Process**:
1. Analyzes diff for patterns and issues
2. Categorizes change type
3. Assesses risk level
4. Identifies specific problems
5. Generates evidence-based recommendations

**Output**: `ReviewAnalysis`
```python
@dataclass
class ReviewAnalysis:
    category: ChangeCategory          # feature, bugfix, refactor, etc.
    risk_level: RiskLevel             # low, medium, high
    decision: ActionDecision          # create_issue, create_pr, no_action
    summary: str                      # Summary of findings
    issues_found: List[str]           # Specific issues with evidence
    improvements_suggested: List[str] # Suggested improvements
    evidence: Dict[str, Any]          # Supporting evidence
    confidence: float                 # Confidence score 0.0-1.0
```

#### PlannerAgent 📋
**Responsibility**: Strategy and action planning

**Input**:
- ReviewAnalysis (from Reviewer)
- Optional explicit instruction from user

**Process**:
1. Evaluates analysis or instruction
2. Decides on action
3. Determines priority
4. Plans workflow

**Output**: `Dict[str, Any]`
```python
{
    "decision": "create_issue",      # or "create_pr", "no_action"
    "reasoning": "...",               # Justification
    "content_type": "issue",         # What to draft
    "priority": "high",              # Priority level
    "requires_user_approval": True   # Always true
}
```

#### WriterAgent ✍️
**Responsibility**: Draft content creation

**Input**:
- ReviewAnalysis
- Optional explicit instruction
- Plan from Planner

**Process**:
1. Generates appropriate title
2. Structures body with sections
3. Includes evidence and context
4. Adds labels

**Output**: `Draft`
```python
@dataclass
class Draft:
    type: str                        # "issue" or "pr"
    title: str                       # Issue/PR title
    body: str                        # Full markdown body
    labels: Optional[List[str]]      # GitHub labels
    evidence: Optional[Dict]         # Supporting data
    risk_level: Optional[str]        # Risk assessment
```

**Draft Structure for Issues**:
```markdown
## Problem
Clear description of the issue

## Evidence
Specific code references and details

## Acceptance Criteria
- [ ] Verifiable criterion 1
- [ ] Verifiable criterion 2

## Risk Level: [Low/Medium/High]
```

**Draft Structure for PRs**:
```markdown
## Summary
What changes are being made

## Files Affected
- file1.py
- file2.py

## Behavior Change
Before: ...
After: ...

## Test Plan
How was this tested?

## Risk Level: [Low/Medium/High]
```

#### GatekeeperAgent 🚪
**Responsibility**: Quality validation, reflection, approval enforcement

**Input**:
- Draft from Writer

**Process (Reflection Pattern)**:
1. Reflects on draft quality
2. Checks for unsupported claims
3. Validates completeness
4. Assesses clarity
5. Produces reflection verdict

**Reflection Checks**:
- ✓ Are claims supported by evidence?
- ✓ Are all required sections present?
- ✓ Is there a test plan (for PRs)?
- ✓ Does it follow policy?
- ✓ Is it actionable?

**Output**: `Dict[str, Any]`
```python
{
    "verdict": "PASS",              # or "FAIL"
    "issues": [...],                # Problems found
    "suggestions": [...],           # Improvements
    "reasoning": "...",             # Explanation
    "draft": Draft                  # Original draft
}
```

**Approval Gate**:
- Shows draft to user with reflection
- Requires explicit approval (`--yes` flag or interactive confirmation)
- Safe abort if rejected (`--no` flag)
- No silent creation

### 3. Orchestration Layer (`orchestrator.py`)

**AgentOrchestrator Class**
Coordinates multi-agent workflow

**Key Methods**:

```python
def review_changes(self, base, head) -> ReviewAnalysis:
    """Task 1: Review changes"""
    # 1. Get diff using GitTools
    # 2. Reviewer analyzes
    # 3. Display results

def draft_from_review(self, analysis) -> Draft:
    """Task 2: Draft from review"""
    # 1. Planner decides action
    # 2. Writer creates draft
    # 3. Gatekeeper reflects
    # 4. Save for approval

def draft_explicit(self, instruction, type) -> Draft:
    """Task 2: Draft from instruction"""
    # 1. Writer creates draft from instruction
    # 2. Gatekeeper reflects
    # 3. Save for approval

def approve_and_create(self) -> bool:
    """User approval gate"""
    # 1. Load saved draft
    # 2. Confirm with user
    # 3. Create on GitHub or abort

def improve_issue(self, number) -> bool:
    """Task 3: Improve issue"""
    # 1. Fetch issue
    # 2. Reviewer critiques
    # 3. Show improvements

def improve_pr(self, number) -> bool:
    """Task 3: Improve PR"""
    # 1. Fetch PR
    # 2. Reviewer critiques
    # 3. Show improvements
```

### 4. CLI Interface (`main.py`)

Typer-based CLI with commands:

```bash
agent review              # Task 1: Analyze changes
agent review-and-draft    # Task 1 + Task 2: Review and draft
agent draft               # Task 2: Draft from instruction
agent approve             # Approval gate
agent improve             # Task 3: Improve existing
agent status             # Check state
```

## Required Design Patterns

### 1. Planning Pattern ✅

**Implementation**:
```python
# Step 1: Analysis (Reviewer)
analysis = reviewer.analyze_diff(diff, files, commits)

# Step 2: Plan (Planner)
plan = planner.plan_action(analysis)

# Step 3: Execute (Writer, Gatekeeper)
draft = writer.draft_issue(analysis)
reflection = gatekeeper.reflect_on_draft(draft)
```

**Evidence in Output**:
- `[Reviewer] Analyzing code changes...`
- `[Planner] Planning action... Decision: create_issue`
- `[Writer] Drafting issue...`
- `[Gatekeeper] Reflection verdict: PASS`

### 2. Tool Use Pattern ✅

**Real Tools Used**:
- GitTools: actual git operations via GitPython
- GitHubTools: actual GitHub API via PyGithub
- LLMClient: real LLM API calls (OpenAI/Anthropic)
- No fabricated diffs, no made-up data

**Tool Integration**:
```python
# Real git diff
diff = self.git.get_diff(base, head)

# Real file reads
content = self.git.read_file(filepath)

# Real GitHub API
issue = self.github.get_issue(number)

# Real LLM
response = self.llm.generate_json([...])
```

**State Persistence**:
```python
# Save draft for approval
save_state(draft_data, DRAFT_OUTPUT_FILE)

# Load for approval
loaded_draft = load_state(DRAFT_OUTPUT_FILE)
```

### 3. Reflection Pattern ✅

**Implementation in GatekeeperAgent**:

```python
def reflect_on_draft(self, draft: Draft) -> Dict[str, Any]:
    """Critical evaluation before approval"""
    prompt = """
    Review this draft for:
    1. Unsupported claims - evidence backing?
    2. Missing information - complete?
    3. Missing tests - (for PRs)?
    4. Policy violations - standards?
    5. Clarity - actionable?
    """
    
    # LLM provides structured reflection
    result = self.llm.generate_json([...])
    
    # Return verdict + feedback
    return {
        "verdict": "PASS" or "FAIL",
        "issues": [...],
        "suggestions": [...]
    }
```

**Reflection Artifact**:
- Verdict (PASS/FAIL)
- Issues found (if any)
- Suggestions for improvement
- Reasoning for verdict
- Shown to user before approval

**Flow**:
```
Draft Created
    ↓
Gatekeeper Reflects
    ↓
Verdict + Issues + Suggestions
    ↓
[SHOW TO USER]
    ↓
Explicit Approval Required
```

### 4. Multi-Agent Pattern ✅

**Clear Agent Roles**:
1. **Reviewer**: Analyzes - outputs analysis
2. **Planner**: Plans - outputs plan
3. **Writer**: Drafts - outputs draft
4. **Gatekeeper**: Validates + gates - outputs reflection

**Agent Identifiability**:
```
[Reviewer] Analyzing code changes...
[Planner] Planning action...
[Writer] Drafting issue...
[Gatekeeper] Reflection verdict: PASS
```

**Separation of Concerns**:
- Reviewer never drafts
- Planner never creates
- Writer never approves
- Gatekeeper doesn't analyze

**Orchestration**:
```python
# Sequential execution with clear handoff
analysis = self.reviewer.analyze_diff(...)
plan = self.planner.plan_action(analysis)
draft = self.writer.draft_issue(analysis)
reflection = self.gatekeeper.reflect_on_draft(draft)
```

## Data Flow

### Review Flow
```
User Input (base, head)
    ↓
GitTools.get_diff() → diff content
    ↓
GitTools.get_changed_files() → file list
    ↓
[Reviewer] analyze_diff()
    ↓
ReviewAnalysis (category, risk, decision, issues, improvements)
    ↓
Display to user
```

### Draft & Approval Flow
```
User Input (instruction or analysis)
    ↓
[Planner] plan_action() → plan
    ↓
[Writer] draft_issue/pr() → Draft
    ↓
[Gatekeeper] reflect_on_draft() → Reflection
    ↓
save_state() → DRAFT_OUTPUT_FILE
    ↓
Display draft + reflection to user
    ↓
User runs: approve --yes
    ↓
load_state() → Draft
    ↓
GitHubTools.create_issue/pr() → Success
    ↓
Display confirmation
```

### Improve Flow
```
User Input (issue/PR number)
    ↓
GitHubTools.get_issue/pr() → Issue/PR data
    ↓
[Reviewer] Critiques for:
  - Unclear language
  - Missing info
  - Vague criteria
    ↓
Suggest improvements
    ↓
Show critique + suggestions + improved version
    ↓
User manually applies suggestions on GitHub
```

## Configuration

### Environment Variables
```bash
LLM_PROVIDER=openai                    # or 'anthropic' or 'ollama'
LLM_MODEL=gpt-4-turbo-preview          # model name for chosen provider

# Ollama-specific settings (only needed when LLM_PROVIDER=ollama)
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama:3:latest           # or other model listed by `ollama list`

OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...
GITHUB_TOKEN=ghp_...
GITHUB_REPO=owner/repo
REFLECTION_ENABLED=true
MULTI_AGENT_VERBOSE=true
AGENT_STATE_DIR=.agent_state
```

### Feature Flags
- `REFLECTION_ENABLED`: Enable quality checks
- `MULTI_AGENT_VERBOSE`: Show agent decisions

## Error Handling

**Graceful Degradation**:
- GitHub unavailable: Work in review-only mode
- LLM error: Show error, allow retry
- Invalid diff: Handle empty changes
- Bad approval state: Recover from disk

**Safety Mechanisms**:
- Always explicit approval
- No dangerous operations without confirmation
- State saved before actions
- Abort capability always available

## Extension Points

### Add New Agent
```python
class NewAgent:
    def __init__(self, llm):
        self.llm = llm
        self.name = "NewAgent"
    
    def perform_task(self, input_data):
        # Use LLM
        result = self.llm.generate_json([...])
        return result
```

### Add New Command
```python
@app.command()
def new_command(option: str = typer.Option(...)):
    """New functionality"""
    orchestrator = AgentOrchestrator()
    # Use orchestrator methods
```

### Add New Tool
```python
class NewTools:
    def operation(self):
        # Real tool integration
        pass
```

## Testing Strategy

**Unit Tests** (`test_agents.py`):
- Test each agent independently
- Mock LLM responses
- Test data structures
- Test edge cases

**Integration Tests**:
- Test agent workflow
- Test orchestrator
- Test tool integration

**Manual Testing**:
- End-to-end workflows
- Approval gates
- State persistence

## Performance Considerations

- **LLM Calls**: Minimized, cached where possible
- **Git Operations**: Use libgit2 (GitPython)
- **GitHub API**: Rate-limited, handle gracefully
- **State Size**: JSON-based, manageable
- **Memory**: Single-threaded, minimal overhead

## Security Considerations

- **API Keys**: Environment variables, not in code
- **GitHub Tokens**: Read from env, stored safely
- **Code Content**: Sent to LLM (user's responsibility)
- **No Code Execution**: Analysis only, no eval()
- **Approval Gate**: Always user approval before action

## Future Enhancements

1. **Parallel Agent Processing**: Run agents concurrently
2. **Agent Learning**: Learn from user approvals
3. **Custom Rules**: Define review rules per repo
4. **Integration**: Slack, email notifications
5. **Web UI**: Dashboard for complex workflows
6. **Metrics**: Track improvement suggestions

---

**Last Updated**: February 2026
