#!/bin/bash
# Quick Start Guide - GitHub Repository Agent

set -e

echo "🚀 GitHub Repository Agent - Quick Start Setup"
echo ""

# Check Python version
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 not found. Please install Python 3.8+"
    exit 1
fi

PYTHON_VERSION=$(python3 --version | cut -d' ' -f2 | cut -d'.' -f1,2)
echo "✓ Python $PYTHON_VERSION found"

# Create virtual environment
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
else
    echo "✓ Virtual environment already exists"
fi

# Activate virtual environment
echo "🔗 Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "📚 Installing dependencies..."
pip install -q -r requirements.txt

# Create .env if not exists
if [ ! -f ".env" ]; then
    echo "⚙️  Creating .env file..."
    cp .env.example .env
    echo ""
    echo "⚠️  IMPORTANT: Edit .env with your API keys:"
    echo "   - OPENAI_API_KEY (from https://platform.openai.com/api-keys)"
    echo "   - GITHUB_TOKEN (from GitHub Settings → Developer settings)"
    echo "   - GITHUB_REPO (format: owner/repo)"
    echo ""
else
    echo "✓ .env file already exists"
fi

# Create agent state directory
mkdir -p .agent_state

echo ""
echo "✅ Setup complete!"
echo ""
echo "📖 Next steps:"
echo "   1. Edit .env with your API keys"
echo "   2. Run: python main.py --help"
echo "   3. Try: python main.py status"
echo ""
echo "🎯 Example commands:"
echo "   python main.py review --base main"
echo "   python main.py draft --instruction \"Your instruction here\" --issue"
echo "   python main.py approve --yes"
echo ""
