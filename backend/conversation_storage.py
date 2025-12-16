"""
Conversation history storage module
Provides persistent storage for conversation history
"""
import json
import os
import time
from typing import Dict, List, Optional
from pathlib import Path


class ConversationStorage:
    """
    Handles persistent storage of conversation history
    """
    def __init__(self, storage_dir: str = "storage"):
        self.storage_dir = Path(storage_dir)
        self.storage_dir.mkdir(exist_ok=True)
        self.conversations_file = self.storage_dir / "conversations.json"

        # Load existing conversations from file
        self.conversations = self._load_conversations()

    def _load_conversations(self) -> Dict:
        """Load conversations from storage file"""
        if self.conversations_file.exists():
            try:
                with open(self.conversations_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except (json.JSONDecodeError, FileNotFoundError):
                return {}
        return {}

    def _save_conversations(self):
        """Save conversations to storage file"""
        with open(self.conversations_file, 'w', encoding='utf-8') as f:
            json.dump(self.conversations, f, ensure_ascii=False, indent=2)

    def create_conversation(self, session_id: str):
        """Create a new conversation session"""
        self.conversations[session_id] = {
            "history": [],
            "created_at": time.time(),
            "updated_at": time.time()
        }
        self._save_conversations()

    def add_message(self, session_id: str, role: str, content: str, citations: list = None):
        """Add a message to the conversation history"""
        if session_id not in self.conversations:
            self.create_conversation(session_id)

        message = {
            "role": role,  # 'user' or 'assistant'
            "content": content,
            "timestamp": time.time(),
            "citations": citations or []
        }

        self.conversations[session_id]["history"].append(message)
        self.conversations[session_id]["updated_at"] = time.time()

        # Keep only the most recent messages to avoid storage issues
        max_history = 50  # Increased limit for persistence
        if len(self.conversations[session_id]["history"]) > max_history:
            self.conversations[session_id]["history"] = self.conversations[session_id]["history"][-max_history:]

        self._save_conversations()

    def get_conversation(self, session_id: str) -> Dict:
        """Get a conversation by session ID"""
        return self.conversations.get(session_id, {"history": [], "created_at": None, "updated_at": None})

    def get_all_conversations(self) -> Dict:
        """Get all conversations"""
        return self.conversations

    def update_conversation(self, session_id: str, history: List[Dict]):
        """Update a conversation's history"""
        if session_id in self.conversations:
            self.conversations[session_id]["history"] = history
            self.conversations[session_id]["updated_at"] = time.time()
            self._save_conversations()

    def delete_conversation(self, session_id: str):
        """Delete a conversation"""
        if session_id in self.conversations:
            del self.conversations[session_id]
            self._save_conversations()

    def clear_all_conversations(self):
        """Clear all conversations"""
        self.conversations = {}
        self._save_conversations()

    def cleanup_old_conversations(self, max_age_hours: int = 24):
        """Remove conversations older than max_age_hours"""
        current_time = time.time()
        expired_sessions = []

        for session_id, data in self.conversations.items():
            if "updated_at" in data:
                age_hours = (current_time - data["updated_at"]) / 3600
                if age_hours > max_age_hours:
                    expired_sessions.append(session_id)

        for session_id in expired_sessions:
            del self.conversations[session_id]

        if expired_sessions:
            self._save_conversations()

        return expired_sessions


# Global instance
conversation_storage = ConversationStorage()