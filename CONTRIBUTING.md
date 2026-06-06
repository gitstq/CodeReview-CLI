# 🤝 贡献指南

感谢您对 CodeReview-CLI 项目的关注！我们欢迎所有形式的贡献。

## 如何贡献

### 报告问题

1. 使用 GitHub Issues 报告问题
2. 提供详细的复现步骤
3. 包含相关代码示例
4. 说明您的运行环境

### 提交代码

1. Fork 本仓库
2. 创建您的特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交您的更改 (`git commit -m 'feat: 添加某个特性'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 打开一个 Pull Request

### 代码规范

- 遵循 PEP 8 规范
- 添加适当的注释和文档字符串
- 确保所有测试通过
- 添加新功能的单元测试

### 提交信息规范

我们使用 Angular 提交规范：

- `feat:` 新功能
- `fix:` 修复问题
- `docs:` 文档更新
- `style:` 代码格式调整
- `refactor:` 代码重构
- `test:` 测试相关
- `chore:` 构建过程或辅助工具的变动

## 开发环境设置

```bash
# 克隆仓库
git clone https://github.com/gitstq/CodeReview-CLI.git
cd CodeReview-CLI

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Linux/macOS
# 或 venv\Scripts\activate  # Windows

# 安装依赖
pip install -e ".[dev]"

# 运行测试
pytest

# 代码格式化
black src/ tests/

# 类型检查
mypy src/
```

## 行为准则

- 尊重所有参与者
- 接受建设性批评
- 关注对社区最有利的事情

## 许可证

通过贡献代码，您同意您的贡献将在 MIT 许可证下发布。
