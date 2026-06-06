"""
分析器单元测试
"""

import pytest
from pathlib import Path
from codereview_cli.analyzer import CodeAnalyzer, AnalysisResult


class TestCodeAnalyzer:
    """测试代码分析器"""
    
    def test_analyze_python_file(self, tmp_path):
        """测试分析Python文件"""
        # 创建测试文件
        test_file = tmp_path / "test.py"
        test_file.write_text("""
password = "secret123"

def long_function():
    a = 1
    b = 2
    c = 3
    d = 4
    e = 5
    f = 6
    g = 7
    h = 8
    i = 9
    j = 10
    k = 11
    l = 12
    m = 13
    n = 14
    o = 15
    p = 16
    q = 17
    r = 18
    s = 19
    t = 20
    u = 21
    v = 22
    w = 23
    x = 24
    y = 25
    z = 26
    aa = 27
    bb = 28
    cc = 29
    dd = 30
    ee = 31
    ff = 32
    gg = 33
    hh = 34
    ii = 35
    jj = 36
    kk = 37
    ll = 38
    mm = 39
    nn = 40
    oo = 41
    pp = 42
    qq = 43
    rr = 44
    ss = 45
    tt = 46
    uu = 47
    vv = 48
    ww = 49
    xx = 50
    yy = 51
    zz = 52
    return a + b + c + d + e + f + g + h + i + j + k + l + m + n + o + p + q + r + s + t + u + v + w + x + y + z + aa + bb + cc + dd + ee + ff + gg + hh + ii + jj + kk + ll + mm + nn + oo + pp + qq + rr + ss + tt + uu + vv + ww + xx + yy + zz

try:
    pass
except:
    pass
""")
        
        analyzer = CodeAnalyzer(language="python")
        result = analyzer.analyze(test_file)
        
        assert isinstance(result, AnalysisResult)
        assert result.summary.total_files == 1
        assert len(result.issues) > 0
        
        # 检查是否检测到硬编码密码
        password_issues = [i for i in result.issues if i.rule_id == "PY001"]
        assert len(password_issues) > 0
        
        # 检查是否检测到裸except
        except_issues = [i for i in result.issues if i.rule_id == "PY007"]
        assert len(except_issues) > 0
    
    def test_analyze_javascript_file(self, tmp_path):
        """测试分析JavaScript文件"""
        test_file = tmp_path / "test.js"
        test_file.write_text("""
var x = 1;
if (x == 1) {
    console.log("test");
}
eval("alert('test')");
""")
        
        analyzer = CodeAnalyzer(language="javascript")
        result = analyzer.analyze(test_file)
        
        assert result.summary.total_files == 1
        assert len(result.issues) > 0
        
        # 检查是否检测到eval使用
        eval_issues = [i for i in result.issues if i.rule_id == "JS001"]
        assert len(eval_issues) > 0
        
        # 检查是否检测到var使用
        var_issues = [i for i in result.issues if i.rule_id == "JS005"]
        assert len(var_issues) > 0
    
    def test_get_rules(self):
        """测试获取规则列表"""
        analyzer = CodeAnalyzer()
        
        # 获取所有规则
        all_rules = analyzer.get_rules()
        assert len(all_rules) > 0
        
        # 获取Python规则
        python_rules = analyzer.get_rules(language="python")
        assert len(python_rules) > 0
        assert all(r.language == "python" for r in python_rules)
        
        # 获取安全规则
        security_rules = analyzer.get_rules(category="security")
        assert len(security_rules) > 0
        assert all(r.category == "security" for r in security_rules)
    
    def test_exclude_patterns(self, tmp_path):
        """测试排除模式"""
        # 创建测试目录
        src_dir = tmp_path / "src"
        src_dir.mkdir()
        
        test_file = src_dir / "test.py"
        test_file.write_text('password = "secret"\n')
        
        # 创建排除目录
        node_modules = src_dir / "node_modules"
        node_modules.mkdir()
        exclude_file = node_modules / "test.py"
        exclude_file.write_text('password = "secret"\n')
        
        analyzer = CodeAnalyzer(language="python")
        result = analyzer.analyze(src_dir)
        
        # 应该只分析一个文件（排除node_modules）
        assert result.summary.total_files == 1
    
    def test_severity_filter(self, tmp_path):
        """测试严重级别过滤"""
        test_file = tmp_path / "test.py"
        test_file.write_text('password = "secret"\n')
        
        # 只分析严重级别
        analyzer = CodeAnalyzer(language="python", severity="critical")
        result = analyzer.analyze(test_file)
        
        assert all(i.severity == "critical" for i in result.issues)


class TestAnalysisResult:
    """测试分析结果"""
    
    def test_empty_result(self):
        """测试空结果"""
        result = AnalysisResult()
        assert len(result.issues) == 0
        assert result.summary.total_files == 0
    
    def test_result_with_issues(self):
        """测试包含问题的结果"""
        from codereview_cli.analyzer import Issue
        
        result = AnalysisResult()
        result.issues.append(Issue(
            rule_id="PY001",
            rule_name="硬编码密码",
            file_path="/test.py",
            line_number=1,
            column=1,
            severity="critical",
            category="security",
            message="检测到硬编码密码",
            suggestion="使用环境变量",
            code_snippet='password = "secret"'
        ))
        
        assert len(result.issues) == 1
        assert result.issues[0].rule_id == "PY001"
