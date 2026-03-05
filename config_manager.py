#!/usr/bin/env python3
"""
配置文件管理模块
支持从 config.json 读取应用配置
"""

import json
from pathlib import Path


def load_config(config_path=None):
    """
    加载配置文件

    优先级:
    1. 传入的配置文件路径
    2. 当前目录的 config.json
    3. 用户主目录的 .wechatrss/config.json

    Returns:
        dict: 配置字典
    """
    config_paths = []

    # 如果指定了配置文件路径
    if config_path:
        config_paths.append(Path(config_path))

    # 当前目录的 config.json
    config_paths.append(Path.cwd() / "config.json")

    # 用户主目录的配置
    home_config = Path.home() / ".wechatrss" / "config.json"
    config_paths.append(home_config)

    # 尝试加载第一个存在的配置文件
    for path in config_paths:
        if path.exists():
            try:
                with open(path, "r", encoding="utf-8") as f:
                    config = json.load(f)
                print(f"已加载配置文件: {path}")
                return config
            except Exception as e:
                print(f"读取配置文件失败 {path}: {e}")
                continue

    # 返回默认配置
    return get_default_config()


def get_default_config():
    """获取默认配置"""
    return {
        "output_dir": "articles",
        "default_format": "md",
        "rate_limit": {"min_delay": 1, "max_delay": 3},
    }


def save_config(config, config_path=None):
    """
    保存配置到文件

    Args:
        config: 配置字典
        config_path: 配置文件路径，默认为当前目录的 config.json
    """
    if config_path is None:
        config_path = Path.cwd() / "config.json"

    path = Path(config_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    with open(path, "w", encoding="utf-8") as f:
        json.dump(config, f, ensure_ascii=False, indent=2)

    print(f"配置已保存到: {path}")


if __name__ == "__main__":
    # 测试配置加载
    config = load_config()
    print("当前配置:")
    print(json.dumps(config, ensure_ascii=False, indent=2))
