"""
Multi-agent system components: Reviewer, Planner, Writer, Gatekeeper
Each agent has a specific responsibility in the workflow
"""

from typing import Dict, Any, Optional, List
from dataclasses import dataclass
from enum import Enum
import json
from rich.console import Console
from rich.panel import Panel
from llm import LLMClient
from config import MULTI_AGENT_VERBOSE, REFLECTION_ENABLED

console = Console()


class ChangeCategory(Enum):
    FEATURE = "feature"
    BUGFIX = "bugfix"
    REFACTOR = "refactor"
    DOCS = "docs"
    CHORE = "chore"
    SECURITY = "security"
    UNKNOWN = "unknown"


class RiskLevel(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class ActionDecision(Enum):
    CREATE_ISSUE = "create_issue"
    CREATE_PR = "create_pr"
    NO_ACTION = "no_action"


@dataclass
class ReviewAnalysis:
    """Result of code review"""
    category: ChangeCategory
    risk_level: RiskLevel
    decision: ActionDecision
    summary: str
    issues_found: List[str]
    improvements_suggested: List[str]
    evidence: Dict[str, Any]
    confidence: float


@dataclass
class Draft:
    """Draft content for Issue or PR"""
    type: str  # "issue" or "pr"
    title: str
    body: str
    labels: Optional[List[str]] = None
    evidence: Optional[Dict[str, Any]] = None
    risk_level: Optional[str] = None


class ReviewerAgent:
    """
    REVIEWER AGENT
    Analyzes git diffs and identifies issues, improvements, and risks
    """
    
    def __init__(self, llm: Optional[LLMClient] = None):
        self.llm = llm or LLMClient()
        self.name = "Reviewer"

    def analyze_diff(self, diff: str, changed_files: List[str], 
                    commit_log: Optional[List[Dict]] = None) -> ReviewAnalysis:
        """Analyze git diff and return structured analysis"""
        
        log_msg = f"[cyan][{self.name}][/cyan] Analyzing code changes..."
        if MULTI_AGENT_VERBOSE:
            console.print(log_msg)

        prompt = f"""
Analyze this git diff and identify:
1. What type of change is this (feature, bugfix, refactor, docs, chore, security)?
2. Risk assessment (low, medium, high)
3. Specific issues or concerns
4. Suggested improvements
5. Decision: Should this create an Issue, PR, or no action needed?

Git Diff:
```
{diff[:2000]}  # First 2000 chars to avoid token limits
```

Changed Files: {', '.join(changed_files)}

{f"Commits: {json.dumps(commit_log)}" if commit_log else ""}

Return JSON with keys:
- category: one of [feature, bugfix, refactor, docs, chore, security]
- risk_level: one of [low, medium, high]
- decision: one of [create_issue, create_pr, no_action]
- summary: brief summary of changes
- issues_found: list of specific issues identified
- improvements_suggested: list of improvements
- reasoning: explain the decision
- confidence: 0.0-1.0 confidence score
"""

        result = self.llm.generate_json([
            {"role": "user", "content": prompt}
        ])

        return ReviewAnalysis(
            category=ChangeCategory(result.get("category", "unknown")),
            risk_level=RiskLevel(result.get("risk_level", "medium")),
            decision=ActionDecision(result.get("decision", "no_action")),
            summary=result.get("summary", ""),
            issues_found=result.get("issues_found", []),
            improvements_suggested=result.get("improvements_suggested", []),
            evidence={
                "reasoning": result.get("reasoning", ""),
                "files_changed": changed_files,
                "diff_preview": diff[:500],
            },
            confidence=float(result.get("confidence", 0.5))
        )


class PlannerAgent:
    """
    PLANNER AGENT
    Decides the next action based on review analysis
    Handles explicit instructions for drafting
    """
    
    def __init__(self, llm: Optional[LLMClient] = None):
        self.llm = llm or LLMClient()
        self.name = "Planner"

    def plan_action(self, analysis: ReviewAnalysis, explicit_instruction: Optional[str] = None) -> Dict[str, Any]:
        """Create action plan"""
        
        log_msg = f"[cyan][{self.name}][/cyan] Planning action..."
        if MULTI_AGENT_VERBOSE:
            console.print(log_msg)

        if explicit_instruction:
            decision = "draft_based_on_instruction"
            reasoning = f"Explicit instruction provided: {explicit_instruction}"
        else:
            decision = analysis.decision.value
            reasoning = analysis.evidence.get("reasoning", "")

        plan = {
            "decision": decision,
            "reasoning": reasoning,
            "content_type": "issue" if "issue" in decision else "pr" if "pr" in decision else None,
            "priority": "high" if analysis.risk_level == RiskLevel.HIGH else "medium" if analysis.risk_level == RiskLevel.MEDIUM else "low",
            "requires_user_approval": True,
        }

        if MULTI_AGENT_VERBOSE:
            console.print(f"[cyan][{self.name}][/cyan] Plan: {plan['decision']} (Priority: {plan['priority']})")

        return plan


class WriterAgent:
    """
    WRITER AGENT
    Drafts Issue or PR content based on review analysis or explicit instructions
    """
    
    def __init__(self, llm: Optional[LLMClient] = None):
        self.llm = llm or LLMClient()
        self.name = "Writer"

    def draft_issue(self, analysis: ReviewAnalysis, explicit_instruction: Optional[str] = None) -> Draft:
        """Draft an issue"""
        
        log_msg = f"[cyan][{self.name}][/cyan] Drafting issue..."
        if MULTI_AGENT_VERBOSE:
            console.print(log_msg)

        if explicit_instruction:
            instruction_context = f"\nUser instruction: {explicit_instruction}"
        else:
            instruction_context = f"\nBased on code review analysis: {analysis.summary}"

        prompt = f"""
Create a GitHub issue draft with the following structure:

Title: Clear, concise issue title (max 80 chars)
Body: Include sections for:
- Problem description (what is the issue?)
- Evidence (code references, error messages, etc.)
- Acceptance criteria (how to verify it's fixed?)
- Risk assessment: {analysis.risk_level.value}

Context:
- Change category: {analysis.category.value}
- Issues found: {', '.join(analysis.issues_found) if analysis.issues_found else 'None identified'}
{instruction_context}

Return JSON with keys:
- title: issue title
- body: full markdown body
- labels: suggested labels (list)
"""

        result = self.llm.generate_json([
            {"role": "user", "content": prompt}
        ])

        return Draft(
            type="issue",
            title=result.get("title", "Code Issue Detected"),
            body=result.get("body", ""),
            labels=result.get("labels", []),
            evidence=analysis.evidence,
            risk_level=analysis.risk_level.value
        )

    def draft_pr(self, analysis: ReviewAnalysis, explicit_instruction: Optional[str] = None) -> Draft:
        """Draft a PR"""
        
        log_msg = f"[cyan][{self.name}][/cyan] Drafting PR..."
        if MULTI_AGENT_VERBOSE:
            console.print(log_msg)

        if explicit_instruction:
            instruction_context = f"\nUser instruction: {explicit_instruction}"
        else:
            instruction_context = f"\nBased on code review: {analysis.summary}"

        prompt = f"""
Create a GitHub PR draft with the following structure:

Title: Clear, concise PR title (max 80 chars)
Body: Include sections for:
- Summary of changes
- Files affected
- Behavior change (before/after)
- Test plan (how was this tested?)
- Risk assessment: {analysis.risk_level.value}

Context:
- Type: {analysis.category.value}
- Improvements suggested: {', '.join(analysis.improvements_suggested) if analysis.improvements_suggested else 'None'}
{instruction_context}

Return JSON with keys:
- title: PR title
- body: full markdown body
- labels: suggested labels (list)
"""

        result = self.llm.generate_json([
            {"role": "user", "content": prompt}
        ])

        return Draft(
            type="pr",
            title=result.get("title", "Code Improvement"),
            body=result.get("body", ""),
            labels=result.get("labels", []),
            evidence=analysis.evidence,
            risk_level=analysis.risk_level.value
        )


class GatekeeperAgent:
    """
    GATEKEEPER AGENT
    Enforces human approval before any GitHub action
    Performs safety and quality checks (Reflection pattern)
    """
    
    def __init__(self, llm: Optional[LLMClient] = None):
        self.llm = llm or LLMClient()
        self.name = "Gatekeeper"

    def reflect_on_draft(self, draft: Draft) -> Dict[str, Any]:
        """Reflect on draft quality and safety (Reflection Pattern)"""
        
        log_msg = f"[cyan][{self.name}][/cyan] Performing reflection check..."
        if MULTI_AGENT_VERBOSE:
            console.print(log_msg)

        prompt = f"""
Review this {draft.type} draft for quality and safety:

Title: {draft.title}
Body: {draft.body[:1000]}
Risk Level: {draft.risk_level}

Check for:
1. Unsupported claims - any statements without evidence?
2. Missing information - incomplete sections?
3. Missing test plan - (for PRs) is testing mentioned?
4. Policy violations - does it follow community guidelines?
5. Clarity - is it clear and actionable?

Return JSON with keys:
- verdict: PASS or FAIL
- issues: list of issues found (can be empty)
- suggestions: list of suggestions for improvement
- reasoning: explain the verdict
"""

        result = self.llm.generate_json([
            {"role": "user", "content": prompt}
        ])

        reflection = {
            "verdict": result.get("verdict", "UNKNOWN"),
            "issues": result.get("issues", []),
            "suggestions": result.get("suggestions", []),
            "reasoning": result.get("reasoning", ""),
            "draft": draft,
        }

        if MULTI_AGENT_VERBOSE:
            status = "[green]✓[/green]" if reflection["verdict"] == "PASS" else "[red]✗[/red]"
            console.print(f"[cyan][{self.name}][/cyan] Reflection verdict: {status} {reflection['verdict']}")

        return reflection

    def display_draft_for_approval(self, reflection: Dict[str, Any]):
        """Display draft to user with reflection results"""
        draft = reflection["draft"]
        
        content = f"""
{draft.type.upper()} DRAFT
Title: {draft.title}
Risk Level: {draft.risk_level}
Labels: {', '.join(draft.labels) if draft.labels else 'None'}

---

{draft.body}
"""

        console.print(Panel(content, title=f"[bold]{draft.type.upper()} Draft[/bold]", 
                           border_style="blue", expand=False))

        if REFLECTION_ENABLED:
            reflection_content = f"""
[yellow]REFLECTION VERDICT: {reflection['verdict']}[/yellow]

Reasoning: {reflection['reasoning']}
"""
            if reflection["issues"]:
                reflection_content += f"\n[red]Issues Found:[/red]\n"
                for issue in reflection["issues"]:
                    reflection_content += f"  • {issue}\n"
            
            if reflection["suggestions"]:
                reflection_content += f"\n[cyan]Suggestions:[/cyan]\n"
                for suggestion in reflection["suggestions"]:
                    reflection_content += f"  • {suggestion}\n"

            console.print(Panel(reflection_content, title="[bold]Reflection Analysis[/bold]",
                               border_style="yellow", expand=False))
