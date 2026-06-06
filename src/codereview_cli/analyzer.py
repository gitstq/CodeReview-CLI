"""
代码分析器核心模块
提供多语言代码静态分析能力
"""

import ast
import re
from pathlib import Path
from typing import List, Optional, Dict, Any
from dataclasses import dataclass, field
from enum import Enum
import json


class Severity(Enum):
    """严重级别枚举"""
    CRITICAL = "critical"
    WARNING = "warning"
    INFO = "info"
    SUGGESTION = "suggestion"


class Category(Enum):
    """规则类别枚举"""
    SECURITY = "security"
    PERFORMANCE = "performance"
    STYLE = "style"
    BUG = "bug"
    BEST_PRACTICE = "best_practice"


@dataclass
class Rule:
    """规则定义"""
    id: str
    name: str
    language: str
    category: str
    severity: str
    description: str
    enabled: bool = True


@dataclass
class Issue:
    """问题定义"""
    rule_id: str
    rule_name: str
    file_path: str
    line_number: int
    column: int
    severity: str
    category: str
    message: str
    suggestion: str
    code_snippet: str = ""


@dataclass
class AnalysisSummary:
    """分析摘要"""
    total_files: int = 0
    total_lines: int = 0
    critical_count: int = 0
    warning_count: int = 0
    info_count: int = 0
    suggestion_count: int = 0
    issues_by_category: Dict[str, int] = field(default_factory=dict)
    issues_by_file: Dict[str, int] = field(default_factory=dict)


@dataclass
class AnalysisResult:
    """分析结果"""
    issues: List[Issue] = field(default_factory=list)
    summary: AnalysisSummary = field(default_factory=AnalysisSummary)
    files_analyzed: List[str] = field(default_factory=list)


