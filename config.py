"""
Personalized GitHub Repository Agent
A multi-agent system for reviewing code, drafting issues/PRs, and improving existing ones.
"""

import os
from dotenv import load_dotenv

load_dotenv()

# API Configuration
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")
GITHUB_REPO = os.getenv("GITHUB_REPO")  # Format: owner/repo

# LLM Configuration
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "openai")  # openai, anthropic, ollama
LLM_MODEL = os.getenv("LLM_MODEL", "gpt-4-turbo-preview")

# Ollama Configuration (local LLM runtime)
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama:3:latest")  # e.g., llama:3:latest, llama2, mistral, neural-chat
# Note: run `ollama list` to see exact model names available locally

# Agent Configuration
REFLECTION_ENABLED = os.getenv("REFLECTION_ENABLED", "true").lower() == "true"
MULTI_AGENT_VERBOSE = os.getenv("MULTI_AGENT_VERBOSE", "true").lower() == "true"

# File paths for artifacts
AGENT_STATE_DIR = os.getenv("AGENT_STATE_DIR", ".agent_state")
DRAFT_OUTPUT_FILE = os.path.join(AGENT_STATE_DIR, "current_draft.json")
