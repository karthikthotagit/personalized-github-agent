"""
Orchestration layer that coordinates the multi-agent workflow
"""

from typing import Optional, Tuple
import json
from pathlib import Path
from rich.console import Console
from rich.prompt import Confirm, Prompt

from tools import GitTools, GitHubTools, save_state, load_state
from agents import (
    ReviewerAgent, PlannerAgent, WriterAgent, GatekeeperAgent,
    ReviewAnalysis, Draft
)
from llm import LLMClient
from config import AGENT_STATE_DIR, DRAFT_OUTPUT_FILE, MULTI_AGENT_VERBOSE

console = Console()


class AgentOrchestrator:
    """Coordinates multi-agent workflow"""
    
    def __init__(self, repo_path: str = ".", github_repo: Optional[str] = None):
        self.repo_path = repo_path
        self.git = GitTools(repo_path)
        
        try:
            self.github = GitHubTools(repo=github_repo)
        except (ValueError, Exception) as e:
            console.print(f"[yellow]GitHub integration disabled: {e}[/yellow]")
            self.github = None
        
        self.llm = LLMClient()
        
        # Initialize agents
        self.reviewer = ReviewerAgent(self.llm)
        self.planner = PlannerAgent(self.llm)
        self.writer = WriterAgent(self.llm)
        self.gatekeeper = GatekeeperAgent(self.llm)

    def review_changes(self, base: Optional[str] = None, head: Optional[str] = None) -> Optional[ReviewAnalysis]:
        """
        TASK 1: Review Changes
        Analyze git diff and provide comprehensive analysis
        """
        console.print("[bold]📋 TASK 1: Review Changes[/bold]")
        
        diff = self.git.get_diff(base, head)
        if not diff:
            console.print("[yellow]No changes found[/yellow]")
            return None
        
        changed_files = self.git.get_changed_files(base, head)
        commit_log = self.git.get_commit_log(base or "HEAD~5", head or "HEAD") if base else None
        
        # Reviewer analyzes
        analysis = self.reviewer.analyze_diff(diff, changed_files, commit_log)
        
        # Display analysis
        self._display_analysis(analysis)
        return analysis

    def _display_analysis(self, analysis: ReviewAnalysis):
        """Display review analysis results"""
        from rich.table import Table
        
        table = Table(title="Review Analysis Results")
        table.add_column("Metric", style="cyan")
        table.add_column("Value", style="green")
        
        table.add_row("Category", analysis.category.value)
        table.add_row("Risk Level", analysis.risk_level.value)
        table.add_row("Decision", analysis.decision.value)
        table.add_row("Confidence", f"{analysis.confidence:.1%}")
        table.add_row("Summary", analysis.summary)
        
        console.print(table)
        
        if analysis.issues_found:
            console.print("\n[bold red]Issues Found:[/bold red]")
            for issue in analysis.issues_found:
                console.print(f"  • {issue}")
        
        if analysis.improvements_suggested:
            console.print("\n[bold cyan]Improvements Suggested:[/bold cyan]")
            for improvement in analysis.improvements_suggested:
                console.print(f"  • {improvement}")

    def draft_from_review(self, analysis: ReviewAnalysis) -> Optional[Draft]:
        """
        TASK 2: Draft Issue or PR from Review
        Creates draft based on analysis decision
        """
        console.print("\n[bold]📝 TASK 2: Draft from Review[/bold]")
        
        # Planner decides action
        plan = self.planner.plan_action(analysis)
        
        if plan["decision"] == "no_action":
            console.print("[yellow]No action needed based on analysis[/yellow]")
            return None
        
        # Writer creates draft
        if "issue" in plan["decision"]:
            draft = self.writer.draft_issue(analysis)
        elif "pr" in plan["decision"]:
            draft = self.writer.draft_pr(analysis)
        else:
            return None
        
        # Gatekeeper reflects
        reflection = self.gatekeeper.reflect_on_draft(draft)
        self.gatekeeper.display_draft_for_approval(reflection)
        
        # Save for approval
        state = {
            "reflection": {
                "verdict": reflection["verdict"],
                "issues": reflection["issues"],
                "suggestions": reflection["suggestions"],
            },
            "draft": {
                "type": draft.type,
                "title": draft.title,
                "body": draft.body,
                "labels": draft.labels,
                "risk_level": draft.risk_level,
            }
        }
        save_state(state, DRAFT_OUTPUT_FILE)
        
        return draft

    def draft_explicit(self, instruction: str, content_type: str = "issue") -> Optional[Draft]:
        """
        TASK 2: Draft Issue or PR from Explicit Instruction
        Creates draft based on user's explicit instruction
        """
        console.print("\n[bold]📝 TASK 2: Draft from Explicit Instruction[/bold]")
        console.print(f"Instruction: {instruction}")
        
        # Create minimal analysis for writer
        minimal_analysis = ReviewAnalysis(
            category=None,
            risk_level=None,
            decision=None,
            summary=instruction,
            issues_found=[],
            improvements_suggested=[],
            evidence={"instruction": instruction},
            confidence=0.5
        )
        
        # Writer creates draft based on instruction
        if content_type == "issue":
            draft = self.writer.draft_issue(minimal_analysis, explicit_instruction=instruction)
        else:
            draft = self.writer.draft_pr(minimal_analysis, explicit_instruction=instruction)
        
        # Gatekeeper reflects
        reflection = self.gatekeeper.reflect_on_draft(draft)
        self.gatekeeper.display_draft_for_approval(reflection)
        
        # Save for approval
        state = {
            "reflection": {
                "verdict": reflection["verdict"],
                "issues": reflection["issues"],
                "suggestions": reflection["suggestions"],
            },
            "draft": {
                "type": draft.type,
                "title": draft.title,
                "body": draft.body,
                "labels": draft.labels,
                "risk_level": draft.risk_level or "unknown",
            }
        }
        save_state(state, DRAFT_OUTPUT_FILE)
        
        return draft

    def approve_and_create(self) -> bool:
        """
        User approval gate
        Creates issue or PR if approved
        """
        state = load_state(DRAFT_OUTPUT_FILE)
        if not state:
            console.print("[red]No draft to approve[/red]")
            return False
        
        draft_data = state.get("draft", {})
        console.print("\n[bold cyan]Ready to create:[/bold cyan]")
        console.print(f"Type: {draft_data['type'].upper()}")
        console.print(f"Title: {draft_data['title']}")
        
        if not Confirm.ask("Create on GitHub?", default=False):
            console.print("[yellow]Creation aborted by user[/yellow]")
            return False
        
        if not self.github:
            console.print("[red]GitHub integration not configured[/red]")
            return False
        
        try:
            if draft_data["type"] == "issue":
                return self.github.create_issue(
                    title=draft_data["title"],
                    body=draft_data["body"],
                    labels=draft_data.get("labels", [])
                )
            else:
                # For PR, need branch info
                branch = Prompt.ask("Branch name for PR", default="feature/auto-generated")
                return self.github.create_pull_request(
                    title=draft_data["title"],
                    body=draft_data["body"],
                    head=branch,
                    base="main"
                )
        except Exception as e:
            console.print(f"[red]Error creating on GitHub: {e}[/red]")
            return False

    def improve_issue(self, issue_number: int) -> bool:
        """
        TASK 3: Improve Existing Issue
        Analyzes and suggests improvements
        """
        console.print(f"\n[bold]🔧 TASK 3: Improve Issue #{issue_number}[/bold]")
        
        if not self.github:
            console.print("[red]GitHub integration not configured[/red]")
            return False
        
        issue_data = self.github.get_issue(issue_number)
        if not issue_data:
            return False
        
        # Reviewer critiques the issue
        prompt = f"""
Critique this GitHub issue and suggest improvements:

Title: {issue_data['title']}
Body: {issue_data['body']}

Identify:
1. Unclear or missing information
2. Vague language that should be clarified
3. Missing acceptance criteria
4. Missing severity/priority level
5. Opportunities for structure improvement

Return JSON with keys:
- issues: list of problems identified
- suggestions: list of specific improvements
- improved_body: suggested improved version of the body
"""
        
        result = self.llm.generate_json([
            {"role": "user", "content": prompt}
        ])
        
        # Display critique
        console.print("\n[bold red]Critique Results:[/bold red]")
        for issue in result.get("issues", []):
            console.print(f"  ❌ {issue}")
        
        console.print("\n[bold cyan]Suggestions for Improvement:[/bold cyan]")
        for suggestion in result.get("suggestions", []):
            console.print(f"  ✓ {suggestion}")
        
        # Display improved version
        from rich.panel import Panel
        improved_body = result.get("improved_body", issue_data['body'])
        console.print(Panel(improved_body, title="[bold]Suggested Improved Version[/bold]",
                           border_style="green"))
        
        return True

    def improve_pr(self, pr_number: int) -> bool:
        """
        TASK 3: Improve Existing PR
        Analyzes and suggests improvements
        """
        console.print(f"\n[bold]🔧 TASK 3: Improve PR #{pr_number}[/bold]")
        
        if not self.github:
            console.print("[red]GitHub integration not configured[/red]")
            return False
        
        pr_data = self.github.get_pull_request(pr_number)
        if not pr_data:
            return False
        
        # Reviewer critiques the PR
        prompt = f"""
Critique this GitHub Pull Request and suggest improvements:

Title: {pr_data['title']}
Body: {pr_data['body']}
Files Changed: {', '.join(pr_data['files'])}

Identify:
1. Unclear or missing information
2. Vague language that should be clarified
3. Missing test plan or testing details
4. Missing behavior change explanation
5. Missing files affected section
6. Structure and clarity issues

Return JSON with keys:
- issues: list of problems identified
- suggestions: list of specific improvements
- improved_body: suggested improved version of the body
"""
        
        result = self.llm.generate_json([
            {"role": "user", "content": prompt}
        ])
        
        # Display critique
        console.print("\n[bold red]Critique Results:[/bold red]")
        for issue in result.get("issues", []):
            console.print(f"  ❌ {issue}")
        
        console.print("\n[bold cyan]Suggestions for Improvement:[/bold cyan]")
        for suggestion in result.get("suggestions", []):
            console.print(f"  ✓ {suggestion}")
        
        # Display improved version
        from rich.panel import Panel
        improved_body = result.get("improved_body", pr_data['body'])
        console.print(Panel(improved_body, title="[bold]Suggested Improved Version[/bold]",
                           border_style="green"))
        
        return True
