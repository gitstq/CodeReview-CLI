#!/usr/bin/env python3
"""
CodeReview-CLI 主入口
智能代码审查助手 - 本地AI驱动的代码质量分析工具
"""

import sys
from pathlib import Path
from typing import Optional, List

import typer
from rich.console import Console
from rich.panel import Panel
from rich.text import Text
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn

from .analyzer import CodeAnalyzer
from .reporter import ReportGenerator
from .config import Config

app = typer.Typer(
    name="codereview",
    help="🔍 智能代码审查助手 - Intelligent Code Review Assistant",
    add_completion=True,
)

console = Console()


def version_callback(value: bool):
    """版本信息回调"""
    if value:
        console.print(Panel(
            f"[bold cyan]CodeReview-CLI[/bold cyan] [green]v1.0.0[/green]\n"
            f"[dim]智能代码审查助手 | Intelligent Code Review Assistant[/dim]\n"
            f"[blue]https://github.com/gitstq/CodeReview-CLI[/blue]",
            title="版本信息",
            border_style="cyan"
        ))
        raise typer.Exit()


@app.command()
def analyze(
    path: str = typer.Argument(
        ...,
        help="要分析的代码文件或目录路径"
    ),
    language: Optional[str] = typer.Option(
        None, "--language", "-l",
        help="指定代码语言 (python, javascript, typescript, java, go, rust, cpp)"
    ),
    output: Optional[str] = typer.Option(
        None, "--output", "-o",
        help="输出报告文件路径 (支持 .html, .json, .md)"
    ),
    severity: str = typer.Option(
        "all", "--severity", "-s",
        help="过滤严重级别: all, critical, warning, info"
    ),
    rules: Optional[List[str]] = typer.Option(
        None, "--rule", "-r",
        help="启用特定规则 (可多次使用)"
    ),
    exclude: Optional[List[str]] = typer.Option(
        None, "--exclude", "-e",
        help="排除的文件或目录模式 (可多次使用)"
    ),
    config_file: Optional[str] = typer.Option(
        None, "--config", "-c",
        help="配置文件路径"
    ),
    verbose: bool = typer.Option(
        False, "--verbose", "-v",
        help="显示详细输出"
    ),
    version: bool = typer.Option(
        False, "--version", "-V",
        callback=version_callback,
        is_eager=True,
        help="显示版本信息"
    ),
):
    """
    🔍 分析代码质量并生成审查报告
    
    示例:
        codereview analyze ./src
        codereview analyze ./main.py --language python --output report.html
        codereview analyze ./src --severity critical --exclude "test_*" --exclude "*.min.js"
    """
    target_path = Path(path)
    
    if not target_path.exists():
        console.print(f"[bold red]错误:[/bold red] 路径不存在: {path}")
        raise typer.Exit(1)
    
    # 加载配置
    config = Config(config_file)
    
    # 初始化分析器
    analyzer = CodeAnalyzer(
        language=language,
        severity=severity,
        rules=rules,
        exclude_patterns=exclude or [],
        config=config
    )
    
    # 显示分析信息
    console.print(Panel(
        f"[bold cyan]目标路径:[/bold cyan] {target_path.absolute()}\n"
        f"[bold cyan]代码语言:[/bold cyan] {language or '自动检测'}\n"
        f"[bold cyan]严重级别:[/bold cyan] {severity}\n"
        f"[bold cyan]输出格式:[/bold cyan] {output or '终端显示'}",
        title="🔍 代码审查配置",
        border_style="blue"
    ))
    
    # 执行分析
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
    ) as progress:
        task = progress.add_task("正在分析代码...", total=None)
        
        try:
            results = analyzer.analyze(target_path)
            progress.update(task, description="分析完成!")
        except Exception as e:
            console.print(f"[bold red]分析失败:[/bold red] {str(e)}")
            raise typer.Exit(1)
    
    # 生成报告
    reporter = ReportGenerator(console)
    
    if output:
        reporter.export(results, output)
        console.print(f"[bold green]报告已保存:[/bold green] {output}")
    else:
        reporter.display(results, verbose=verbose)
    
    # 返回退出码
    if results.summary.critical_count > 0:
        raise typer.Exit(2)
    elif results.summary.warning_count > 0:
        raise typer.Exit(1)


@app.command()
def rules(
    language: Optional[str] = typer.Option(
        None, "--language", "-l",
        help="过滤特定语言的规则"
    ),
    category: Optional[str] = typer.Option(
        None, "--category", "-c",
        help="过滤特定类别的规则 (security, performance, style, bug)"
    ),
):
    """
    📋 列出所有可用的代码审查规则
    
    示例:
        codereview rules
        codereview rules --language python --category security
    """
    analyzer = CodeAnalyzer()
    rule_list = analyzer.get_rules(language=language, category=category)
    
    table = Table(title="📋 可用审查规则")
    table.add_column("规则ID", style="cyan", no_wrap=True)
    table.add_column("名称", style="green")
    table.add_column("语言", style="yellow")
    table.add_column("类别", style="magenta")
    table.add_column("严重级别", style="red")
    table.add_column("描述", style="white")
    
    for rule in rule_list:
        table.add_row(
            rule.id,
            rule.name,
            rule.language,
            rule.category,
            rule.severity,
            rule.description
        )
    
    console.print(table)


@app.command()
def init(
    path: str = typer.Argument(
        ".",
        help="初始化配置文件的目录"
    ),
):
    """
    🚀 初始化 CodeReview-CLI 配置文件
    
    示例:
        codereview init
        codereview init ./my-project
    """
    config_path = Path(path) / ".codereview.yml"
    
    if config_path.exists():
        overwrite = typer.confirm(f"配置文件已存在: {config_path}\n是否覆盖?")
        if not overwrite:
            console.print("[yellow]已取消初始化[/yellow]")
            return
    
    config_content = """# CodeReview-CLI 配置文件
# 智能代码审查助手配置

# 默认分析语言
language: auto

# 严重级别过滤: all, critical, warning, info
severity: all

# 排除的文件或目录模式
exclude:
  - "*.min.js"
  - "*.min.css"
  - "node_modules/"
  - "__pycache__/"
  - "*.pyc"
  - ".git/"
  - "dist/"
  - "build/"
  - "*.test.js"
  - "*_test.go"

# 规则配置
rules:
  # Python 规则
  python:
    - id: PY001
      enabled: true
      severity: critical
    - id: PY002
      enabled: true
      severity: warning
  
  # JavaScript/TypeScript 规则
  javascript:
    - id: JS001
      enabled: true
      severity: critical
    - id: JS002
      enabled: true
      severity: warning

# 输出配置
output:
  format: terminal  # terminal, html, json, markdown
  theme: default
  
# 性能配置
performance:
  max_file_size: 1048576  # 最大文件大小 (1MB)
  max_files: 1000         # 最大分析文件数
  workers: 4              # 并行工作线程数
"""
    
    config_path.write_text(config_content, encoding="utf-8")
    
    console.print(Panel(
        f"[bold green]配置文件已创建:[/bold green] {config_path.absolute()}\n\n"
        f"[dim]您可以根据项目需求编辑此配置文件[/dim]\n"
        f"[blue]运行 `codereview analyze .` 开始代码审查[/blue]",
        title="🚀 初始化完成",
        border_style="green"
    ))


def main():
    """主入口函数"""
    app()


if __name__ == "__main__":
    main()
