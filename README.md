<div align="center">

# 🔍 CodeReview-CLI

**智能代码审查助手 | Intelligent Code Review Assistant**

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Code Style](https://img.shields.io/badge/Code%20Style-Black-black)](https://github.com/psf/black)

[简体中文](#简体中文) | [繁體中文](#繁體中文) | [English](#english)

</div>

---

## 简体中文

### 🎉 项目介绍

CodeReview-CLI 是一款**轻量级、本地运行的智能代码审查工具**，旨在帮助开发者在代码提交前快速发现潜在问题，提升代码质量。

**核心价值：**
- 🔒 **完全本地运行** - 代码无需上传到云端，保护您的代码隐私
- 🚀 **多语言支持** - 支持 Python、JavaScript、Java、Go、Rust、C++ 等主流语言
- 🎯 **智能规则引擎** - 内置安全、性能、风格、Bug 等多维度审查规则
- 📊 **可视化报告** - 终端彩色输出，支持 HTML/JSON/Markdown 导出
- ⚡ **极速分析** - 基于 AST 的静态分析，毫秒级响应

**灵感来源：**
本项目灵感来源于 GitHub Copilot 的代码审查功能和 SonarQube 的静态分析能力，但我们专注于**本地化、轻量化和易用性**，让每位开发者都能在本地快速获得专业的代码审查体验。

### ✨ 核心特性

- 🔐 **安全漏洞检测**
  - 硬编码密码/密钥检测
  - SQL 注入风险识别
  - XSS 攻击向量发现
  - 不安全的函数调用检测

- ⚡ **性能优化建议**
  - 循环优化检测
  - 内存泄漏识别
  - 不必要的克隆操作
  - 资源未释放检测

- 🎨 **代码风格检查**
  - 未使用变量/导入检测
  - 过长的函数识别
  - 代码复杂度分析
  - 命名规范检查

- 🐛 **Bug 预防**
  - 空指针异常检测
  - 异常处理不当识别
  - 类型不匹配检测
  - 资源泄漏预防

- 📈 **多样化报告**
  - 🖥️ 终端彩色可视化
  - 🌐 HTML 交互式报告
  - 📄 Markdown 文档
  - 📊 JSON 数据导出

### 🚀 快速开始

#### 环境要求

- Python 3.8 或更高版本
- pip 包管理器

#### 安装步骤

```bash
# 使用 pip 安装
pip install codereview-cli

# 或使用 uv 安装
uv pip install codereview-cli

# 从源码安装
git clone https://github.com/gitstq/CodeReview-CLI.git
cd CodeReview-CLI
pip install -e .
```

#### 基本使用

```bash
# 分析当前目录
codereview analyze .

# 分析指定文件
codereview analyze main.py

# 分析指定目录并导出 HTML 报告
codereview analyze ./src --output report.html

# 只显示严重问题
codereview analyze . --severity critical

# 分析特定语言
codereview analyze . --language python

# 排除特定文件
codereview analyze . --exclude "*.test.py" --exclude "node_modules/"
```

#### 查看可用规则

```bash
# 列出所有规则
codereview rules

# 查看 Python 安全规则
codereview rules --language python --category security
```

#### 初始化配置文件

```bash
# 在当前目录创建配置文件
codereview init

# 在指定目录创建配置文件
codereview init ./my-project
```

### 📖 详细使用指南

#### 命令行参数

```bash
codereview analyze [OPTIONS] PATH

参数:
  PATH                  要分析的代码文件或目录路径 [必填]

选项:
  -l, --language TEXT   指定代码语言
  -o, --output TEXT     输出报告文件路径
  -s, --severity TEXT   过滤严重级别 (all, critical, warning, info)
  -r, --rule TEXT       启用特定规则 (可多次使用)
  -e, --exclude TEXT    排除的文件或目录模式 (可多次使用)
  -c, --config TEXT     配置文件路径
  -v, --verbose         显示详细输出
  -V, --version         显示版本信息
  --help                显示帮助信息
```

#### 配置文件示例

创建 `.codereview.yml` 文件：

```yaml
# CodeReview-CLI 配置文件
language: auto
severity: all

exclude:
  - "*.min.js"
  - "node_modules/"
  - "__pycache__/"
  - ".git/"

rules:
  python:
    - id: PY001
      enabled: true
      severity: critical
    - id: PY002
      enabled: true
      severity: warning

output:
  format: terminal

performance:
  max_file_size: 1048576
  max_files: 1000
  workers: 4
```

#### 典型使用场景

**场景 1：代码提交前审查**
```bash
# 在 git pre-commit hook 中使用
codereview analyze . --severity critical
```

**场景 2：CI/CD 集成**
```bash
# 在 GitHub Actions 中使用
- name: Code Review
  run: |
    pip install codereview-cli
    codereview analyze . --output report.html
```

**场景 3：项目质量监控**
```bash
# 生成详细报告
codereview analyze ./src --output quality-report.html --verbose
```

### 💡 设计思路与迭代规划

#### 技术选型原因

- **Python**: 生态丰富，AST 分析能力强，跨平台兼容性好
- **Typer**: 基于类型提示，自动生成帮助信息，开发体验优秀
- **Rich**: 终端可视化效果出色，支持表格、面板、进度条等
- **AST**: 抽象语法树分析，准确理解代码结构

#### 后续功能迭代计划

- [ ] 支持更多语言（Ruby、PHP、Swift、Kotlin）
- [ ] AI 驱动的智能建议（集成 OpenAI API）
- [ ] 自定义规则插件系统
- [ ] IDE 集成（VS Code 扩展）
- [ ] 增量分析模式
- [ ] 团队共享规则配置
- [ ] SARIF 格式导出

#### 社区贡献方向

- 提交新的审查规则
- 改进现有规则的准确性
- 添加更多语言支持
- 完善文档和示例

### 📦 打包与部署指南

#### 本地开发环境

```bash
# 克隆仓库
git clone https://github.com/gitstq/CodeReview-CLI.git
cd CodeReview-CLI

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Linux/macOS
# 或 venv\Scripts\activate  # Windows

# 安装开发依赖
pip install -e ".[dev]"

# 运行测试
pytest

# 代码格式化
black src/ tests/
```

#### 构建发布包

```bash
# 安装构建工具
pip install build twine

# 构建包
python -m build

# 上传到 PyPI
python -m twine upload dist/*
```

### 🤝 贡献指南

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'feat: 添加某个特性'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 打开 Pull Request

### 📄 开源协议

本项目采用 [MIT](LICENSE) 协议开源。

---

## 繁體中文

### 🎉 專案介紹

CodeReview-CLI 是一款**輕量級、本地運行的智能代碼審查工具**，旨在幫助開發者在代碼提交前快速發現潛在問題，提升代碼品質。

**核心價值：**
- 🔒 **完全本地運行** - 代碼無需上傳到雲端，保護您的代碼隱私
- 🚀 **多語言支援** - 支援 Python、JavaScript、Java、Go、Rust、C++ 等主流語言
- 🎯 **智能規則引擎** - 內建安全、效能、風格、Bug 等多維度審查規則
- 📊 **可視化報告** - 終端彩色輸出，支援 HTML/JSON/Markdown 匯出
- ⚡ **極速分析** - 基於 AST 的靜態分析，毫秒級響應

### ✨ 核心特性

- 🔐 **安全漏洞檢測** - 硬編碼密碼、SQL 注入、XSS 攻擊等
- ⚡ **效能優化建議** - 循環優化、記憶體洩漏、資源釋放等
- 🎨 **代碼風格檢查** - 未使用變數、過長函數、命名規範等
- 🐛 **Bug 預防** - 空指標、異常處理、類型不匹配等
- 📈 **多樣化報告** - 終端、HTML、Markdown、JSON

### 🚀 快速開始

```bash
# 安裝
pip install codereview-cli

# 分析當前目錄
codereview analyze .

# 匯出 HTML 報告
codereview analyze ./src --output report.html
```

### 📖 詳細使用指南

請參考[簡體中文](#简体中文)部分的詳細文檔。

### 🤝 貢獻指南

歡迎提交 Issue 和 Pull Request！

### 📄 開源協議

[MIT](LICENSE) 協議。

---

## English

### 🎉 Introduction

CodeReview-CLI is a **lightweight, local intelligent code review tool** designed to help developers quickly identify potential issues before code submission and improve code quality.

**Core Values:**
- 🔒 **Fully Local** - No code uploaded to cloud, protecting your privacy
- 🚀 **Multi-Language** - Python, JavaScript, Java, Go, Rust, C++
- 🎯 **Smart Rules** - Security, performance, style, bug detection
- 📊 **Visual Reports** - Terminal colors, HTML/JSON/Markdown export
- ⚡ **Fast Analysis** - AST-based static analysis, millisecond response

### ✨ Features

- 🔐 **Security Detection** - Hardcoded passwords, SQL injection, XSS
- ⚡ **Performance Tips** - Loop optimization, memory leaks
- 🎨 **Style Checking** - Unused variables, long functions
- 🐛 **Bug Prevention** - Null pointers, exception handling
- 📈 **Rich Reports** - Terminal, HTML, Markdown, JSON

### 🚀 Quick Start

```bash
# Install
pip install codereview-cli

# Analyze current directory
codereview analyze .

# Export HTML report
codereview analyze ./src --output report.html
```

### 📖 Usage

See [简体中文](#简体中文) section for detailed documentation.

### 🤝 Contributing

Issues and Pull Requests are welcome!

### 📄 License

[MIT](LICENSE) License.

---

<div align="center">

**Made with ❤️ by CodeReview Team**

[GitHub](https://github.com/gitstq/CodeReview-CLI) | [Issues](https://github.com/gitstq/CodeReview-CLI/issues) | [Releases](https://github.com/gitstq/CodeReview-CLI/releases)

</div>
