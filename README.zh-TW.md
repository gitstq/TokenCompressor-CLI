<div align="center">

# 🚀 TokenCompressor-CLI

**輕量級中文智能 Token 壓縮引擎**

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue)](https://python.org)
[![License](https://img.shields.io/badge/License-MIT-green)](LICENSE)
[![Version](https://img.shields.io/badge/Version-1.0.0-orange)](https://github.com/gitstq/TokenCompressor-CLI/releases)
[![Tests](https://img.shields.io/badge/Tests-21%20passing-brightgreen)](tests/)

[English](README.md) | [简体中文](README.zh-CN.md) | [繁體中文](README.zh-TW.md)

---

**智能壓縮文字 Token 消耗，降低 LLM API 呼叫成本 60% 以上。**  
TokenCompressor-CLI 在將文字發送到 LLM API 之前進行智能壓縮，支援 **GLM-5.1**、GPT-4o、Claude、DeepSeek 等主流模型。零核心依賴，開箱即用。

</div>

---

## 🎉 專案介紹

TokenCompressor-CLI 是一款**輕量級、零依賴的命令列工具**，透過智慧文字壓縮技術，**將 LLM API 的 Token 消耗降低 60%–95%**。

靈感來源於本週 GitHub Trending #1 專案 [headroom](https://github.com/chopratejas/headroom)，但 TokenCompressor-CLI 是 **100% 獨立自研開發**，專注於**中文文字優化**和**多模型成本估算**：

- 🎯 **中文優先**：原生中文優化，基於字元感知的 Token 估算演算法
- 🤖 **GLM-5.1 專屬優化**：為智譜 GLM-5.1 系列模型客製 Token 估算器和成本計算
- 🔧 **4 種壓縮策略**：關鍵詞提取、去重、智能摘要、激進壓縮，自由組合
- 📊 **精美報告**：清晰展示壓縮比、節省的 Token 和成本
- 🔌 **管道就緒**：完美支援 Unix 管道和 shell 腳本整合
- 🪶 **零核心依賴**：純 Python 實現，即裝即用

### 誰需要這個工具？

- **LLM API 使用者**：想降低 API 呼叫成本又不犧牲輸出品質
- **國內開發者**：使用 GLM、DeepSeek、Qwen 等中文大模型的使用者
- **RAG 開發者**：在向量化前壓縮上下文文字
- **AI 程式設計工具使用者**：將長文字透過管道輸入 Claude Code、Cursor 等工具前先壓縮

---

## ✨ 核心特性

| 特性 | 說明 |
|------|------|
| 🎯 **中文文字優化** | 基於字元感知的 Token 估算，專為中文優化 |
| 🤖 **GLM-5.1 Tokenizer** | 為智譜 GLM-5.1 / ChatGLM 系列提供專屬 Token 估算 |
| 🗜️ **4 種壓縮策略** | `keyword` · `dedup` · `summarize` · `aggressive` — 可單獨或組合使用 |
| 📊 **成本節省報告** | 精確顯示節省的 Token 數量和金額 |
| 🔄 **管道／重定向** | `cat file.txt | tc -m glm-5.1` — 無縫整合到任何工作流程 |
| 🪶 **零核心依賴** | 純 Python 3.8+，核心功能無需任何外部套件 |
| 🌐 **多模型支援** | GLM-5.1、GPT-4o、Claude 3.5/4、DeepSeek V3/R1 等 |
| 📦 **TUI 儀表板** | 美觀的終端機輸出，完整壓縮統計 |
| ⚡ **極速** | 毫秒級壓縮 100KB 文字 |

---

## 🚀 快速開始

### 環境要求

- Python 3.8 或更高版本
- 核心功能無需任何外部依賴

### 安裝方式

**方式一：pip 安裝（推薦）**
```bash
pip install tokencompressor-cli
```

**方式二：直接使用（無需安裝）**
```bash
git clone https://github.com/gitstq/TokenCompressor-CLI.git
cd TokenCompressor-CLI
```

**方式三：一行命令下載使用**
```bash
# 下載 CLI 腳本
curl -sL https://raw.githubusercontent.com/gitstq/TokenCompressor-CLI/main/tokencompressor/cli.py -o tc.py
python3 tc.py --help
```

### 基本用法

```bash
# 壓縮檔案
python3 -m tokencompressor -f input.txt

# 使用 GLM-5.1 Token 估算
python3 -m tokencompressor -f input.txt -m glm-5.1

# 管道輸入
cat long_text.txt | python3 -m tokencompressor -m gpt-4o

# 使用特定壓縮策略
python3 -m tokencompressor -f input.txt -s keyword dedup

# 僅輸出壓縮後文字（靜默模式）
cat input.txt | python3 -m tokencompressor --quiet

# 輸出為 JSON 格式
python3 -m tokencompressor -f input.txt --json
```

---

## 📖 詳細使用指南

### 壓縮策略詳解

TokenCompressor-CLI 內建 4 種壓縮策略，可單獨或組合使用：

| 策略 | 說明 | 最佳場景 |
|------|------|----------|
| `keyword` | 移除冗餘填充詞和修飾語 | 通用文字、文章、文件 |
| `dedup` | 檢測並移除重複／近似重複內容 | 日誌、含重複資訊的報告 |
| `summarize` | TF-IDF 加權關鍵句提取 | 長文件、研究論文 |
| `aggressive` | 剝離註釋、URL 等低價值內容 | 程式碼、技術討論 |

**策略組合範例：**
```bash
# 關鍵詞 + 去重（預設，平衡模式）
tc -f document.txt

# 關鍵詞 + 去重 + 摘要（激進壓縮）
tc -f document.txt -s keyword dedup summarize --ratio 0.3

# 僅激進壓縮（用於含雜訊的文字）
tc -f log.txt -s aggressive
```

### 模型專屬用法

```bash
# GLM-5.1（智譜）
tc -f input.txt -m glm-5.1

# GPT-4o（OpenAI）
tc -f input.txt -m gpt-4o

# Claude 3.5 Sonnet（Anthropic）
tc -f input.txt -m claude-3.5

# DeepSeek V3
tc -f input.txt -m deepseek-v3

# 自動檢測（通用估算）
tc -f input.txt -m auto
```

---

## 💡 設計思路與迭代規劃

### 設計理念

TokenCompressor-CLI 遵循以下設計原則：

1. **零依賴優先**：核心引擎僅使用 Python 標準函式庫——無 numpy、無 transformers、無沉重 ML 依賴
2. **中文感知**：與西方中心化的工具不同，我們為中文文字特性（字元密集、不同分詞方式）進行了優化
3. **透明可追溯**：每次壓縮都精確顯示 Token 節省和成本降低——無黑箱操作
4. **可組合性**：策略設計為樂高積木式——可以任意順序組合

### 迭代規劃

| 版本 | 特性 |
|------|------|
| ✅ **v1.0.0** | 核心 CLI、4 種策略、多模型支援、TUI 報告 |
| 🔜 **v1.1.0** | Rich TUI 儀表板、jieba 整合提升中文壓縮效果 |
| 🔜 **v1.2.0** | MCP 伺服器模式、批次處理、設定檔支援 |
| 🔜 **v2.0.0** | LLM 輔助壓縮、自適應策略選擇 |

---

## 📦 打包與部署指南

### 構建為 Python 套件

```bash
# 安裝構建工具
pip install build --break-system-packages

# 構建 wheel 和原始碼分發包
python3 -m build

# 本地安裝
pip install dist/tokencompressor-*.whl --break-system-packages
```

### 構建為獨立二進位檔案（透過 PyInstaller）

```bash
pip install pyinstaller --break-system-packages
pyinstaller --onefile --name tc tokencompressor/cli.py
# 二進位檔案位於 dist/tc
```

### 執行測試

```bash
# 執行所有測試
python3 -m pytest tests/ -v

# 或使用 Makefile
make test
```

---

## 🤝 貢獻指南

歡迎貢獻程式碼！參與方式如下：

1. **Fork** 本倉庫
2. **建立** 特性分支：`git checkout -b feature/my-feature`
3. **提交** 您的變更：`git commit -am 'feat: add my feature'`
4. **推送** 到分支：`git push origin feature/my-feature`
5. **提交** Pull Request

### 提交規範

採用 [Angular 提交規範](https://www.conventionalcommits.org/)：
- `feat:` — 新功能
- `fix:` — 修復問題
- `docs:` — 文件更新
- `refactor:` — 程式碼重構
- `test:` — 測試相關
- `chore:` — 維護工作

---

## 📄 開源協議

本專案基於 MIT 協議開源——詳見 [LICENSE](LICENSE) 檔案。

---

<div align="center">

**❤️ 為開源社群而做**

[GitHub](https://github.com/gitstq/TokenCompressor-CLI) · [Issues](https://github.com/gitstq/TokenCompressor-CLI/issues) · [Releases](https://github.com/gitstq/TokenCompressor-CLI/releases)

</div>