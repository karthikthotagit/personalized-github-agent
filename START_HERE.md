👋 **Welcome to the GitHub Repository Agent!**

## 📌 Start Here

You've just accessed a **production-ready multi-agent AI system** for GitHub repository intelligence.

### ⚡ 30-Second Summary
This system can:
1. **Review** your code changes and identify issues
2. **Draft** GitHub Issues or PRs automatically
3. **Improve** existing Issues/PRs with suggestions

All through a simple CLI with 4 required design patterns: Planning, Tool Use, Reflection, Multi-Agent.

---

## 🚀 Get Started in 3 Steps

### Step 1: Read Quick Start (5 min)
👉 **[QUICK_START.md](QUICK_START.md)**

Everything you need to install and run it.

### Step 2: Configure API Keys (2 min)
```bash
# Copy environment template
cp .env.example .env

# Edit with your keys
nano .env
# Required:
# - OPENAI_API_KEY (or ANTHROPIC_API_KEY)
# - GITHUB_TOKEN
# - GITHUB_REPO (owner/repo)
```

### Step 3: Run Setup (3 min)
```bash
bash setup.sh
source venv/bin/activate
python main.py status
```

**That's it!** You're ready to use it.

---

## 📚 Documentation Map

| Document | Purpose | Time |
|----------|---------|------|
| [QUICK_START.md](QUICK_START.md) | Get it working fast | 5 min |
| [README.md](README.md) | Complete command reference | 30 min |
| [ARCHITECTURE.md](ARCHITECTURE.md) | Understand the design | 30 min |
| [IMPLEMENTATION_SUMMARY.md](IMPLEMENTATION_SUMMARY.md) | What was built | 10 min |
| [PROJECT_OVERVIEW.md](PROJECT_OVERVIEW.md) | Visual overview | 10 min |
| [DEPLOYMENT.md](DEPLOYMENT.md) | Deploy & troubleshoot | 15 min |
| [INDEX.md](INDEX.md) | Documentation index | 5 min |

**New here?** → Start with [QUICK_START.md](QUICK_START.md)
**Want to learn?** → Read [ARCHITECTURE.md](ARCHITECTURE.md)
**Need help?** → Check [README.md](README.md) FAQ section

---

## 🎯 Three Core Tasks

### Task 1: Review Code
```bash
python main.py review --base main
```
Analyzes diffs, finds issues, assesses risk

### Task 2: Draft Issues/PRs
```bash
python main.py review-and-draft --base main
python main.py draft --instruction "Add validation" --issue
python main.py approve --yes
```
Creates structured issues or PRs with human approval

### Task 3: Improve Existing
```bash
python main.py improve --issue 42
python main.py improve --pr 17
```
Critiques and suggests improvements

---

## 🏗️ Four Agents

```
[REVIEWER] → [PLANNER] → [WRITER] → [GATEKEEPER]
   🔍         📋         ✍️         🚪
Analyzes   Plans       Drafts    Validates
```

Each agent has a clear role. The Gatekeeper enforces human approval before any GitHub action.

---

## 📖 Learning Path

### 👤 For Users
1. [QUICK_START.md](QUICK_START.md) - Get it working
2. [README.md](README.md) - Learn all commands
3. `python examples.py` - See examples

### 👨‍💻 For Developers
1. [ARCHITECTURE.md](ARCHITECTURE.md) - Understand design
2. [agents.py](agents.py) - Review agents
3. [test_agents.py](test_agents.py) - Study tests

### 🚀 For DevOps
1. [DEPLOYMENT.md](DEPLOYMENT.md) - Deploy
2. `bash setup.sh` - Automate setup
3. [QUICK_START.md](QUICK_START.md) - Troubleshoot

---

## 🎬 Try It Now

```bash
# 1. Setup (if not done)
bash setup.sh && source venv/bin/activate

# 2. Check status
python main.py status

# 3. See examples
python examples.py

# 4. Try a review (in a repo with changes)
cd /path/to/your/repo
/path/to/github-agent/venv/bin/python main.py review

# 5. Try drafting
python main.py draft --instruction "Add validation" --issue
python main.py approve --yes
```

---

## ✨ Key Features

✅ **Multi-Agent System**
- 4 agents (Reviewer, Planner, Writer, Gatekeeper)
- Clear separation of concerns
- Visible in console output

✅ **Design Patterns**
- Planning: Explicit planning phase
- Tool Use: Real git/GitHub APIs
- Reflection: Quality validation
- Multi-Agent: Coordinated workflow

✅ **Safety Features**
- Human approval required
- Draft shown before creation
- Safe abort capability
- State persistence

✅ **Integration**
- Git operations (GitPython)
- GitHub API (PyGithub)
- LLM support (OpenAI, Anthropic)
- CLI (Typer with Rich UI)

---

## 📊 Project Structure

