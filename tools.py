"""
Tool utilities for git operations, file reads, and GitHub API interactions
"""

import subprocess
import json
from typing import Optional, Dict, Any
from pathlib import Path
from git import Repo, GitCommandError
from github import Github, GithubException
from rich.console import Console
from config import GITHUB_TOKEN, GITHUB_REPO

console = Console()


class GitTools:
    """Wrapper for git operations"""
    
    def __init__(self, repo_path: str = "."):
        try:
            self.repo = Repo(repo_path)
        except Exception as e:
            console.print(f"[red]Error initializing repo at {repo_path}: {e}[/red]")
            raise

    def get_diff(self, base: Optional[str] = None, head: Optional[str] = None) -> str:
        """Get git diff between commits or branches"""
        try:
            if base and head:
                # Specific range (e.g., HEAD~3..HEAD)
                diff = self.repo.git.diff(f"{base}..{head}")
            elif base:
                # Diff between base and current (uncommitted)
                diff = self.repo.git.diff(base)
            else:
                # All uncommitted changes
                diff = self.repo.git.diff()
            return diff
        except GitCommandError as e:
            console.print(f"[red]Git diff error: {e}[/red]")
            return ""

    def get_current_branch(self) -> str:
        """Get current branch name"""
        try:
            return self.repo.active_branch.name
        except Exception:
            return "HEAD"

    def get_changed_files(self, base: Optional[str] = None, head: Optional[str] = None) -> list:
        """Get list of changed files"""
        try:
            if base and head:
                diff_index = self.repo.commit(base).diff(head)
            elif base:
                diff_index = self.repo.commit(base).diff()
            else:
                diff_index = self.repo.index.diff(None)
            
            files = []
            for item in diff_index:
                # Handle both tuple (old, new) and object formats
                if isinstance(item, tuple):
                    files.append(item[1].path if item[1] else item[0].path)
                elif hasattr(item, 'b_path'):
                    files.append(item.b_path or item.a_path)
                elif hasattr(item, 'path'):
                    files.append(item.path)
            return files
        except Exception as e:
            console.print(f"[red]Error getting changed files: {e}[/red]")
            return []

    def get_commit_log(self, base: str, head: str = "HEAD") -> list:
        """Get commit messages between two refs"""
        try:
            commits = list(self.repo.iter_commits(f"{base}..{head}"))
            return [
                {"hash": c.hexsha[:7], "message": c.message.strip(), "author": c.author.name}
                for c in commits
            ]
        except Exception as e:
            console.print(f"[red]Error getting commit log: {e}[/red]")
            return []

    def read_file(self, filepath: str, ref: Optional[str] = None) -> str:
        """Read file contents"""
        try:
            if ref:
                return self.repo.commit(ref).tree[filepath].data_stream.read().decode()
            else:
                with open(filepath, 'r') as f:
                    return f.read()
        except Exception as e:
            return f"Error reading {filepath}: {e}"


class GitHubTools:
    """Wrapper for GitHub API operations"""
    
    def __init__(self, token: Optional[str] = None, repo: Optional[str] = None):
        self.token = token or GITHUB_TOKEN
        self.repo_name = repo or GITHUB_REPO
        
        if not self.token or not self.repo_name:
            raise ValueError("GITHUB_TOKEN and GITHUB_REPO environment variables required")
        
        try:
            self.gh = Github(self.token)
            owner, repo = self.repo_name.split("/")
            self.repo = self.gh.get_user(owner).get_repo(repo)
        except Exception as e:
            console.print(f"[red]Error initializing GitHub API: {e}[/red]")
            raise

    def get_issue(self, issue_number: int) -> Optional[Dict[str, Any]]:
        """Fetch an existing issue"""
        try:
            issue = self.repo.get_issue(issue_number)
            return {
                "number": issue.number,
                "title": issue.title,
                "body": issue.body,
                "state": issue.state,
                "labels": [l.name for l in issue.labels],
                "created_at": str(issue.created_at),
                "updated_at": str(issue.updated_at),
            }
        except GithubException as e:
            console.print(f"[red]Error fetching issue: {e}[/red]")
            return None

    def get_pull_request(self, pr_number: int) -> Optional[Dict[str, Any]]:
        """Fetch an existing PR"""
        try:
            pr = self.repo.get_pull(pr_number)
            return {
                "number": pr.number,
                "title": pr.title,
                "body": pr.body,
                "state": pr.state,
                "files": [f.filename for f in pr.get_files()],
                "created_at": str(pr.created_at),
                "updated_at": str(pr.updated_at),
            }
        except GithubException as e:
            console.print(f"[red]Error fetching PR: {e}[/red]")
            return None

    def create_issue(self, title: str, body: str, labels: Optional[list] = None) -> bool:
        """Create a new issue"""
        try:
            self.repo.create_issue(title=title, body=body, labels=labels or [])
            console.print("[green]✓ Issue created successfully[/green]")
            return True
        except Exception as e:
            console.print(f"[red]Error creating issue: {e}[/red]")
            return False

    def create_pull_request(self, title: str, body: str, head: str, base: str = "main") -> bool:
        """Create a new PR"""
        try:
            self.repo.create_pull(title=title, body=body, head=head, base=base)
            console.print("[green]✓ Pull request created successfully[/green]")
            return True
        except Exception as e:
            console.print(f"[red]Error creating PR: {e}[/red]")
            return False


def save_state(data: Dict[str, Any], filepath: str):
    """Save agent state to JSON file"""
    try:
        Path(filepath).parent.mkdir(parents=True, exist_ok=True)
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2)
    except Exception as e:
        console.print(f"[red]Error saving state: {e}[/red]")


def load_state(filepath: str) -> Optional[Dict[str, Any]]:
    """Load agent state from JSON file"""
    try:
        if Path(filepath).exists():
            with open(filepath, 'r') as f:
                return json.load(f)
    except Exception as e:
        console.print(f"[red]Error loading state: {e}[/red]")
    return None
