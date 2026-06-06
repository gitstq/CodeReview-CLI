"""
报告生成器模块
提供终端显示和多种格式导出功能
"""

import json
from pathlib import Path
from typing import Optional
from datetime import datetime

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.tree import Tree
from rich.text import Text
from rich.progress import Progress
from rich.columns import Columns

from .analyzer import AnalysisResult, Issue


class ReportGenerator:
    """报告生成器"""
    
    def __init__(self, console: Optional[Console] = None):
        self.console = console or Console()
    
    def display(self, result: AnalysisResult, verbose: bool = False):
        """在终端显示报告"""
        self._display_summary(result)
        self._display_issues(result, verbose)
        self._display_statistics(result)
    
    def _display_summary(self, result: AnalysisResult):
        """显示摘要信息"""
        summary = result.summary
        
        # 创建摘要面板
        summary_text = Text()
        summary_text.append(f"📁 分析文件数: {summary.total_files}\n", style="cyan")
        summary_text.append(f"📊 代码总行数: {summary.total_lines}\n", style="cyan")
        summary_text.append(f"🐛 问题总数: {len(result.issues)}\n", style="yellow")
        summary_text.append(f"🔴 严重问题: {summary.critical_count}\n", style="red")
        summary_text.append(f"🟡 警告问题: {summary.warning_count}\n", style="yellow")
        summary_text.append(f"🔵 信息提示: {summary.info_count}\n", style="blue")
        summary_text.append(f"💡 优化建议: {summary.suggestion_count}\n", style="green")
        
        self.console.print(Panel(
            summary_text,
            title="📋 代码审查摘要",
            border_style="cyan"
        ))
    
    def _display_issues(self, result: AnalysisResult, verbose: bool = False):
        """显示问题详情"""
        if not result.issues:
            self.console.print(Panel(
                "[bold green]恭喜! 未发现代码问题[/bold green]",
                title="✅ 审查结果",
                border_style="green"
            ))
            return
        
        # 按严重级别排序
        severity_order = {"critical": 0, "warning": 1, "info": 2, "suggestion": 3}
        sorted_issues = sorted(
            result.issues,
            key=lambda x: (severity_order.get(x.severity, 99), x.file_path, x.line_number)
        )
        
        # 显示问题列表
        self.console.print(f"\n[bold]🔍 发现 {len(sorted_issues)} 个问题[/bold]\n")
        
        for i, issue in enumerate(sorted_issues, 1):
            severity_color = {
                "critical": "red",
                "warning": "yellow",
                "info": "blue",
                "suggestion": "green"
            }.get(issue.severity, "white")
            
            severity_emoji = {
                "critical": "🔴",
                "warning": "🟡",
                "info": "🔵",
                "suggestion": "💡"
            }.get(issue.severity, "⚪")
            
            # 创建问题面板
            issue_text = Text()
            issue_text.append(f"文件: ", style="dim")
            issue_text.append(f"{issue.file_path}", style="cyan")
            issue_text.append(f" (第 {issue.line_number} 行)\n", style="dim")
            
            if verbose and issue.code_snippet:
                issue_text.append(f"\n代码:\n", style="dim")
                issue_text.append(f"{issue.code_snippet}\n", style="yellow")
            
            issue_text.append(f"\n问题: ", style="dim")
            issue_text.append(f"{issue.message}\n", style="white")
            
            issue_text.append(f"建议: ", style="dim")
            issue_text.append(f"{issue.suggestion}\n", style="green")
            
            self.console.print(Panel(
                issue_text,
                title=f"{severity_emoji} [{severity_color}]{issue.rule_name}[/{severity_color}] ({issue.rule_id})",
                border_style=severity_color
            ))
    
    def _display_statistics(self, result: AnalysisResult):
        """显示统计信息"""
        if not result.issues:
            return
        
        # 按类别统计
        category_table = Table(title="📊 问题类别分布")
        category_table.add_column("类别", style="cyan")
        category_table.add_column("数量", style="yellow", justify="right")
        category_table.add_column("占比", style="green", justify="right")
        
        total = len(result.issues)
        for category, count in sorted(result.summary.issues_by_category.items()):
            percentage = (count / total) * 100
            category_table.add_row(
                category.upper(),
                str(count),
                f"{percentage:.1f}%"
            )
        
        self.console.print(category_table)
        
        # 按文件统计
        file_table = Table(title="📁 问题文件分布")
        file_table.add_column("文件", style="cyan")
        file_table.add_column("问题数", style="yellow", justify="right")
        
        for file_path, count in sorted(
            result.summary.issues_by_file.items(),
            key=lambda x: x[1],
            reverse=True
        )[:10]:  # 只显示前10个
            file_table.add_row(
                Path(file_path).name,
                str(count)
            )
        
        self.console.print(file_table)
    
    def export(self, result: AnalysisResult, output_path: str):
        """导出报告到文件"""
        output_path = Path(output_path)
        
        if output_path.suffix == ".json":
            self._export_json(result, output_path)
        elif output_path.suffix == ".html":
            self._export_html(result, output_path)
        elif output_path.suffix == ".md":
            self._export_markdown(result, output_path)
        else:
            raise ValueError(f"不支持的输出格式: {output_path.suffix}")
    
    def _export_json(self, result: AnalysisResult, output_path: Path):
        """导出JSON格式"""
        data = {
            "timestamp": datetime.now().isoformat(),
            "summary": {
                "total_files": result.summary.total_files,
                "total_lines": result.summary.total_lines,
                "total_issues": len(result.issues),
                "critical_count": result.summary.critical_count,
                "warning_count": result.summary.warning_count,
                "info_count": result.summary.info_count,
                "suggestion_count": result.summary.suggestion_count,
                "issues_by_category": result.summary.issues_by_category,
                "issues_by_file": result.summary.issues_by_file
            },
            "issues": [
                {
                    "rule_id": issue.rule_id,
                    "rule_name": issue.rule_name,
                    "file_path": issue.file_path,
                    "line_number": issue.line_number,
                    "column": issue.column,
                    "severity": issue.severity,
                    "category": issue.category,
                    "message": issue.message,
                    "suggestion": issue.suggestion,
                    "code_snippet": issue.code_snippet
                }
                for issue in result.issues
            ]
        }
        
        output_path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    
    def _export_html(self, result: AnalysisResult, output_path: Path):
        """导出HTML格式"""
        html_content = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>CodeReview-CLI 报告</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background: #f5f5f5; color: #333; line-height: 1.6; }}
        .container {{ max-width: 1200px; margin: 0 auto; padding: 20px; }}
        .header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 40px; border-radius: 10px; margin-bottom: 30px; }}
        .header h1 {{ font-size: 2.5em; margin-bottom: 10px; }}
        .header p {{ opacity: 0.9; font-size: 1.1em; }}
        .summary {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 20px; margin-bottom: 30px; }}
        .summary-card {{ background: white; padding: 25px; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); text-align: center; }}
        .summary-card .number {{ font-size: 2.5em; font-weight: bold; margin-bottom: 5px; }}
        .summary-card .label {{ color: #666; font-size: 0.9em; }}
        .critical {{ color: #e74c3c; }}
        .warning {{ color: #f39c12; }}
        .info {{ color: #3498db; }}
        .success {{ color: #2ecc71; }}
        .issues {{ background: white; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); overflow: hidden; }}
        .issue {{ padding: 20px; border-bottom: 1px solid #eee; }}
        .issue:last-child {{ border-bottom: none; }}
        .issue-header {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px; }}
        .issue-title {{ font-weight: bold; font-size: 1.1em; }}
        .issue-meta {{ color: #666; font-size: 0.9em; }}
        .issue-message {{ margin: 10px 0; padding: 10px; background: #f8f9fa; border-radius: 5px; }}
        .issue-suggestion {{ margin-top: 10px; padding: 10px; background: #e8f5e8; border-radius: 5px; color: #2c5f2d; }}
        .badge {{ display: inline-block; padding: 4px 12px; border-radius: 20px; font-size: 0.8em; font-weight: bold; }}
        .badge-critical {{ background: #fee; color: #c33; }}
        .badge-warning {{ background: #fff3cd; color: #856404; }}
        .badge-info {{ background: #e3f2fd; color: #1976d2; }}
        .badge-suggestion {{ background: #e8f5e8; color: #2e7d32; }}
        .footer {{ text-align: center; margin-top: 40px; padding: 20px; color: #666; }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🔍 CodeReview-CLI 报告</h1>
            <p>智能代码审查助手 | 生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
        </div>
        
        <div class="summary">
            <div class="summary-card">
                <div class="number">{result.summary.total_files}</div>
                <div class="label">分析文件数</div>
            </div>
            <div class="summary-card">
                <div class="number">{result.summary.total_lines}</div>
                <div class="label">代码总行数</div>
            </div>
            <div class="summary-card">
                <div class="number critical">{result.summary.critical_count}</div>
                <div class="label">严重问题</div>
            </div>
            <div class="summary-card">
                <div class="number warning">{result.summary.warning_count}</div>
                <div class="label">警告问题</div>
            </div>
            <div class="summary-card">
                <div class="number info">{result.summary.info_count}</div>
                <div class="label">信息提示</div>
            </div>
            <div class="summary-card">
                <div class="number success">{result.summary.suggestion_count}</div>
                <div class="label">优化建议</div>
            </div>
        </div>
        
        <div class="issues">
            <div style="padding: 20px; background: #f8f9fa; border-bottom: 1px solid #eee;">
                <h2>📋 问题详情</h2>
            </div>
"""
        
        # 添加问题详情
        severity_order = {"critical": 0, "warning": 1, "info": 2, "suggestion": 3}
        sorted_issues = sorted(
            result.issues,
            key=lambda x: (severity_order.get(x.severity, 99), x.file_path, x.line_number)
        )
        
        for issue in sorted_issues:
            badge_class = f"badge-{issue.severity}"
            html_content += f"""
            <div class="issue">
                <div class="issue-header">
                    <div>
                        <span class="badge {badge_class}">{issue.severity.upper()}</span>
                        <span class="issue-title">{issue.rule_name}</span>
                    </div>
                    <div class="issue-meta">{Path(issue.file_path).name}:{issue.line_number}</div>
                </div>
                <div class="issue-message">
                    <strong>问题描述:</strong> {issue.message}
                </div>
                <div class="issue-suggestion">
                    <strong>优化建议:</strong> {issue.suggestion}
                </div>
            </div>
"""
        
        html_content += """
        </div>
        
        <div class="footer">
            <p>由 CodeReview-CLI 生成 | <a href="https://github.com/gitstq/CodeReview-CLI">GitHub</a></p>
        </div>
    </div>
</body>
</html>
"""
        
        output_path.write_text(html_content, encoding="utf-8")
    
    def _export_markdown(self, result: AnalysisResult, output_path: Path):
        """导出Markdown格式"""
        md_content = f"""# 🔍 CodeReview-CLI 报告

> 生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## 📊 摘要

| 指标 | 数值 |
|------|------|
| 分析文件数 | {result.summary.total_files} |
| 代码总行数 | {result.summary.total_lines} |
| 严重问题 | {result.summary.critical_count} |
| 警告问题 | {result.summary.warning_count} |
| 信息提示 | {result.summary.info_count} |
| 优化建议 | {result.summary.suggestion_count} |

## 📋 问题详情

"""
        
        severity_order = {"critical": 0, "warning": 1, "info": 2, "suggestion": 3}
        sorted_issues = sorted(
            result.issues,
            key=lambda x: (severity_order.get(x.severity, 99), x.file_path, x.line_number)
        )
        
        for issue in sorted_issues:
            severity_emoji = {
                "critical": "🔴",
                "warning": "🟡",
                "info": "🔵",
                "suggestion": "💡"
            }.get(issue.severity, "⚪")
            
            md_content += f"""### {severity_emoji} {issue.rule_name} ({issue.rule_id})

- **文件**: `{issue.file_path}` (第 {issue.line_number} 行)
- **严重级别**: {issue.severity.upper()}
- **类别**: {issue.category.upper()}
- **问题描述**: {issue.message}
- **优化建议**: {issue.suggestion}

"""
        
        md_content += """---

*由 [CodeReview-CLI](https://github.com/gitstq/CodeReview-CLI) 生成*
"""
        
        output_path.write_text(md_content, encoding="utf-8")
