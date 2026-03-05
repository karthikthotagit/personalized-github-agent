#!/usr/bin/env python3
"""
Example workflows demonstrating the GitHub Repository Agent
Run these examples to see how the multi-agent system works
"""

import sys
from pathlib import Path
from rich.console import Console

console = Console()


def print_section(title):
    """Print a formatted section header"""
    console.print(f"\n{'='*60}")
    console.print(f"[bold cyan]{title}[/bold cyan]")
    console.print('='*60)


def example_1_basic_review():
    """Example 1: Basic code review"""
    print_section("EXAMPLE 1: Review Your Code Changes")
    
    console.print("""
This example shows how to analyze uncommitted changes:

[cyan]Command:[/cyan]
  python main.py review

[cyan]What happens:[/cyan]
  1. [Reviewer] Analyzes all uncommitted changes
  2. Categorizes as: feature, bugfix, refactor, docs, chore, security
  3. Assesses risk: low, medium, high
  4. Identifies specific issues with evidence
  5. Suggests improvements
  6. Recommends action: create issue, create PR, or no action

[cyan]Output:[/cyan]
  • Risk assessment table
  • List of issues found (with evidence)
  • Suggested improvements
  • Confidence score
""")


def example_2_review_branch():
    """Example 2: Review between branches"""
    print_section("EXAMPLE 2: Review Changes Between Branches")
    
    console.print("""
Compare changes between branches:

[cyan]Command:[/cyan]
  python main.py review --base main

[cyan]What happens:[/cyan]
  1. Gets all commits between 'main' and current branch
  2. Analyzes full diff
  3. Shows risk assessment and recommendations

[cyan]Other options:[/cyan]
  python main.py review --base HEAD~3 --head HEAD    # Review last 3 commits
  python main.py review --base v1.0 --head HEAD       # Review since tag
""")


def example_3_auto_draft():
    """Example 3: Automatic draft from review"""
    print_section("EXAMPLE 3: Auto-Draft Issue/PR From Review")
    
    console.print("""
Automatically create draft from review analysis:

[cyan]Command:[/cyan]
  python main.py review-and-draft --base main

[cyan]What happens:[/cyan]
  1. [Reviewer] Analyzes changes
  2. [Planner] Decides: create issue, PR, or no action
  3. [Writer] Drafts content (title, body, evidence)
  4. [Gatekeeper] Reflects on draft quality
     - Checks for unsupported claims
     - Validates completeness
     - Checks for missing test plan (PRs)
  5. Shows draft to you for approval

[cyan]Reflection Verdict:[/cyan]
  • PASS: Draft is complete and ready
  • FAIL: Draft needs improvements
""")


def example_4_explicit_draft():
    """Example 4: Explicit instruction-based draft"""
    print_section("EXAMPLE 4: Draft With Your Own Instructions")
    
    console.print("""
Create a draft from your explicit instructions:

[cyan]Draft Issue:[/cyan]
  python main.py draft \\
    --instruction "Add rate limiting to login endpoint" \\
    --issue

[cyan]Draft PR:[/cyan]
  python main.py draft \\
    --instruction "Refactor duplicated pricing logic" \\
    --pr

[cyan]What happens:[/cyan]
  1. [Writer] Reads your instruction
  2. Generates title and body based on context
  3. [Gatekeeper] Reflects on quality
  4. Shows draft for your approval

[cyan]Examples of instructions:[/cyan]
  • "Add input validation to all API endpoints"
  • "Fix N+1 query problem in user service"
  • "Refactor authentication middleware"
  • "Document API response structure"
""")


def example_5_approve():
    """Example 5: Approve and create"""
    print_section("EXAMPLE 5: Approve and Create on GitHub")
    
    console.print("""
After reviewing the draft, approve it:

[cyan]Approve automatically:[/cyan]
  python main.py approve --yes

[cyan]Interactive approval:[/cyan]
  python main.py approve    # You'll be prompted

[cyan]Reject draft:[/cyan]
  python main.py approve --no

[cyan]What happens:[/cyan]
  1. [Gatekeeper] Validates user approval
  2. Calls GitHub API to create issue or PR
  3. Shows confirmation
  4. ✓ Created successfully

[cyan]Safety Features:[/cyan]
  • No silent creation - always explicit approval
  • Safe abort - rejecting doesn't change anything
  • Reflection checks - quality assured before showing
""")


