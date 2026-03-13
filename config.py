"""配置加载"""
import os
import yaml
from pathlib import Path


class Config:
    def __init__(self, config_path: str = "config.yaml"):
        self.config_path = config_path
        self._data = {}
        self.load()
    
    def load(self):
        """加载配置文件"""
        if not Path(self.config_path).exists():
            self._data = {}
            return
        
        with open(self.config_path, "r", encoding="utf-8") as f:
            self._data = yaml.safe_load(f) or {}
    
    def get(self, key: str, default=None):
        """获取配置项"""
        return self._data.get(key, default)
    
    def __getitem__(self, key):
        return self._data[key]


# 全局配置实例
config = Config()
