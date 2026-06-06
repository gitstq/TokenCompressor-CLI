<div align="center">

# 🚀 TokenCompressor-CLI

**轻量级中文智能 Token 压缩引擎**

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue)](https://python.org)
[![License](https://img.shields.io/badge/License-MIT-green)](LICENSE)
[![Version](https://img.shields.io/badge/Version-1.0.0-orange)](https://github.com/gitstq/TokenCompressor-CLI/releases)
[![Tests](https://img.shields.io/badge/Tests-21%20passing-brightgreen)](tests/)

[English](README.md) | [简体中文](README.zh-CN.md) | [繁體中文](README.zh-TW.md)

---

**智能压缩文本 Token 消耗，降低 LLM API 调用成本 60% 以上。**  
TokenCompressor-CLI 在将文本发送到 LLM API 之前进行智能压缩，支持 **GLM-5.1**、GPT-4o、Claude、DeepSeek 等主流模型。零核心依赖，开箱即用。

</div>

---

## 🎉 项目介绍

TokenCompressor-CLI 是一款**轻量级、零依赖的命令行工具**，通过智能文本压缩技术，**将 LLM API 的 Token 消耗降低 60%–95%**。

灵感来源于本周 GitHub Trending #1 项目 [headroom](https://github.com/chopratejas/headroom)，但 TokenCompressor-CLI 是**100% 独立自研开发**，专注于**中文文本优化**和**多模型成本估算**：

- 🎯 **中文优先**：原生中文优化，基于字符感知的 Token 估算算法
- 🤖 **GLM-5.1 专属优化**：为智谱 GLM-5.1 系列模型定制 Token 估算器和成本计算
- 🔧 **4 种压缩策略**：关键词提取、去重、智能摘要、激进压缩，自由组合
- 📊 **精美报告**：清晰展示压缩比、节省的 Token 和成本
- 🔌 **管道就绪**：完美支持 Unix 管道和 shell 脚本集成
- 🪶 **零核心依赖**：纯 Python 实现，即装即用

### 谁需要这个工具？

- **LLM API 用户**：想降低 API 调用成本又不牺牲输出质量
- **国内开发者**：使用 GLM、DeepSeek、Qwen 等中文大模型的用户
- **RAG 开发者**：在向量化前压缩上下文文本
- **AI 编程工具用户**：将长文本通过管道输入 Claude Code、Cursor 等工具前先压缩

---

## ✨ 核心特性

| 特性 | 说明 |
|------|------|
| 🎯 **中文文本优化** | 基于字符感知的 Token 估算，专为中文优化 |
| 🤖 **GLM-5.1 Tokenizer** | 为智谱 GLM-5.1 / ChatGLM 系列提供专属 Token 估算 |
| 🗜️ **4 种压缩策略** | `keyword` · `dedup` · `summarize` · `aggressive` — 可单独或组合使用 |
| 📊 **成本节省报告** | 精确显示节省的 Token 数量和金额 |
| 🔄 **管道/重定向** | `cat file.txt | tc -m glm-5.1` — 无缝集成到任何工作流 |
| 🪶 **零核心依赖** | 纯 Python 3.8+，核心功能无需任何外部包 |
| 🌐 **多模型支持** | GLM-5.1、GPT-4o、Claude 3.5/4、DeepSeek V3/R1 等 |
| 📦 **TUI 仪表盘** | 美观的终端输出，完整压缩统计 |
| ⚡ **极速** | 毫秒级压缩 100KB 文本 |

---

## 🚀 快速开始

### 环境要求

- Python 3.8 或更高版本
- 核心功能无需任何外部依赖

### 安装方式

**方式一：pip 安装（推荐）**
```bash
pip install tokencompressor-cli
```

**方式二：直接使用（无需安装）**
```bash
git clone https://github.com/gitstq/TokenCompressor-CLI.git
cd TokenCompressor-CLI
```

**方式三：一行命令下载使用**
```bash
# 下载 CLI 脚本
curl -sL https://raw.githubusercontent.com/gitstq/TokenCompressor-CLI/main/tokencompressor/cli.py -o tc.py
python3 tc.py --help
```

### 基本用法

```bash
# 压缩文件
python3 -m tokencompressor -f input.txt

# 使用 GLM-5.1 Token 估算
python3 -m tokencompressor -f input.txt -m glm-5.1

# 管道输入
cat long_text.txt | python3 -m tokencompressor -m gpt-4o

# 使用特定压缩策略
python3 -m tokencompressor -f input.txt -s keyword dedup

# 仅输出压缩后的文本（静默模式）
cat input.txt | python3 -m tokencompressor --quiet

# 输出为 JSON 格式
python3 -m tokencompressor -f input.txt --json
```

---

## 📖 详细使用指南

### 压缩策略详解

TokenCompressor-CLI 内置 4 种压缩策略，可单独或组合使用：

| 策略 | 说明 | 最佳场景 |
|------|------|----------|
| `keyword` | 移除冗余填充词和修饰语 | 通用文本、文章、文档 |
| `dedup` | 检测并移除重复/近似重复内容 | 日志、含重复信息的报告 |
| `summarize` | TF-IDF 加权关键句提取 | 长文档、研究论文 |
| `aggressive` | 剥离注释、URL 等低价值内容 | 代码、技术讨论 |

**策略组合示例：**
```bash
# 关键词 + 去重（默认，平衡模式）
tc -f document.txt

# 关键词 + 去重 + 摘要（激进压缩）
tc -f document.txt -s keyword dedup summarize --ratio 0.3

# 仅激进压缩（用于含噪声的文本）
tc -f log.txt -s aggressive
```

### 模型专属用法

```bash
# GLM-5.1（智谱）
tc -f input.txt -m glm-5.1

# GPT-4o（OpenAI）
tc -f input.txt -m gpt-4o

# Claude 3.5 Sonnet（Anthropic）
tc -f input.txt -m claude-3.5

# DeepSeek V3
tc -f input.txt -m deepseek-v3

# 自动检测（通用估算）
tc -f input.txt -m auto
```

### Shell 集成示例

**日常使用别名：**
```bash
alias comp='python3 -m tokencompressor -m glm-5.1 -s keyword dedup'
cat my_doc.txt | comp
```

**在输入 Claude Code 前压缩：**
```bash
# 未压缩：1000 tokens
cat requirements.txt | claude

# 压缩后：~300 tokens
cat requirements.txt | tc -m claude-3.5 --quiet | claude
```

**批量压缩目录下所有 .txt 文件：**
```bash
for f in *.txt; do
  tc -f "$f" -o "${f%.txt}_compressed.txt"
done
```

---

## 💡 设计思路与迭代规划

### 设计理念

TokenCompressor-CLI 遵循以下设计原则：

1. **零依赖优先**：核心引擎仅使用 Python 标准库——无 numpy、无 transformers、无沉重 ML 依赖
2. **中文感知**：与西方中心化的工具不同，我们为中文文本特性（字符密集、不同分词方式）进行了优化
3. **透明可追溯**：每次压缩都精确显示 Token 节省和成本降低——无黑箱操作
4. **可组合性**：策略设计为乐高积木式——可以任意顺序组合

### 技术选型原因

- **为什么选 Python？** —— 大多数系统无需安装即可运行，完美适配管道/CLI 模式
- **为什么用字符级 Token 估算？** —— 无需外部分词器依赖；对成本估算足够准确
- **为什么用 TF-IDF 做摘要？** —— 轻量级、确定性强、无需 GPU

### 迭代规划

| 版本 | 特性 |
|------|------|
| ✅ **v1.0.0** | 核心 CLI、4 种策略、多模型支持、TUI 报告 |
| 🔜 **v1.1.0** | Rich TUI 仪表盘、jieba 集成提升中文压缩效果 |
| 🔜 **v1.2.0** | MCP 服务器模式、批处理、配置文件支持 |
| 🔜 **v2.0.0** | LLM 辅助压缩、自适应策略选择 |

---

## 📦 打包与部署指南

### 构建为 Python 包

```bash
# 安装构建工具
pip install build --break-system-packages

# 构建 wheel 和源码分发包
python3 -m build

# 本地安装
pip install dist/tokencompressor-*.whl --break-system-packages
```

### 构建为独立二进制文件（通过 PyInstaller）

```bash
pip install pyinstaller --break-system-packages
pyinstaller --onefile --name tc tokencompressor/cli.py
# 二进制文件位于 dist/tc
```

### 运行测试

```bash
# 运行所有测试
python3 -m pytest tests/ -v

# 或使用 Makefile
make test
```

---

## 🤝 贡献指南

欢迎贡献代码！参与方式如下：

1. **Fork** 本仓库
2. **创建** 特性分支：`git checkout -b feature/my-feature`
3. **提交** 您的更改：`git commit -am 'feat: add my feature'`
4. **推送** 到分支：`git push origin feature/my-feature`
5. **提交** Pull Request

### 提交规范

采用 [Angular 提交规范](https://www.conventionalcommits.org/)：
- `feat:` — 新功能
- `fix:` — 修复问题
- `docs:` — 文档更新
- `refactor:` — 代码重构
- `test:` — 测试相关
- `chore:` — 维护工作

---

## 📄 开源协议

本项目基于 MIT 协议开源——详见 [LICENSE](LICENSE) 文件。

---

<div align="center">

**❤️ 为开源社区而做**

[GitHub](https://github.com/gitstq/TokenCompressor-CLI) · [Issues](https://github.com/gitstq/TokenCompressor-CLI/issues) · [Releases](https://github.com/gitstq/TokenCompressor-CLI/releases)

</div>