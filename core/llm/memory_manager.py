import json
from pathlib import Path
from threading import Lock
from typing import List, Dict, Optional


class MemoryManager:
    """简单的会话记忆管理器，支持短期（内存）和长存（磁盘）存储。

    设计理念：
    1. 每个 session_id 对应一条会话历史，存储为 OpenAI-style messages 列表。
    2. 短期内存保存在进程内的字典中，适合快速访问。
    3. 长期记忆会落盘（data/memory/{session_id}.json），在 pipeline 初始化时自动加载。
    4. 提供重置接口以便测试或用户操作。
    """

    _instance = None
    _lock = Lock()

    def __new__(cls):
        # 单例模式，确保全局记忆集中管理
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super(MemoryManager, cls).__new__(cls)
                    cls._instance._mem = {}
                    cls._instance._storage_dir = Path(__file__).resolve().parent.parent / "data" / "memory"
                    cls._instance._storage_dir.mkdir(exist_ok=True, parents=True)
        return cls._instance

    def load(self, session_id: str) -> List[Dict[str, str]]:
        """从磁盘加载会话历史，如果存在则返回列表，否则返回空列表。"""
        if session_id in self._mem:
            return self._mem[session_id]

        filepath = self._storage_dir / f"{session_id}.json"
        if filepath.exists():
            try:
                with open(filepath, "r", encoding="utf-8") as f:
                    messages = json.load(f)
                self._mem[session_id] = messages
                return messages
            except Exception:
                # 读取失败则返回空并忽略
                pass
        self._mem[session_id] = []
        return []

    def save(self, session_id: str) -> None:
        """将内存中的会话历史持久化到磁盘。"""
        messages = self._mem.get(session_id, [])
        filepath = self._storage_dir / f"{session_id}.json"
        try:
            with open(filepath, "w", encoding="utf-8") as f:
                json.dump(messages, f, ensure_ascii=False, indent=2)
        except Exception:
            # 如果保存失败则忽略，不影响主流程
            pass

    def append(self, session_id: str, role: str, content: str) -> None:
        """往指定会话添加一条消息。"""
        if session_id not in self._mem:
            self.load(session_id)
        self._mem[session_id].append({"role": role, "content": content})

    def get(self, session_id: str) -> List[Dict[str, str]]:
        """获取指定会话的全部历史。"""
        return self._mem.get(session_id, [])

    def reset(self, session_id: str) -> None:
        """删除某个会话的记忆（内存和磁盘）。"""
        self._mem.pop(session_id, None)
        filepath = self._storage_dir / f"{session_id}.json"
        if filepath.exists():
            try:
                filepath.unlink()
            except Exception:
                pass