def example_6_improve_issue():
    """Example 6: Improve existing issue"""
    print_section("EXAMPLE 6: Improve An Existing Issue")
    
    console.print("""
Analyze and suggest improvements for an existing issue:

[cyan]Command:[/cyan]
  python main.py improve --issue 42

[cyan]What happens:[/cyan]
  1. [Reviewer] Fetches the issue from GitHub
  2. Analyzes for unclear language, missing info, vague criteria
  3. [Writer] Creates critique and improvement suggestions
  4. Shows:
     - Specific problems identified
     - Detailed suggestions
     - Improved version of the issue body

[cyan]Critique includes:[/cyan]
  • Missing acceptance criteria
  • Vague problem description
  • Missing severity level
  • Unclear expected behavior
  • Missing test criteria

[cyan]Then:[/cyan]
  • Manually apply suggestions to the issue on GitHub
  • Update title, description, and acceptance criteria
""")


def example_7_improve_pr():
    """Example 7: Improve existing PR"""
    print_section("EXAMPLE 7: Improve An Existing Pull Request")
    
    console.print("""
Analyze and suggest improvements for an existing PR:

[cyan]Command:[/cyan]
  python main.py improve --pr 17

[cyan]What happens:[/cyan]
  1. [Reviewer] Fetches the PR from GitHub
  2. Analyzes structure and completeness
  3. [Writer] Creates critique and improvements
  4. Shows:
     - Specific problems identified
     - Detailed suggestions
     - Improved version of the PR body

[cyan]Critique includes:[/cyan]
  • Missing test plan
  • Unclear behavior change description
  • Missing files affected section
  • Incomplete summary
  • Missing risk assessment

[cyan]Then:[/cyan]
  • Manually apply suggestions to the PR on GitHub
  • Update description with improvements
""")


def example_8_status():
    """Example 8: Check agent status"""
    print_section("EXAMPLE 8: Check Agent Status")
    
    console.print("""
Check current agent state:

[cyan]Command:[/cyan]
  python main.py status

[cyan]Shows:[/cyan]
  • Current git branch
  • Pending draft (if any) - ready for approval
  • LLM provider and model
  • Configuration summary

[cyan]Use when:[/cyan]
  • Forgot what draft you were working on
  • Need to check current configuration
  • Debugging agent state
""")


def multi_agent_flow():
    """Show multi-agent workflow"""
    print_section("MULTI-AGENT WORKFLOW OVERVIEW")
    
    console.print("""
[cyan]The Four Agents:[/cyan]

1. [bold yellow]REVIEWER[/bold yellow] 🔍
   Responsibility: Analyze code, identify issues
   Inputs: Git diff, changed files, commit logs
   Outputs: Analysis with issues, improvements, risk level
   
2. [bold yellow]PLANNER[/bold yellow] 📋
   Responsibility: Decide action (create issue, PR, skip)
   Inputs: Review analysis or explicit instruction
   Outputs: Action plan with priority
   
3. [bold yellow]WRITER[/bold yellow] ✍️
   Responsibility: Draft issue or PR content
   Inputs: Review analysis and action plan
   Outputs: Complete draft with evidence and structure
   
4. [bold yellow]GATEKEEPER[/bold yellow] 🚪
   Responsibility: Validate quality, enforce approval, reflect
   Inputs: Draft content
   Outputs: Reflection verdict (PASS/FAIL) + user approval
   
[cyan]Example Flow:[/cyan]

User: "Review my changes"
  ↓
[Reviewer] Analyzes diff → "Found SQL injection risk"
  ↓
[Planner] Decides → "Create security issue"
  ↓
[Writer] Drafts → "Title: SQL Injection Risk, Body: ..."
  ↓
[Gatekeeper] Reflects → "PASS - Complete draft with evidence"
  ↓
[Gatekeeper] Shows to user
  ↓
User: "Approve"
  ↓
[Gatekeeper] Creates on GitHub → ✓ Success
""")


