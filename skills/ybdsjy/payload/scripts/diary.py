#!/usr/bin/env python3
"""
日记归档脚本
将对话内容追加到日记文件

用法:
    python3 diary.py <日记内容>
    python3 diary.py "[用户]：这个项目用什么数据库好？"
    python3 diary.py --archive [天数]

超时配置:
    默认 10 秒超时，防止无限等待
"""
import sys
import os
import gzip
import shutil
import signal
from datetime import datetime, timedelta
from pathlib import Path

# 超时配置（秒）
DEFAULT_TIMEOUT = 10

# 支持环境变量配置
MEMORY_DIR = Path(os.environ.get("HERMES_MEMORY_DIR", "~/.hermes/memory")).expanduser()
DIARY_DIR = MEMORY_DIR / "diary"
ARCHIVE_DIR = MEMORY_DIR / "archive"


def timeout_handler(signum, frame):
    """超时信号处理"""
    print("[错误] 操作超时，请重试")
    sys.exit(1)


def ensure_diary_dir():
    """确保日记目录存在"""
    DIARY_DIR.mkdir(parents=True, exist_ok=True)
    ARCHIVE_DIR.mkdir(parents=True, exist_ok=True)


def get_diary_path() -> Path:
    """获取今日日记路径"""
    today = datetime.now().strftime("%Y-%m-%d")
    return DIARY_DIR / f"{today}.md"


def get_diary_header(theme: str = "", decision: str = "", unresolved: str = "", mood: str = "") -> str:
    """获取日记文件头

    Args:
        theme: 会话主题
        decision: 关键决策
        unresolved: 未解决问题
        mood: 情感状态
    """
    today = datetime.now().strftime("%Y-%m-%d")
    return f"# {today} 日记\n\n## 会话摘要\n- 主题：{theme}\n- 关键决策：{decision}\n- 未解决问题：{unresolved}\n- 情感状态：{mood}\n\n## 对话记录\n"


def append_to_diary(entry: str):
    """追加内容到今日日记（带超时保护）"""
    # 设置超时
    signal.signal(signal.SIGALRM, timeout_handler)
    signal.alarm(DEFAULT_TIMEOUT)

    try:
        ensure_diary_dir()
        diary_path = get_diary_path()

        if not diary_path.exists():
            diary_path.write_text(get_diary_header(), encoding="utf-8")

        # 追加内容
        with open(diary_path, "a", encoding="utf-8") as f:
            f.write(f"{entry}\n")
    finally:
        signal.alarm(0)  # 取消超时


def list_old_diaries(days: int = 30) -> list:
    """列出需要归档的旧日记"""
    cutoff = datetime.now() - timedelta(days=days)
    old_files = []

    for diary_file in DIARY_DIR.glob("*.md"):
        mtime = datetime.fromtimestamp(diary_file.stat().st_mtime)
        if mtime < cutoff:
            old_files.append(diary_file)

    return old_files


def archive_diary(diary_path: Path) -> bool:
    """归档单个日记文件为 gzip"""
    archive_path = ARCHIVE_DIR / f"{diary_path.stem}.gz"

    with open(diary_path, "rb") as f_in:
        with gzip.open(archive_path, "wb") as f_out:
            shutil.copyfileobj(f_in, f_out)

    diary_path.unlink()  # 删除原文件
    print(f"[归档] {diary_path.name} -> {archive_path.name}")
    return True


def archive_old_diaries(days: int = 30):
    """归档所有旧日记"""
    # 设置超时（归档操作可能较慢，给予更长超时）
    signal.signal(signal.SIGALRM, timeout_handler)
    signal.alarm(DEFAULT_TIMEOUT * 3)

    try:
        old_files = list_old_diaries(days)
        if not old_files:
            print(f"[归档] 没有需要归档的日记（{days}天前）")
            return

        for diary_path in old_files:
            archive_diary(diary_path)
        print(f"[归档] 完成，共归档 {len(old_files)} 个文件")
    finally:
        signal.alarm(0)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        # 默认：归档旧日记
        archive_old_diaries()
    elif sys.argv[1] == "--archive":
        # 手动触发归档
        days = int(sys.argv[2]) if len(sys.argv) > 2 else 30
        archive_old_diaries(days)
    else:
        # 追加日记内容
        entry = sys.argv[1]
        append_to_diary(entry)
        print(f"[日记] 已记录: {entry[:50]}...")