class CodeAnalyzer:
    """代码分析器"""
    
    def __init__(
        self,
        language: Optional[str] = None,
        severity: str = "all",
        rules: Optional[List[str]] = None,
        exclude_patterns: Optional[List[str]] = None,
        config: Optional[Any] = None
    ):
        self.language = language
        self.severity = severity
        self.rules = rules or []
        self.exclude_patterns = exclude_patterns or []
        self.config = config
        self._init_rules()
    
    def _init_rules(self):
        """初始化规则库"""
        self.rule_library = {
            "python": [
                Rule("PY001", "硬编码密码", "python", "security", "critical", 
                     "检测到可能的硬编码密码或密钥"),
                Rule("PY002", "SQL注入风险", "python", "security", "critical",
                     "字符串拼接SQL语句存在注入风险"),
                Rule("PY003", "未处理异常", "python", "bug", "warning",
                     "捕获异常后未进行任何处理"),
                Rule("PY004", "未使用导入", "python", "style", "info",
                     "导入的模块未被使用"),
                Rule("PY005", "过长的函数", "python", "style", "warning",
                     "函数超过50行，建议拆分"),
                Rule("PY006", "未使用变量", "python", "style", "info",
                     "变量定义后未被使用"),
                Rule("PY007", "裸except", "python", "bug", "critical",
                     "使用裸except会捕获所有异常包括KeyboardInterrupt"),
                Rule("PY008", "文件未关闭", "python", "bug", "warning",
                     "打开文件后未确保关闭"),
                Rule("PY009", "列表推导优化", "python", "performance", "suggestion",
                     "建议使用列表推导替代循环"),
                Rule("PY010", "f-string优化", "python", "performance", "suggestion",
                     "建议使用f-string替代字符串拼接"),
            ],
            "javascript": [
                Rule("JS001", "eval使用", "javascript", "security", "critical",
                     "使用eval()存在代码注入风险"),
                Rule("JS002", "innerHTML", "javascript", "security", "critical",
                     "使用innerHTML可能导致XSS攻击"),
                Rule("JS003", "未定义变量", "javascript", "bug", "warning",
                     "使用未声明的变量"),
                Rule("JS004", "console.log", "javascript", "style", "info",
                     "生产代码中不应保留console.log"),
                Rule("JS005", "var使用", "javascript", "style", "warning",
                     "建议使用let或const替代var"),
                Rule("JS006", "==替代===", "javascript", "bug", "warning",
                     "建议使用===替代==进行严格比较"),
                Rule("JS007", "回调地狱", "javascript", "style", "suggestion",
                     "建议使用async/await替代嵌套回调"),
                Rule("JS008", "内存泄漏", "javascript", "performance", "warning",
                     "事件监听器可能未正确移除"),
            ],
            "java": [
                Rule("JV001", "SQL注入", "java", "security", "critical",
                     "字符串拼接SQL语句存在注入风险"),
                Rule("JV002", "空指针", "java", "bug", "warning",
                     "可能出现空指针异常"),
                Rule("JV003", "资源未关闭", "java", "bug", "warning",
                     "打开的资源未确保关闭"),
                Rule("JV004", "魔法数字", "java", "style", "info",
                     "建议使用常量替代魔法数字"),
            ],
            "go": [
                Rule("GO001", "错误未处理", "go", "bug", "critical",
                     "函数返回的错误未被处理"),
                Rule("GO002", "defer在循环中", "go", "performance", "warning",
                     "在循环中使用defer可能导致性能问题"),
                Rule("GO003", "未使用导入", "go", "style", "warning",
                     "导入的包未被使用"),
            ],
            "rust": [
                Rule("RS001", "unwrap使用", "rust", "bug", "warning",
                     "使用unwrap()可能导致panic"),
                Rule("RS002", "unsafe代码", "rust", "security", "critical",
                     "使用unsafe代码块需要特别审查"),
                Rule("RS003", "克隆过度", "rust", "performance", "suggestion",
                     "可能存在不必要的克隆操作"),
            ],
            "cpp": [
                Rule("CP001", "缓冲区溢出", "cpp", "security", "critical",
                     "使用不安全的字符串操作函数"),
                Rule("CP002", "内存泄漏", "cpp", "bug", "critical",
                     "动态分配的内存未释放"),
                Rule("CP003", "空指针", "cpp", "bug", "warning",
                     "可能出现空指针解引用"),
            ]
        }
    
    def get_rules(self, language: Optional[str] = None, category: Optional[str] = None) -> List[Rule]:
        """获取规则列表"""
        rules = []
        for lang, lang_rules in self.rule_library.items():
            if language and lang != language:
                continue
            for rule in lang_rules:
                if category and rule.category != category:
                    continue
                rules.append(rule)
        return rules
    
    def analyze(self, target_path: Path) -> AnalysisResult:
        """分析目标路径"""
        result = AnalysisResult()
        
        if target_path.is_file():
            files = [target_path]
        else:
            files = self._collect_files(target_path)
        
        for file_path in files:
            if self._should_exclude(file_path):
                continue
            
            try:
                file_issues = self._analyze_file(file_path)
                result.issues.extend(file_issues)
                result.files_analyzed.append(str(file_path))
                result.summary.total_files += 1
            except Exception as e:
                print(f"分析文件失败 {file_path}: {e}")
        
        self._update_summary(result)
        return result
    
    def _collect_files(self, directory: Path) -> List[Path]:
        """收集要分析的文件"""
        files = []
        language_extensions = {
            "python": [".py"],
            "javascript": [".js", ".jsx"],
            "typescript": [".ts", ".tsx"],
            "java": [".java"],
            "go": [".go"],
            "rust": [".rs"],
            "cpp": [".cpp", ".cc", ".cxx", ".h", ".hpp"]
        }
        
        if self.language and self.language in language_extensions:
            extensions = language_extensions[self.language]
        else:
            extensions = [ext for exts in language_extensions.values() for ext in exts]
        
        for ext in extensions:
            files.extend(directory.rglob(f"*{ext}"))
        
        return files
    
    def _should_exclude(self, file_path: Path) -> bool:
        """检查是否应该排除文件"""
        for pattern in self.exclude_patterns:
            if re.search(pattern.replace("*", ".*"), str(file_path)):
                return True
        
        # 默认排除规则
        default_excludes = [
            r"node_modules", r"__pycache__", r"\.git", r"dist", r"build",
            r"\.min\.(js|css)$", r"\.pyc$"
        ]
        for pattern in default_excludes:
            if re.search(pattern, str(file_path)):
                return True
        
        return False
    
    def _analyze_file(self, file_path: Path) -> List[Issue]:
        """分析单个文件"""
        issues = []
        content = file_path.read_text(encoding="utf-8", errors="ignore")
        lines = content.split("\n")
        
        # 检测语言
        language = self._detect_language(file_path)
        if not language or language not in self.rule_library:
            return issues
        
        # 获取该语言的规则
        rules = self.rule_library[language]
        
        # 根据过滤条件筛选规则
        if self.severity != "all":
            rules = [r for r in rules if r.severity == self.severity]
        
        if self.rules:
            rules = [r for r in rules if r.id in self.rules]
        
        # 执行分析
        for rule in rules:
            rule_issues = self._check_rule(rule, file_path, content, lines)
            issues.extend(rule_issues)
        
        return issues
    
    def _detect_language(self, file_path: Path) -> Optional[str]:
        """检测文件语言"""
        if self.language:
            return self.language
        
        extension_map = {
            ".py": "python",
            ".js": "javascript",
            ".jsx": "javascript",
            ".ts": "javascript",
            ".tsx": "javascript",
            ".java": "java",
            ".go": "go",
            ".rs": "rust",
            ".cpp": "cpp",
            ".cc": "cpp",
            ".cxx": "cpp",
            ".h": "cpp",
            ".hpp": "cpp"
        }
        
        return extension_map.get(file_path.suffix.lower())
    
    def _check_rule(self, rule: Rule, file_path: Path, content: str, lines: List[str]) -> List[Issue]:
        """检查特定规则"""
        issues = []
        
        if rule.language == "python":
            issues = self._check_python_rule(rule, file_path, content, lines)
        elif rule.language == "javascript":
            issues = self._check_javascript_rule(rule, file_path, content, lines)
        elif rule.language == "java":
            issues = self._check_java_rule(rule, file_path, content, lines)
        elif rule.language == "go":
            issues = self._check_go_rule(rule, file_path, content, lines)
        elif rule.language == "rust":
            issues = self._check_rust_rule(rule, file_path, content, lines)
        elif rule.language == "cpp":
            issues = self._check_cpp_rule(rule, file_path, content, lines)
        
        return issues
    
    def _check_python_rule(self, rule: Rule, file_path: Path, content: str, lines: List[str]) -> List[Issue]:
        """检查Python规则"""
        issues = []
        
        if rule.id == "PY001":  # 硬编码密码
            password_patterns = [
                r'password\s*=\s*["\'][^"\']+["\']',
                r'passwd\s*=\s*["\'][^"\']+["\']',
                r'secret\s*=\s*["\'][^"\']+["\']',
                r'api_key\s*=\s*["\'][^"\']+["\']',
                r'token\s*=\s*["\'][^"\']+["\']',
            ]
            for i, line in enumerate(lines, 1):
                for pattern in password_patterns:
                    if re.search(pattern, line, re.IGNORECASE):
                        issues.append(Issue(
                            rule_id=rule.id,
                            rule_name=rule.name,
                            file_path=str(file_path),
                            line_number=i,
                            column=line.find("=") + 1,
                            severity=rule.severity,
                            category=rule.category,
                            message=f"检测到可能的硬编码密码或密钥",
                            suggestion="使用环境变量或配置文件存储敏感信息",
                            code_snippet=line.strip()
                        ))
        
        elif rule.id == "PY002":  # SQL注入风险
            sql_patterns = [
                r'execute\s*\(\s*["\'].*\%.*["\']',
                r'execute\s*\(\s*f["\']',
                r'\.format\s*\(',
                r'%\s*\(',
            ]
            for i, line in enumerate(lines, 1):
                if any(re.search(p, line) for p in sql_patterns):
                    issues.append(Issue(
                        rule_id=rule.id,
                        rule_name=rule.name,
                        file_path=str(file_path),
                        line_number=i,
                        column=1,
                        severity=rule.severity,
                        category=rule.category,
                        message="字符串拼接SQL语句存在注入风险",
                        suggestion="使用参数化查询或ORM",
                        code_snippet=line.strip()
                    ))
        
        elif rule.id == "PY003":  # 未处理异常
            for i, line in enumerate(lines, 1):
                if re.search(r'except\s*:\s*$', line.strip()) or re.search(r'except\s+\w+\s*:\s*pass', line):
                    issues.append(Issue(
                        rule_id=rule.id,
                        rule_name=rule.name,
                        file_path=str(file_path),
                        line_number=i,
                        column=1,
                        severity=rule.severity,
                        category=rule.category,
                        message="捕获异常后未进行任何处理",
                        suggestion="添加异常处理逻辑或记录日志",
                        code_snippet=line.strip()
                    ))
        
        elif rule.id == "PY004":  # 未使用导入
            try:
                tree = ast.parse(content)
                imports = []
                for node in ast.walk(tree):
                    if isinstance(node, (ast.Import, ast.ImportFrom)):
                        for alias in node.names:
                            imports.append((alias.name, node.lineno))
                
                # 简化检查：检查导入名称是否在后续代码中使用
                for import_name, line_no in imports:
                    if import_name not in content.split("\n")[line_no:]:
                        issues.append(Issue(
                            rule_id=rule.id,
                            rule_name=rule.name,
                            file_path=str(file_path),
                            line_number=line_no,
                            column=1,
                            severity=rule.severity,
                            category=rule.category,
                            message=f"导入的模块 '{import_name}' 可能未被使用",
                            suggestion="删除未使用的导入",
                            code_snippet=lines[line_no - 1].strip()
                        ))
            except SyntaxError:
                pass
        
        elif rule.id == "PY005":  # 过长的函数
            try:
                tree = ast.parse(content)
                for node in ast.walk(tree):
                    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        func_lines = node.end_lineno - node.lineno if node.end_lineno else 0
                        if func_lines > 50:
                            issues.append(Issue(
                                rule_id=rule.id,
                                rule_name=rule.name,
                                file_path=str(file_path),
                                line_number=node.lineno,
                                column=node.col_offset,
                                severity=rule.severity,
                                category=rule.category,
                                message=f"函数 '{node.name}' 有 {func_lines} 行，建议拆分",
                                suggestion="将函数拆分为多个小函数，每个函数只做一件事",
                                code_snippet=lines[node.lineno - 1].strip()
                            ))
            except SyntaxError:
                pass
        
        elif rule.id == "PY007":  # 裸except
            for i, line in enumerate(lines, 1):
                if re.search(r'except\s*:\s*$', line.strip()):
                    issues.append(Issue(
                        rule_id=rule.id,
                        rule_name=rule.name,
                        file_path=str(file_path),
                        line_number=i,
                        column=1,
                        severity=rule.severity,
                        category=rule.category,
                        message="使用裸except会捕获所有异常包括KeyboardInterrupt",
                        suggestion="指定具体的异常类型，如 except ValueError:",
                        code_snippet=line.strip()
                    ))
        
        elif rule.id == "PY008":  # 文件未关闭
            for i, line in enumerate(lines, 1):
                if re.search(r'open\s*\(', line) and "with" not in line and "close()" not in content:
                    issues.append(Issue(
                        rule_id=rule.id,
                        rule_name=rule.name,
                        file_path=str(file_path),
                        line_number=i,
                        column=line.find("open"),
                        severity=rule.severity,
                        category=rule.category,
                        message="打开文件后未确保关闭",
                        suggestion="使用 'with open(...) as f:' 语句",
                        code_snippet=line.strip()
                    ))
        
        elif rule.id == "PY009":  # 列表推导优化
            for i, line in enumerate(lines, 1):
                if re.search(r'for\s+\w+\s+in\s+\w+.*:\s*$', line) and i < len(lines):
                    next_line = lines[i] if i < len(lines) else ""
                    if ".append(" in next_line:
                        issues.append(Issue(
                            rule_id=rule.id,
                            rule_name=rule.name,
                            file_path=str(file_path),
                            line_number=i,
                            column=1,
                            severity=rule.severity,
                            category=rule.category,
                            message="建议使用列表推导替代循环",
                            suggestion="使用 [x for x in items] 替代循环append",
                            code_snippet=line.strip()
                        ))
        
        elif rule.id == "PY010":  # f-string优化
            for i, line in enumerate(lines, 1):
                if "+" in line and '"' in line and "%" not in line and ".format(" not in line:
                    if re.search(r'["\']\s*\+\s*\w+\s*\+\s*["\']', line):
                        issues.append(Issue(
                            rule_id=rule.id,
                            rule_name=rule.name,
                            file_path=str(file_path),
                            line_number=i,
                            column=line.find("+"),
                            severity=rule.severity,
                            category=rule.category,
                            message="建议使用f-string替代字符串拼接",
                            suggestion="使用 f'Hello {name}' 替代 'Hello ' + name",
                            code_snippet=line.strip()
                        ))
        
        return issues
    
    def _check_javascript_rule(self, rule: Rule, file_path: Path, content: str, lines: List[str]) -> List[Issue]:
        """检查JavaScript规则"""
        issues = []
        
        if rule.id == "JS001":  # eval使用
            for i, line in enumerate(lines, 1):
                if "eval(" in line:
                    issues.append(Issue(
                        rule_id=rule.id,
                        rule_name=rule.name,
                        file_path=str(file_path),
                        line_number=i,
                        column=line.find("eval("),
                        severity=rule.severity,
                        category=rule.category,
                        message="使用eval()存在代码注入风险",
                        suggestion="避免使用eval，使用JSON.parse或替代方案",
                        code_snippet=line.strip()
                    ))
        
        elif rule.id == "JS002":  # innerHTML
            for i, line in enumerate(lines, 1):
                if ".innerHTML" in line:
                    issues.append(Issue(
                        rule_id=rule.id,
                        rule_name=rule.name,
                        file_path=str(file_path),
                        line_number=i,
                        column=line.find("innerHTML"),
                        severity=rule.severity,
                        category=rule.category,
                        message="使用innerHTML可能导致XSS攻击",
                        suggestion="使用textContent或安全的DOM操作方法",
                        code_snippet=line.strip()
                    ))
        
        elif rule.id == "JS005":  # var使用
            for i, line in enumerate(lines, 1):
                if re.search(r'\bvar\s+', line):
                    issues.append(Issue(
                        rule_id=rule.id,
                        rule_name=rule.name,
                        file_path=str(file_path),
                        line_number=i,
                        column=line.find("var"),
                        severity=rule.severity,
                        category=rule.category,
                        message="建议使用let或const替代var",
                        suggestion="使用const（不变）或let（可变）替代var",
                        code_snippet=line.strip()
                    ))
        
        elif rule.id == "JS006":  # ==替代===
            for i, line in enumerate(lines, 1):
                if re.search(r'[^=!]==[^=]', line) and "//" not in line:
                    issues.append(Issue(
                        rule_id=rule.id,
                        rule_name=rule.name,
                        file_path=str(file_path),
                        line_number=i,
                        column=line.find("=="),
                        severity=rule.severity,
                        category=rule.category,
                        message="建议使用===替代==进行严格比较",
                        suggestion="使用===进行类型和值的同时比较",
                        code_snippet=line.strip()
                    ))
        
        return issues
    
    def _check_java_rule(self, rule: Rule, file_path: Path, content: str, lines: List[str]) -> List[Issue]:
        """检查Java规则"""
        issues = []
        
        if rule.id == "JV001":  # SQL注入
            for i, line in enumerate(lines, 1):
                if "executeQuery(" in line or "executeUpdate(" in line:
                    if "+" in line:
                        issues.append(Issue(
                            rule_id=rule.id,
                            rule_name=rule.name,
                            file_path=str(file_path),
                            line_number=i,
                            column=1,
                            severity=rule.severity,
                            category=rule.category,
                            message="字符串拼接SQL语句存在注入风险",
                            suggestion="使用PreparedStatement进行参数化查询",
                            code_snippet=line.strip()
                        ))
        
        elif rule.id == "JV004":  # 魔法数字
            for i, line in enumerate(lines, 1):
                if re.search(r'\b\d{2,}\b', line) and "//" not in line:
                    issues.append(Issue(
                        rule_id=rule.id,
                        rule_name=rule.name,
                        file_path=str(file_path),
                        line_number=i,
                        column=line.find(re.search(r'\b\d{2,}\b', line).group()),
                        severity=rule.severity,
                        category=rule.category,
                        message="建议使用常量替代魔法数字",
                        suggestion="定义有意义的常量名称",
                        code_snippet=line.strip()
                    ))
        
        return issues
    
    def _check_go_rule(self, rule: Rule, file_path: Path, content: str, lines: List[str]) -> List[Issue]:
        """检查Go规则"""
        issues = []
        
        if rule.id == "GO001":  # 错误未处理
            for i, line in enumerate(lines, 1):
                if re.search(r'\w+\([^)]*\)\s*$', line) and i < len(lines):
                    if "error" in lines[i-1] if i > 0 else "":
                        issues.append(Issue(
                            rule_id=rule.id,
                            rule_name=rule.name,
                            file_path=str(file_path),
                            line_number=i,
                            column=1,
                            severity=rule.severity,
                            category=rule.category,
                            message="函数返回的错误未被处理",
                            suggestion="检查并处理错误返回值",
                            code_snippet=line.strip()
                        ))
        
        elif rule.id == "GO002":  # defer在循环中
            for i, line in enumerate(lines, 1):
                if "defer " in line:
                    # 检查是否在循环中
                    for j in range(max(0, i-5), i):
                        if "for " in lines[j]:
                            issues.append(Issue(
                                rule_id=rule.id,
                                rule_name=rule.name,
                                file_path=str(file_path),
                                line_number=i,
                                column=line.find("defer"),
                                severity=rule.severity,
                                category=rule.category,
                                message="在循环中使用defer可能导致性能问题",
                                suggestion="将defer移出循环或重构代码",
                                code_snippet=line.strip()
                            ))
                            break
        
        return issues
    
    def _check_rust_rule(self, rule: Rule, file_path: Path, content: str, lines: List[str]) -> List[Issue]:
        """检查Rust规则"""
        issues = []
        
        if rule.id == "RS001":  # unwrap使用
            for i, line in enumerate(lines, 1):
                if ".unwrap()" in line:
                    issues.append(Issue(
                        rule_id=rule.id,
                        rule_name=rule.name,
                        file_path=str(file_path),
                        line_number=i,
                        column=line.find("unwrap"),
                        severity=rule.severity,
                        category=rule.category,
                        message="使用unwrap()可能导致panic",
                        suggestion="使用?运算符或match处理错误",
                        code_snippet=line.strip()
                    ))
        
        elif rule.id == "RS002":  # unsafe代码
            for i, line in enumerate(lines, 1):
                if "unsafe " in line:
                    issues.append(Issue(
                        rule_id=rule.id,
                        rule_name=rule.name,
                        file_path=str(file_path),
                        line_number=i,
                        column=line.find("unsafe"),
                        severity=rule.severity,
                        category=rule.category,
                        message="使用unsafe代码块需要特别审查",
                        suggestion="确保unsafe代码的必要性和安全性",
                        code_snippet=line.strip()
                    ))
        
        return issues
    
    def _check_cpp_rule(self, rule: Rule, file_path: Path, content: str, lines: List[str]) -> List[Issue]:
        """检查C++规则"""
        issues = []
        
        if rule.id == "CP001":  # 缓冲区溢出
            unsafe_functions = ["strcpy", "strcat", "sprintf", "gets"]
            for i, line in enumerate(lines, 1):
                for func in unsafe_functions:
                    if func + "(" in line:
                        issues.append(Issue(
                            rule_id=rule.id,
                            rule_name=rule.name,
                            file_path=str(file_path),
                            line_number=i,
                            column=line.find(func),
                            severity=rule.severity,
                            category=rule.category,
                            message=f"使用不安全的字符串操作函数 {func}",
                            suggestion=f"使用安全的替代函数如 {func}_s 或 std::string",
                            code_snippet=line.strip()
                        ))
        
        elif rule.id == "CP002":  # 内存泄漏
            for i, line in enumerate(lines, 1):
                if "new " in line and "delete" not in content:
                    issues.append(Issue(
                        rule_id=rule.id,
                        rule_name=rule.name,
                        file_path=str(file_path),
                        line_number=i,
                        column=line.find("new"),
                        severity=rule.severity,
                        category=rule.category,
                        message="动态分配的内存未释放",
                        suggestion="使用智能指针或确保delete对应new",
                        code_snippet=line.strip()
                    ))
        
        return issues
    
    def _update_summary(self, result: AnalysisResult):
        """更新分析摘要"""
        for issue in result.issues:
            if issue.severity == "critical":
                result.summary.critical_count += 1
            elif issue.severity == "warning":
                result.summary.warning_count += 1
            elif issue.severity == "info":
                result.summary.info_count += 1
            elif issue.severity == "suggestion":
                result.summary.suggestion_count += 1
            
            # 按类别统计
            if issue.category not in result.summary.issues_by_category:
                result.summary.issues_by_category[issue.category] = 0
            result.summary.issues_by_category[issue.category] += 1
            
            # 按文件统计
            if issue.file_path not in result.summary.issues_by_file:
                result.summary.issues_by_file[issue.file_path] = 0
            result.summary.issues_by_file[issue.file_path] += 1
        
        result.summary.total_lines = sum(
            len(Path(f).read_text(encoding="utf-8", errors="ignore").split("\n"))
            for f in result.files_analyzed
        )
