# GitHub Repository Agent - Quick Start Guide

## 🎯 What This Does

A multi-agent AI system that:
1. **Reviews** your code changes and identifies issues
2. **Drafts** GitHub Issues or PRs with your approval
3. **Improves** existing Issues/PRs with suggestions

## ⚡ 5-Minute Setup

### 1. Install
```bash
cd /Users/karthikthota/Desktop/Week5and6/github-agent
bash setup.sh
source venv/bin/activate
```

### 2. Configure
```bash
# Edit .env with your API keys
nano .env

# Required keys:
# - OPENAI_API_KEY (get from https://platform.openai.com/api-keys)
# - GITHUB_TOKEN (get from GitHub Settings)
# - GITHUB_REPO (your-username/your-repo)
```

### 3. Test
```bash
python main.py status
```

## 🚀 Try It Now

### Review Your Code
```bash
# Make some changes in your repo
git add .

# Review them
python main.py review

# You'll see:
# ✓ Risk assessment
# ✓ Issues identified
# ✓ Improvement suggestions
# ✓ Recommendation (create issue, PR, or skip)
```

### Auto-Draft Issue/PR
```bash
# Review and automatically draft
python main.py review-and-draft --base main

# Review the draft shown on screen
# Then approve
python main.py approve --yes
```

### Draft With Your Instructions
```bash
# Tell the agent what to create
python main.py draft \
  --instruction "Add rate limiting to the login endpoint" \
  --issue

# Review the draft
# Then approve
python main.py approve --yes
```

### Improve an Existing Issue
```bash
# Analyze issue #42
python main.py improve --issue 42

# You'll get:
# ✓ Critique of issues/vagueness
# ✓ Concrete suggestions
# ✓ Improved version of the issue
```

## 📊 How It Works (The 4 Agents)

```
Your Code
    ↓
[REVIEWER] Analyzes & finds issues
    ↓
[PLANNER] Decides what to do (issue/PR/skip)
    ↓
[WRITER] Drafts the content
    ↓
[GATEKEEPER] Checks quality + waits for your approval
    ↓
[You] Review & Approve
    ↓
GitHub Action (create issue/PR)
```

## 🎬 Common Workflows

### Workflow 1: Find Problems, Fix Them
```bash
git add .
python main.py review                    # See what's wrong
python main.py review-and-draft --base main
python main.py approve --yes             # Create issue automatically
```

### Workflow 2: Propose a Change
```bash
# No changes needed - just tell the agent
python main.py draft \
  --instruction "Refactor the pricing calculation" \
  --pr

python main.py approve --yes
```

### Workflow 3: Fix Vague Issues
```bash
python main.py improve --issue 42
# Read suggestions
# Manually improve the issue on GitHub
```

## 📋 All Commands

```bash
# Review code changes
python main.py review --base main

# Auto review + draft
python main.py review-and-draft --base main

# Draft from instruction
python main.py draft --instruction "Your idea" --issue
python main.py draft --instruction "Your idea" --pr

# Approve or reject
python main.py approve --yes
python main.py approve --no

# Improve existing issue/PR
python main.py improve --issue 42
python main.py improve --pr 17

# Check status
python main.py status

# Help
python main.py --help
```

## 🔐 Safety Features

✅ **Human Approval Required**: No automatic creation on GitHub
✅ **Quality Checks**: Gatekeeper validates before showing draft
✅ **Safe Abort**: Rejecting doesn't make any changes
✅ **Evidence-Based**: All decisions backed by code analysis

## ❓ FAQs

**Q: Can it push code directly to GitHub?**
A: No! It only creates Issues and PRs. All code must be in your branch first.

**Q: Is my code sent to external AI?**
A: Yes, the LLM sees your code diff for analysis. Use your own API keys (OpenAI/Anthropic).

**Q: Can I use different AI models?**
A: Yes! Set `LLM_PROVIDER` to one of:
     - `openai` (requires OpenAI API key)
     - `anthropic` (requires Anthropic API key)
     - `ollama` (uses a local Ollama model; configure `OLLAMA_BASE_URL` and
         `OLLAMA_MODEL` accordingly)

**Q: What if the draft is bad?**
A: Just reject it with `python main.py approve --no`. Nothing gets created.

## 🆘 Troubleshooting

**"GitHub integration not configured"**
→ Edit .env with GITHUB_TOKEN and GITHUB_REPO

**"LLM Error"**
→ Check your API key is correct and has credits

**"No changes found"**
→ You need either uncommitted changes or specify --base and --head

## 📚 See More

```bash
# Run example scenarios
python examples.py

# See all examples
python examples.py A    # Multi-agent workflow
python examples.py P    # Design patterns used
python examples.py S    # Setup instructions
```

## 🎓 Learn The Patterns

The agent uses 4 required patterns:

1. **Planning**: Explicit decision before action
2. **Tool Use**: Real git/GitHub API (no fake data)
3. **Reflection**: Quality checks before approval
4. **Multi-Agent**: Clear agent roles in output

See `examples.py` for details on each pattern.

---

**Next**: Edit `.env` with your API keys and try `python main.py status`!