```
github-agent/
├── main.py                 ← CLI (start here for usage)
├── agents.py              ← The 4 agents
├── orchestrator.py        ← Workflow coordination
├── tools.py               ← Git & GitHub integration
├── llm.py                 ← LLM abstraction
├── config.py              ← Configuration
├── test_agents.py         ← Unit tests
├── examples.py            ← Interactive examples
├── requirements.txt       ← Dependencies
├── setup.sh               ← Quick setup
├── .env.example           ← Config template
└── docs/
    ├── README.md                    ← Full guide
    ├── QUICK_START.md               ← Quick setup
    ├── ARCHITECTURE.md              ← System design
    ├── IMPLEMENTATION_SUMMARY.md    ← What's built
    ├── PROJECT_OVERVIEW.md          ← Visual overview
    ├── DEPLOYMENT.md                ← Deploy & troubleshoot
    └── INDEX.md                     ← Doc index
```

---

## ⚡ Common Commands

```bash
# Review code
python main.py review --base main

# Auto-draft and review
python main.py review-and-draft --base main

# Draft from instruction
python main.py draft --instruction "Your idea" --issue

# Approve and create
python main.py approve --yes

# Improve issue
python main.py improve --issue 42

# Check status
python main.py status

# Show help
python main.py --help
```

---

## 🆘 Troubleshooting

**Can't find the agent?**
- You're in the right place! Continue below...

**Setup not working?**
- Check [QUICK_START.md](QUICK_START.md#setup-instructions)

**Commands not working?**
- Check [README.md](README.md#faq)

**Want to understand it?**
- Read [ARCHITECTURE.md](ARCHITECTURE.md)

**Need examples?**
- Run `python examples.py`

---

## 🎓 What You'll Learn

By using this system, you'll learn about:
- ✅ Multi-agent AI systems
- ✅ Design patterns in action
- ✅ Tool integration best practices
- ✅ Safety gates and approval workflows
- ✅ CLI design with Python
- ✅ GitHub automation
- ✅ LLM integration patterns

---

## 📞 Quick Help

| Question | Answer |
|----------|--------|
| **How do I start?** | Read [QUICK_START.md](QUICK_START.md) |
| **How do I use it?** | Run `python main.py --help` |
| **How does it work?** | Read [ARCHITECTURE.md](ARCHITECTURE.md) |
| **What was built?** | Read [IMPLEMENTATION_SUMMARY.md](IMPLEMENTATION_SUMMARY.md) |
| **Show me examples** | Run `python examples.py` |
| **I have an error** | Check [DEPLOYMENT.md](DEPLOYMENT.md#troubleshooting) |

---

## 🎉 Ready?

### Option A: Fast Track (10 minutes)
1. Read [QUICK_START.md](QUICK_START.md)
2. Run `bash setup.sh`
3. Configure `.env`
4. Try `python main.py status`

### Option B: Deep Understanding (1 hour)
1. Read [PROJECT_OVERVIEW.md](PROJECT_OVERVIEW.md)
2. Read [ARCHITECTURE.md](ARCHITECTURE.md)
3. Run `python examples.py`
4. Study [agents.py](agents.py)
5. Deploy & test

### Option C: Just Show Me (5 minutes)
```bash
bash setup.sh
source venv/bin/activate
python examples.py A    # See multi-agent workflow
```

---

## 🏆 What You Get

✅ **Production-Ready Code** (~1,800 lines)
✅ **Comprehensive Docs** (~1,500 lines)
✅ **Unit Tests** (~300 lines)
✅ **Interactive Examples** (~400 lines)
✅ **All 4 Design Patterns** - Clearly demonstrated
✅ **All 3 Core Tasks** - Fully implemented
✅ **Human Approval Gates** - Safety first
✅ **Tool Integration** - Real APIs, no fakes

---

## 🚀 Next Steps

1. **Read**: [QUICK_START.md](QUICK_START.md) (5 min)
2. **Setup**: `bash setup.sh` (2 min)
3. **Configure**: Edit `.env` (1 min)
4. **Test**: `python main.py status` (1 min)
5. **Learn**: `python examples.py` (10 min)
6. **Use**: `python main.py review` (5 min)

**Total time to first use: ~25 minutes**

---

## 📫 Questions?

### Documentation
- 📖 [QUICK_START.md](QUICK_START.md) - Quick setup
- 📖 [README.md](README.md) - Complete guide
- 📖 [ARCHITECTURE.md](ARCHITECTURE.md) - How it works
- 📖 [DEPLOYMENT.md](DEPLOYMENT.md) - Troubleshooting

### Code
- 🐍 [main.py](main.py) - CLI code
- 🐍 [agents.py](agents.py) - Agent implementations
- 🐍 [test_agents.py](test_agents.py) - Tests with examples

### Examples
- 🎬 `python examples.py` - Interactive scenarios
- 🎬 `python examples.py A` - Multi-agent workflow
- 🎬 `python examples.py P` - Pattern explanation

---

**Welcome aboard! 🚀**

The GitHub Repository Agent is ready to help you review code, draft issues and PRs, and improve your GitHub workflow.

**Start with [QUICK_START.md](QUICK_START.md) →**

---

**Project**: Personalized GitHub Repository Agent
**Status**: ✅ Production Ready
**Version**: 1.0
**Date**: February 26, 2026
