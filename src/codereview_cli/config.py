"""
配置管理模块
"""

from pathlib import Path
from typing import Optional, Dict, Any
import yaml


class Config:
    """配置管理器"""
    
    def __init__(self, config_path: Optional[str] = None):
        self.config_path = Path(config_path) if config_path else None
        self.config = self._load_config()
    
    def _load_config(self) -> Dict[str, Any]:
        """加载配置文件"""
        if self.config_path and self.config_path.exists():
            try:
                with open(self.config_path, "r", encoding="utf-8") as f:
                    return yaml.safe_load(f) or {}
            except Exception:
                pass
        
        # 查找默认配置文件
        default_paths = [
            Path(".codereview.yml"),
            Path(".codereview.yaml"),
            Path("pyproject.toml"),
        ]
        
        for path in default_paths:
            if path.exists():
                try:
                    if path.suffix in [".yml", ".yaml"]:
                        with open(path, "r", encoding="utf-8") as f:
                            return yaml.safe_load(f) or {}
                except Exception:
                    continue
        
        return {}
    
    def get(self, key: str, default: Any = None) -> Any:
        """获取配置项"""
        keys = key.split(".")
        value = self.config
        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
                if value is None:
                    return default
            else:
                return default
        return value
    
    def get_exclude_patterns(self) -> list:
        """获取排除模式"""
        return self.get("exclude", [])
    
    def get_rules(self, language: str) -> list:
        """获取特定语言的规则配置"""
        return self.get(f"rules.{language}", [])
    
    def get_output_format(self) -> str:
        """获取输出格式"""
        return self.get("output.format", "terminal")
    
    def get_max_file_size(self) -> int:
        """获取最大文件大小"""
        return self.get("performance.max_file_size", 1048576)
    
    def get_max_files(self) -> int:
        """获取最大文件数"""
        return self.get("performance.max_files", 1000)
