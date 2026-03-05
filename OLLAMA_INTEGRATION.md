# Ollama Integration Guide

## Overview

The GitHub Repository Agent now supports **Ollama**, a local LLM runtime that enables:
- ✅ **100% Offline** - No internet required
- ✅ **No API Costs** - Completely free
- ✅ **Privacy First** - Data never leaves your machine
- ✅ **Fast** - Local execution
- ✅ **Flexible** - Choose from many models

## What is Ollama?

Ollama is an open-source project that makes it easy to run large language models locally. You can run powerful models like Mistral, Llama 2, and others directly on your computer.

**Website**: https://ollama.ai

## Installation & Setup

### Step 1: Install Ollama

**macOS & Linux:**
```bash
curl https://ollama.ai/install.sh | sh
```

**Windows:**
- Download from https://ollama.ai
- Run the installer

**Verification:**
```bash
ollama --version
```

### Step 2: Download a Model

```bash
# Recommended for GitHub Agent (7B, fast)
ollama pull mistral

# Other popular options:
ollama pull llama2        # 7B version (default)
ollama pull neural-chat   # 7B, optimized for chat
ollama pull vicuna        # 7B/13B, strong reasoning
ollama pull starling-lm   # 7B, optimized for following instructions
```

**Model Sizes:**
- 7B models: ~4-5 GB disk, run on most laptops
- 13B models: ~7-8 GB disk, need 8GB+ RAM
- 70B models: ~40 GB disk, need 64GB+ RAM

### Step 3: Start the Server

```bash
ollama serve
```

This starts Ollama on `http://localhost:11434` (default).

**Output:**
```
time=2024-01-15T10:30:45.123Z level=INFO msg="Loaded runners" ...
time=2024-01-15T10:30:45.124Z level=INFO msg="Started HTTP server" addr=127.0.0.1:11434
```

Keep this terminal open - the server must be running for the agent to work.

## Configure the Agent

### Step 1: Set Environment Variables

```bash
export LLM_PROVIDER=ollama
export OLLAMA_BASE_URL=http://localhost:11434
export OLLAMA_MODEL=mistral
```

**Or edit `.env`:**
```dotenv
LLM_PROVIDER=ollama
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=mistral
```

### Step 2: Verify Connection

```bash
python main.py status
```

Expected output:
```
[green]Connected to Ollama at http://localhost:11434[/green]
Agent Status: Ready
  • LLM Provider: ollama
  • Model: mistral
  • Connection: ✓ Connected
```

### Step 3: Test the Agent

```bash
python main.py review
```

## Model Recommendations

### For Code Review Tasks

| Model | Size | Speed | Quality | RAM | Disk | Best For |
|-------|------|-------|---------|-----|------|----------|
| **mistral** | 7B | ⚡⚡⚡ | ⭐⭐⭐⭐ | 8GB | 4GB | General use (recommended) |
| neural-chat | 7B | ⚡⚡⚡ | ⭐⭐⭐⭐ | 8GB | 5GB | Chat/instruction-following |
| llama2 | 7B | ⚡⚡ | ⭐⭐⭐ | 8GB | 4GB | Balanced option |
| starling-lm | 7B | ⚡⚡⚡ | ⭐⭐⭐⭐ | 8GB | 4GB | Instruction-following |
| llama2 | 13B | ⚡ | ⭐⭐⭐⭐ | 16GB | 8GB | Higher quality |

**Recommendation**: Start with **mistral** - excellent balance of speed and quality.

## Troubleshooting

### Connection Failed

**Error:**
```
[red]Failed to connect to Ollama at http://localhost:11434[/red]
Make sure Ollama is running: ollama serve
```

**Solution:**
1. Check if Ollama server is running: `curl http://localhost:11434/api/tags`
2. If not, start it: `ollama serve`
3. Wait 2-3 seconds for server to initialize

### Model Not Found

**Error:**
```
404 Not Found: Model 'mistral' not found
```

**Solution:**
```bash
# List available models
ollama list

# Download the model
ollama pull mistral
```

### Slow Response

**Possible causes:**
1. Model is too large for your hardware
2. Low RAM available
3. Disk is full

**Solutions:**
- Use a smaller model: `ollama pull mistral` (7B instead of 13B)
- Close other applications to free RAM
- Check disk space: `df -h`

### High Memory Usage

**To limit memory:**
```bash
# Set max memory (example: 8GB limit)
OLLAMA_MAX_LOADED_MODELS=1 ollama serve
```

**Or use a smaller model:**
```bash
# 3B model (minimal requirements)
ollama pull phi
```

## Advanced Configuration

### Custom Ollama Server

If running Ollama on a different machine:

```bash
export OLLAMA_BASE_URL=http://192.168.1.100:11434
```

### Model Temperature

The agent's generation uses a default temperature of 0.7. To adjust:

In `config.py`:
```python
OLLAMA_TEMPERATURE = 0.7  # 0.0 (deterministic) to 1.0 (creative)
```

### Multiple Models

To switch models at runtime:
```bash
export OLLAMA_MODEL=llama2
python main.py review
```

Or in code:
```python
from llm import LLMClient
client = LLMClient(provider="ollama", model="neural-chat")
```

## Performance Comparison

**Local Ollama vs Cloud APIs:**

| Metric | Ollama (Local) | OpenAI | Anthropic |
|--------|---|---|---|
| **Cost** | Free | $0.01-0.10 per 1K tokens | $0.015-0.20 per 1K tokens |
| **Speed (1st token)** | 1-5s | 0.5-2s | 0.5-2s |
| **Latency** | <100ms | 100-500ms | 100-500ms |
| **Privacy** | Perfect (offline) | Cloud stored | Cloud stored |
| **Internet Required** | No | Yes | Yes |
| **Concurrent Requests** | Limited by CPU | Unlimited | Unlimited |

## Advanced: Running on GPU

For much faster inference:

### NVIDIA GPU

```bash
# Requires NVIDIA CUDA drivers
ollama serve
```

Ollama automatically detects and uses NVIDIA GPUs.

### Apple Silicon

Ollama natively supports Apple Silicon (M1/M2/M3) with Metal acceleration.

### AMD GPU (Experimental)

```bash
export OLLAMA_GPU=amd
ollama serve
```

## FAQ

**Q: Can I use Ollama in production?**
A: Yes, but consider: Load balancing, model serving time, concurrent requests. For high-traffic scenarios, use cloud APIs.

**Q: What if I need a more powerful model?**
A: Run a 13B/70B model or use OpenAI/Anthropic APIs through the same agent interface.

**Q: Can I run multiple models?**
A: Yes, but they share RAM. Configure with `OLLAMA_MAX_LOADED_MODELS`.

**Q: Is Ollama safe?**
A: Yes, it runs locally. Your code and data never leave your machine.

**Q: Can I use Ollama behind a firewall?**
A: Yes, it's completely local. No external internet access needed.

## Next Steps

1. ✅ Install Ollama
2. ✅ Download a model
3. ✅ Start the server
4. ✅ Configure the agent
5. ✅ Run: `python main.py review`

## Resources

- **Ollama Website**: https://ollama.ai
- **Model Library**: https://ollama.ai/library
- **GitHub**: https://github.com/jart/ollama
- **Discussion Forum**: https://github.com/jart/ollama/discussions

## Support

Having issues? Check:
1. [Ollama GitHub Issues](https://github.com/jart/ollama/issues)
2. [Ollama Discussions](https://github.com/jart/ollama/discussions)
3. This agent's documentation

---

**Happy local LLM-powered code reviewing! 🚀**
