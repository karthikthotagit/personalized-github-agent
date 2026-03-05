#!/usr/bin/env python3
"""
GitHub Repository Agent CLI
Multi-agent system for code review, drafting issues/PRs, and improving existing ones
"""

import typer
from typing import Optional
from pathlib import Path
from rich.console import Console

from orchestrator import AgentOrchestrator

app = typer.Typer(help="Personalized GitHub Repository Agent")
console = Console()


@app.command()
def review(
    base: Optional[str] = typer.Option(None, help="Base branch/commit (e.g., 'main', 'HEAD~3')"),
    head: Optional[str] = typer.Option(None, help="Head branch/commit (default: HEAD)"),
    repo: str = typer.Option(".", help="Path to repository"),
):
    """
    TASK 1: Review code changes
    
    Analyze git diffs and identify issues, improvements, and risks
    
    Examples:
        agent review --base main
        agent review --base HEAD~3 --head HEAD
        agent review  # Analyzes uncommitted changes
    """
    try:
        orchestrator = AgentOrchestrator(repo_path=repo)
        analysis = orchestrator.review_changes(base, head)
        
        if analysis:
            console.print("\n[green]✓ Review complete[/green]")
            console.print(f"Decision: {analysis.decision.value}")
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        raise typer.Exit(1)


@app.command()
def draft(
    instruction: str = typer.Option(..., help="What to create (e.g., 'Add rate limiting to login endpoint')"),
    issue: bool = typer.Option(True, "--issue", help="Draft an issue"),
    pr: bool = typer.Option(False, "--pr", help="Draft a PR instead"),
    repo: str = typer.Option(".", help="Path to repository"),
):
    """
    TASK 2: Draft Issue or PR from explicit instruction
    
    Creates a draft issue or PR based on your instructions
    
    Examples:
        agent draft --instruction "Add rate limiting to login endpoint" --issue
        agent draft --instruction "Refactor duplicated pricing logic" --pr
    """
    try:
        if pr and issue:
            console.print("[yellow]Can't specify both --issue and --pr, defaulting to issue[/yellow]")
            pr = False
        
        content_type = "pr" if pr else "issue"
        
        orchestrator = AgentOrchestrator(repo_path=repo)
        draft = orchestrator.draft_explicit(instruction, content_type)
        
        if draft:
            console.print(f"\n[green]✓ {content_type.upper()} draft created[/green]")
            console.print("Review above and run: agent approve --yes")
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        raise typer.Exit(1)


@app.command()
def approve(
    yes: bool = typer.Option(False, "--yes", help="Approve and create without confirmation"),
    no: bool = typer.Option(False, "--no", help="Reject the draft"),
    repo: str = typer.Option(".", help="Path to repository"),
):
    """
    Approve or reject the current draft
    
    Examples:
        agent approve --yes    # Create on GitHub
        agent approve --no     # Abort without creating
        agent approve          # Interactive approval
    """
    try:
        if no:
            console.print("[yellow]Draft rejected. No changes made.[/yellow]")
            return
        
        orchestrator = AgentOrchestrator(repo_path=repo)
        
        if yes:
            success = orchestrator.approve_and_create()
            if success:
                console.print("[green]✓ Created successfully[/green]")
            else:
                raise typer.Exit(1)
        else:
            orchestrator.approve_and_create()
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        raise typer.Exit(1)


@app.command()
def review_and_draft(
    base: Optional[str] = typer.Option(None, help="Base branch/commit for review"),
    head: Optional[str] = typer.Option(None, help="Head branch/commit for review"),
    repo: str = typer.Option(".", help="Path to repository"),
):
    """
    COMBINED: Review changes and automatically draft Issue or PR
    
    1. Reviews code changes
    2. Analyzes and decides action
    3. Drafts issue or PR automatically
    4. Waits for approval
    
    Example:
        agent review-and-draft --base main
    """
    try:
        orchestrator = AgentOrchestrator(repo_path=repo)
        
        # Step 1: Review
        analysis = orchestrator.review_changes(base, head)
        if not analysis:
            return
        
        # Step 2: Draft from review
        draft = orchestrator.draft_from_review(analysis)
        
        if draft:
            console.print(f"\n[green]✓ {draft.type.upper()} draft created[/green]")
            console.print("Review above and run: agent approve --yes")
        else:
            console.print("[yellow]No draft needed based on analysis[/yellow]")
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        raise typer.Exit(1)


@app.command()
def improve(
    issue: Optional[int] = typer.Option(None, help="Improve issue by number"),
    pr: Optional[int] = typer.Option(None, help="Improve PR by number"),
    repo: str = typer.Option(".", help="Path to repository"),
):
    """
    TASK 3: Improve existing Issue or PR
    
    Analyzes and suggests improvements to clarity, completeness, and structure
    
    Examples:
        agent improve --issue 42
        agent improve --pr 17
    """
    try:
        if not issue and not pr:
            console.print("[red]Specify either --issue or --pr[/red]")
            raise typer.Exit(1)
        
        if issue and pr:
            console.print("[red]Specify either --issue or --pr, not both[/red]")
            raise typer.Exit(1)
        
        orchestrator = AgentOrchestrator(repo_path=repo)
        
        if issue:
            orchestrator.improve_issue(issue)
        else:
            orchestrator.improve_pr(pr)
        
        console.print("\n[green]✓ Analysis complete[/green]")
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        raise typer.Exit(1)


@app.command()
def status(
    repo: str = typer.Option(".", help="Path to repository"),
):
    """
    Check current agent state
    
    Shows:
    - Current branch
    - Pending draft (if any)
    - Agent configuration
    """
    try:
        from tools import GitTools, load_state
        from config import DRAFT_OUTPUT_FILE, LLM_PROVIDER, LLM_MODEL
        
        git = GitTools(repo)
        console.print(f"[cyan]Current Branch:[/cyan] {git.get_current_branch()}")
        
        draft_state = load_state(DRAFT_OUTPUT_FILE)
        if draft_state:
            draft = draft_state.get("draft", {})
            console.print(f"\n[cyan]Pending Draft:[/cyan]")
            console.print(f"  Type: {draft.get('type', 'unknown')}")
            console.print(f"  Title: {draft.get('title', 'N/A')}")
        else:
            console.print("[cyan]No pending draft[/cyan]")
        
        console.print(f"\n[cyan]Configuration:[/cyan]")
        console.print(f"  LLM Provider: {LLM_PROVIDER}")
        console.print(f"  Model: {LLM_MODEL}")
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        raise typer.Exit(1)


if __name__ == "__main__":
    app()