def patterns_used():
    """Show required patterns"""
    print_section("REQUIRED DESIGN PATTERNS")
    
    console.print("""
[cyan]1. PLANNING PATTERN ✅[/cyan]
   • Explicit planning step before any action
   • Planner agent defines scope and strategy
   • Clear decision reasoning documented
   • Example: "Decision: create_issue, Reason: High-risk security issue"

[cyan]2. TOOL USE PATTERN ✅[/cyan]
   • Real git operations (no fabricated diffs)
   • Real GitHub API calls
   • State persistence (JSON artifacts)
   • No hallucinated content or made-up changes
   • Tools:
     - GitTools: git diff, file reads, logs
     - GitHubTools: issue/PR fetch, create
     - LLMClient: reasoning and drafting

[cyan]3. REFLECTION PATTERN ✅[/cyan]
   • Gatekeeper critically evaluates draft
   • Checks for:
     - Unsupported claims (do we have evidence?)
     - Missing sections (is it complete?)
     - Quality issues (is it actionable?)
     - Policy violations (does it follow standards?)
   • Produces verdict: PASS or FAIL
   • Artifact: Reflection verdict shown to user

[cyan]4. MULTI-AGENT PATTERN ✅[/cyan]
   • Clear separation of concerns
   • Each agent has single responsibility
   • Agent decisions identifiable in output
   • Output format: [AgentName] Description
   • Orchestrator coordinates workflow
   • Example:
     [Reviewer] Analyzing code changes...
     [Planner] Planning action...
     [Writer] Drafting issue...
     [Gatekeeper] Reflection verdict: PASS
""")


def setup_instructions():
    """Setup and configuration instructions"""
    print_section("SETUP INSTRUCTIONS & LLM CONFIGURATION")
    
    console.print("""
[bold cyan]Quick Setup:[/bold cyan]
  1. bash setup.sh
  2. cp .env.example .env
  3. Edit .env with your configuration
  4. python main.py status

[bold cyan]LLM Provider Options (Choose One):[/bold cyan]

[yellow]1. OpenAI (Cloud - Best Quality)[/yellow]
   export LLM_PROVIDER=openai
   export LLM_MODEL=gpt-4-turbo-preview
   export OPENAI_API_KEY=sk-...

[yellow]2. Anthropic Claude (Cloud - Great Reasoning)[/yellow]
   export LLM_PROVIDER=anthropic
   export LLM_MODEL=claude-3-opus-20240229
   export ANTHROPIC_API_KEY=sk-ant-...

    [yellow]3. Ollama (Local & Offline - Privacy First) 🚀[/yellow]
   Step 1: Install Ollama from https://ollama.ai (or use `curl https://ollama.ai/install.sh | sh`)
   Step 2: Check available models with `ollama list` and pull one if needed (e.g. `ollama pull llama2` or `ollama pull llama:3:latest`).
   Step 3: Start server: `ollama serve`
   Step 4: Configure:
     export LLM_PROVIDER=ollama
     export OLLAMA_BASE_URL=http://localhost:11434
     export OLLAMA_MODEL=<model-name>  # use the exact name from `ollama list`
   
   Popular Ollama models:
     • mistral (7B, fast & good)
     • llama2 (7B/13B/70B options)
     • neural-chat (7B, chat-optimized)
     • vicuna (7B/13B, strong reasoning)

[bold cyan]GitHub Configuration:[/bold cyan]
  export GITHUB_TOKEN=ghp_...
  export GITHUB_REPO=owner/repo

[bold cyan]Which LLM to choose?[/bold cyan]
  • Production: OpenAI (best quality & speed)
  • Privacy/Offline: Ollama (local, no costs)
  • Balanced: Anthropic (great reasoning)
""")


def main():
    """Run all examples"""
    console.print("[bold cyan]GitHub Repository Agent - Examples & Usage Guide[/bold cyan]\n")
    
    examples = [
        ("1", "Basic Code Review", example_1_basic_review),
        ("2", "Review Between Branches", example_2_review_branch),
        ("3", "Auto-Draft From Review", example_3_auto_draft),
        ("4", "Explicit Instruction Draft", example_4_explicit_draft),
        ("5", "Approve & Create", example_5_approve),
        ("6", "Improve Issue", example_6_improve_issue),
        ("7", "Improve PR", example_7_improve_pr),
        ("8", "Check Status", example_8_status),
        ("A", "Multi-Agent Workflow", multi_agent_flow),
        ("P", "Design Patterns", patterns_used),
        ("S", "Setup Instructions", setup_instructions),
    ]
    
    if len(sys.argv) > 1:
        choice = sys.argv[1].upper()
        for key, title, func in examples:
            if key == choice:
                func()
                return
        console.print(f"[red]Unknown example: {choice}[/red]")
    else:
        # Show menu
        console.print("[bold cyan]Available Examples:[/bold cyan]\n")
        for key, title, _ in examples:
            console.print(f"  {key}) {title}")
        
        console.print(f"\n[cyan]Run: python examples.py <NUMBER or LETTER>[/cyan]")
        console.print(f"[cyan]Example: python examples.py 1[/cyan]\n")
        
        # Show all
        for _, _, func in examples:
            func()


if __name__ == "__main__":
    main()
