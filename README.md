<div align="center">

# 🚀 TokenCompressor-CLI

**Lightweight Chinese Intelligent Token Compression Engine**

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue)](https://python.org)
[![License](https://img.shields.io/badge/License-MIT-green)](LICENSE)
[![Version](https://img.shields.io/badge/Version-1.0.0-orange)](https://github.com/gitstq/TokenCompressor-CLI/releases)
[![Tests](https://img.shields.io/badge/Tests-21%20passing-brightgreen)](tests/)

[English](README.md) | [简体中文](README.zh-CN.md) | [繁體中文](README.zh-TW.md)

---

**Reduce LLM API costs by 60%+ with intelligent text token compression.**  
TokenCompressor-CLI intelligently compresses text before sending it to LLM APIs, supporting **GLM-5.1**, GPT-4o, Claude, DeepSeek and more. Zero-core-dependency, ready to use in your terminal.

</div>

---

## 🎉 Introduction

TokenCompressor-CLI is a **lightweight, zero-dependency CLI tool** that intelligently compresses text to **reduce LLM API token consumption by 60%–95%**. 

Inspired by the trending [headroom](https://github.com/chopratejas/headroom) project, TokenCompressor-CLI is a **100% independent development** with a focus on **Chinese text optimization** and **multi-model cost estimation**:

- 🎯 **Chinese-first**: Native Chinese text optimization using character-aware token estimation
- 🤖 **GLM-5.1 optimized**: Dedicated tokenizer and cost estimation for Zhipu GLM-5.1
- 🔧 **4 compression strategies**: Keyword extraction, deduplication, smart summarization, aggressive compression
- 📊 **Beautiful TUI reports**: Clear compression reports with cost savings visualization
- 🔌 **Pipe-ready**: Works seamlessly with Unix pipes and shell scripts
- 🪶 **Zero core dependencies**: Pure Python, install and run instantly

### Who needs this?

- **LLM API users** who want to reduce costs without sacrificing quality
- **Chinese developers** using GLM, DeepSeek, Qwen, or other Chinese LLM APIs
- **RAG pipeline builders** looking to compress context before embedding
- **Anyone** who pipes large text into AI coding tools (Claude Code, Cursor, etc.)

---

## ✨ Key Features

| Feature | Description |
|---------|-------------|
| 🎯 **Chinese Text Optimization** | Character-aware token estimation optimized for Chinese text |
| 🤖 **GLM-5.1 Tokenizer** | Dedicated token estimation for Zhipu GLM-5.1 / ChatGLM series |
| 🗜️ **4 Compression Strategies** | `keyword` · `dedup` · `summarize` · `aggressive` — use alone or combined |
| 📊 **Cost Savings Report** | See exactly how many tokens and dollars you save |
| 🔄 **Pipe/Redirection** | `cat file.txt \| tc -m glm-5.1` — integrate into any workflow |
| 🪶 **Zero Core Dependencies** | Pure Python 3.8+, no pip install required for core features |
| 🌐 **Multi-Model Support** | GLM-5.1, GPT-4o, Claude 3.5/4, DeepSeek V3/R1 and more |
| 📦 **TUI Dashboard** | Beautiful terminal output with compression statistics |
| ⚡ **Fast** | Compresses 100KB of text in milliseconds |

---

## 🚀 Quick Start

### Requirements

- Python 3.8 or higher
- No external dependencies required for core functionality

### Installation

**Option 1: pip install (recommended)**
```bash
pip install tokencompressor-cli
```

**Option 2: Direct use (no install)**
```bash
git clone https://github.com/gitstq/TokenCompressor-CLI.git
cd TokenCompressor-CLI
```

**Option 3: One-liner (download and use)**
```bash
# Download the CLI script
curl -sL https://raw.githubusercontent.com/gitstq/TokenCompressor-CLI/main/tokencompressor/cli.py -o tc.py
python3 tc.py --help
```

### Basic Usage

```bash
# Compress text from a file
python3 -m tokencompressor -f input.txt

# Compress with GLM-5.1 token estimation
python3 -m tokencompressor -f input.txt -m glm-5.1

# Pipe input
cat long_text.txt | python3 -m tokencompressor -m gpt-4o

# Use specific strategies
python3 -m tokencompressor -f input.txt -s keyword dedup

# Output compressed text only (quiet mode)
cat input.txt | python3 -m tokencompressor --quiet

# Output as JSON
python3 -m tokencompressor -f input.txt --json
```

---

## 📖 Detailed Usage Guide

### Compression Strategies

TokenCompressor-CLI comes with 4 built-in compression strategies that can be used individually or combined:

| Strategy | Description | Best for |
|----------|-------------|----------|
| `keyword` | Removes filler words and redundant modifiers | General text, articles, docs |
| `dedup` | Detects and removes duplicate/near-duplicate content | Logs, reports with repeated info |
| `summarize` | TF-IDF weighted key sentence extraction | Long documents, research papers |
| `aggressive` | Strips comments, URLs, low-value content | Code, technical discussions |

**Strategy combination examples:**
```bash
# Keyword + dedup (default, balanced)
tc -f document.txt

# Keyword + dedup + summarize (aggressive reduction)
tc -f document.txt -s keyword dedup summarize --ratio 0.3

# Aggressive only (for code/text with noise)
tc -f log.txt -s aggressive
```

### Model-Specific Usage

```bash
# GLM-5.1 (Zhipu)
tc -f input.txt -m glm-5.1

# GPT-4o (OpenAI)
tc -f input.txt -m gpt-4o

# Claude 3.5 Sonnet (Anthropic)
tc -f input.txt -m claude-3.5

# DeepSeek V3
tc -f input.txt -m deepseek-v3

# Auto-detect (general estimation)
tc -f input.txt -m auto
```

### Shell Integration Examples

**Alias for daily use:**
```bash
alias comp='python3 -m tokencompressor -m glm-5.1 -s keyword dedup'
cat my_doc.txt | comp
```

**Compress before sending to Claude Code:**
```bash
# Without compression: 1000 tokens
cat requirements.txt | claude

# With compression: ~300 tokens
cat requirements.txt | tc -m claude-3.5 --quiet | claude
```

**Batch compress all .txt files in a directory:**
```bash
for f in *.txt; do
  tc -f "$f" -o "${f%.txt}_compressed.txt"
done
```

---

## 💡 Design Philosophy & Roadmap

### Design Philosophy

TokenCompressor-CLI was built with these principles:

1. **Zero-Dependency First**: The core engine works with pure Python stdlib — no numpy, no transformers, no heavy ML dependencies
2. **Chinese-Aware**: Unlike Western-centric tools, we optimize for Chinese text characteristics (character-dense, different tokenization)
3. **Transparency**: Every compression shows exact token savings and cost reduction — no black box
4. **Composability**: Strategies are designed as Lego blocks — combine them in any order

### Technical Decisions

- **Why Python?** — Zero-install on most systems, great for pipe/CLI patterns
- **Why character-level token estimation?** — No external tokenizer dependency; accurate enough for cost estimation
- **Why TF-IDF for summarization?** — Lightweight, deterministic, no GPU needed

### Roadmap

| Version | Features |
|---------|----------|
| ✅ **v1.0.0** | Core CLI, 4 strategies, multi-model support, TUI reports |
| 🔜 **v1.1.0** | Rich TUI dashboard, jieba integration for better Chinese compression |
| 🔜 **v1.2.0** | MCP server mode, batch processing, config file support |
| 🔜 **v2.0.0** | LLM-assisted compression, adaptive strategy selection |

---

## 📦 Build & Deployment

### Build as Python Package

```bash
# Install build tool
pip install build --break-system-packages

# Build wheel and source distribution
python3 -m build

# Install locally
pip install dist/tokencompressor-*.whl --break-system-packages
```

### Build as Standalone Binary (via PyInstaller)

```bash
pip install pyinstaller --break-system-packages
pyinstaller --onefile --name tc tokencompressor/cli.py
# Binary will be at dist/tc
```

### Run Tests

```bash
# Run all tests
python3 -m pytest tests/ -v

# Or use Makefile
make test
```

---

## 🤝 Contributing

Contributions are welcome! Here's how to get started:

1. **Fork** the repository
2. **Create** a feature branch: `git checkout -b feature/my-feature`
3. **Commit** your changes: `git commit -am 'feat: add my feature'`
4. **Push** to the branch: `git push origin feature/my-feature`
5. **Submit** a Pull Request

### Commit Convention

We use [Angular commit convention](https://www.conventionalcommits.org/):
- `feat:` — New feature
- `fix:` — Bug fix
- `docs:` — Documentation
- `refactor:` — Code refactoring
- `test:` — Tests
- `chore:` — Maintenance

---

## 📄 License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.

---

<div align="center">

**Made with ❤️ for the open-source community**

[GitHub](https://github.com/gitstq/TokenCompressor-CLI) · [Issues](https://github.com/gitstq/TokenCompressor-CLI/issues) · [Releases](https://github.com/gitstq/TokenCompressor-CLI/releases)

</div>