#!/usr/bin/env python3
"""
永久记忆归档脚本
将重要记忆条目追加到 MEMORY.md

用法:
    python3 archive.py <记忆内容> [分类]
    python3 archive.py "决定用 PostgreSQL 而非 MySQL" "重要决策"

超时配置:
    默认 10 秒超时，防止无限等待
"""
import os
import sys
import re
import signal
from datetime import datetime
from pathlib import Path

# 超时配置（秒）
DEFAULT_TIMEOUT = 10

# MEMORY.md 仅支持四个固定分类，不允许新增
VALID_CATEGORIES = {"用户偏好", "项目", "重要决策", "联系人"}

# 支持环境变量配置
MEMORY_DIR = Path(os.environ.get("HERMES_MEMORY_DIR", "~/.hermes/memory")).expanduser()
MEMORY_PATH = MEMORY_DIR / "MEMORY.md"
MEMORY_TEMPLATE = """# 长期记忆

## 用户偏好

## 项目

## 重要决策

## 联系人
"""


def timeout_handler(signum, frame):
    """超时信号处理"""
    print("[错误] 操作超时，请重试")
    sys.exit(1)


def ensure_memory_dir():
    """确保记忆目录和 MEMORY.md 存在"""
    MEMORY_DIR.mkdir(parents=True, exist_ok=True)
    if not MEMORY_PATH.exists():
        MEMORY_PATH.write_text(MEMORY_TEMPLATE, encoding="utf-8")


def normalize_entry(entry: str) -> str:
    """规范化记忆条目用于去重比较"""
    return re.sub(r"\s+", " ", entry).strip()


def is_duplicate(entry: str) -> bool:
    """检查记忆是否已存在（精确匹配）"""
    if not MEMORY_PATH.exists():
        return False
    content = MEMORY_PATH.read_text(encoding="utf-8")
    normalized = normalize_entry(entry)
    for line in content.split("\n"):
        # 匹配格式: - YYYY-MM-DD：内容 或 - [timestamp] 内容
        match = re.match(r"-\s*(?:\[[\d-]+\]|\d{4}-\d{2}-\d{2}[：:])", line)
        if match:
            existing = line[match.end():].strip()
            if normalize_entry(existing) == normalized:
                return True
    return False


def get_section_pattern(category: str):
    """获取分类对应的正则模式"""
    return re.compile(rf"^##\s*{re.escape(category)}\s*$", re.MULTILINE)


def append_to_section(category: str, entry_text: str) -> bool:
    """追加记忆到指定分类章节"""
    content = MEMORY_PATH.read_text(encoding="utf-8")
    section_pattern = get_section_pattern(category)

    if not section_pattern.search(content):
        return False  # 分类不存在

    lines = content.split("\n")
    for i, line in enumerate(lines):
        if section_pattern.match(line):
            # 找到分类标题，插入到该分类内容之后（下一个 ## 之前或文件末尾）
            insert_pos = i + 1
            while insert_pos < len(lines) and not lines[insert_pos].startswith("## "):
                insert_pos += 1
            lines.insert(insert_pos, entry_text)
            MEMORY_PATH.write_text("\n".join(lines), encoding="utf-8")
            return True
    return False


def append_memory(entry: str, category: str = None):
    """追加记忆到 MEMORY.md（带超时保护）"""
    # 设置超时
    signal.signal(signal.SIGALRM, timeout_handler)
    signal.alarm(DEFAULT_TIMEOUT)

    try:
        ensure_memory_dir()
        timestamp = datetime.now().strftime("%Y-%m-%d")

        # 规范化去重
        normalized = normalize_entry(entry)
        if is_duplicate(entry):
            print(f"[记忆] 已存在，跳过: {entry}")
            return

        # 标准格式: - YYYY-MM-DD：内容
        entry_text = f"- {timestamp}：{entry}"

        # 默认分类
        if not category:
            category = "重要决策"

        # 验证分类合法性（仅限四章节，不允许新增）
        if category not in VALID_CATEGORIES:
            print(f"[记忆] 分类不合法，只允许：{', '.join(sorted(VALID_CATEGORIES))}")
            print(f"[记忆] 记忆未写入，请使用有效分类")
            return

        # 尝试追加到指定分类
        if append_to_section(category, entry_text):
            print(f"[记忆] 已归档到 {category}: {entry}")
        else:
            # 分类不存在，追加到文件末尾
            with open(MEMORY_PATH, "a", encoding="utf-8") as f:
                f.write(f"\n## {category}\n{entry_text}\n")
            print(f"[记忆] 已归档到新分类 {category}: {entry}")
    finally:
        signal.alarm(0)  # 取消超时


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python3 archive.py <记忆内容> [分类]")
        print("示例: python3 archive.py \"决定用 PostgreSQL\" \"重要决策\"")
        sys.exit(1)

    entry = sys.argv[1]
    category = sys.argv[2] if len(sys.argv) > 2 else None
    append_memory(entry, category)
