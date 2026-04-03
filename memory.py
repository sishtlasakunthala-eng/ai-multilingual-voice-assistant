"""Persistent memory for user details, recallable facts, and command usage."""

import json
import re
from datetime import datetime
from pathlib import Path


class MemoryManager:
    """Stores user preferences and personal memories in a JSON file."""

    STOP_WORDS = {
        "a",
        "about",
        "all",
        "am",
        "and",
        "are",
        "be",
        "did",
        "do",
        "for",
        "i",
        "is",
        "it",
        "me",
        "my",
        "of",
        "remember",
        "say",
        "tell",
        "that",
        "the",
        "to",
        "what",
        "you",
    }

    def __init__(self, file_path="data/user_memory.json"):
        self.file_path = Path(file_path)
        self.file_path.parent.mkdir(parents=True, exist_ok=True)
        self.data = self._load_memory()

    def _default_memory(self):
        return {
            "user_name": "Friend",
            "preferred_tone": "friendly",
            "favorite_music_url": "https://music.youtube.com/",
            "command_counts": {},
            "last_command": "",
            "remembered_facts": [],
            "last_memory": "",
        }

    def _load_memory(self):
        """Load memory from disk or create a default file if missing."""
        if not self.file_path.exists():
            data = self._default_memory()
            self._write_memory(data)
            return data

        try:
            with self.file_path.open("r", encoding="utf-8") as file:
                loaded = json.load(file)
        except (json.JSONDecodeError, OSError):
            loaded = self._default_memory()

        defaults = self._default_memory()
        defaults.update(loaded)
        defaults["remembered_facts"] = loaded.get("remembered_facts", [])
        self._ensure_identity_memory(defaults)
        self._write_memory(defaults)
        return defaults

    def _write_memory(self, data):
        """Write the latest memory data to disk."""
        with self.file_path.open("w", encoding="utf-8") as file:
            json.dump(data, file, indent=4, ensure_ascii=False)

    def _normalize_text(self, text):
        cleaned = (text or "").lower().strip()
        cleaned = re.sub(r"[^\w\s\u0C00-\u0C7F]", " ", cleaned)
        cleaned = re.sub(r"\s+", " ", cleaned)
        return cleaned.strip()

    def _ensure_identity_memory(self, data):
        name = data.get("user_name", "Friend").strip() or "Friend"
        facts = data.setdefault("remembered_facts", [])

        for fact in facts:
            if fact.get("key") == "name":
                fact["fact"] = f"Your name is {name}."
                fact["normalized_fact"] = self._normalize_text(fact["fact"])
                return

        facts.insert(
            0,
            {
                "key": "name",
                "category": "identity",
                "fact": f"Your name is {name}.",
                "normalized_fact": self._normalize_text(f"Your name is {name}."),
                "created_at": datetime.now().isoformat(timespec="seconds"),
            },
        )

    def save(self):
        """Public helper to save the in-memory data."""
        self._ensure_identity_memory(self.data)
        self._write_memory(self.data)

    def get_user_name(self):
        return self.data.get("user_name", "Friend")

    def set_user_name(self, name):
        cleaned_name = " ".join((name or "").strip().split())
        self.data["user_name"] = cleaned_name.title() or "Friend"
        self.remember_fact(
            fact=f"Your name is {self.data['user_name']}.",
            key="name",
            category="identity",
        )

    def get_preferred_tone(self):
        return self.data.get("preferred_tone", "friendly")

    def set_preferred_tone(self, tone):
        self.data["preferred_tone"] = tone.strip().lower()
        self.save()

    def track_command(self, command_key):
        """Increase the usage count for a command."""
        counts = self.data.setdefault("command_counts", {})
        counts[command_key] = counts.get(command_key, 0) + 1
        self.data["last_command"] = command_key
        self.save()

    def remember_fact(self, fact, key="", category="general"):
        """Store a user fact and update it when the same key already exists."""
        cleaned_fact = " ".join((fact or "").split())
        cleaned_fact = cleaned_fact.strip(" .")
        if not cleaned_fact:
            return None

        normalized_fact = self._normalize_text(cleaned_fact)
        normalized_key = self._normalize_text(key)
        facts = self.data.setdefault("remembered_facts", [])

        for entry in facts:
            same_key = normalized_key and self._normalize_text(entry.get("key", "")) == normalized_key
            same_fact = entry.get("normalized_fact") == normalized_fact
            if same_key or same_fact:
                entry["fact"] = cleaned_fact.rstrip(".") + "."
                entry["normalized_fact"] = normalized_fact
                entry["category"] = category or entry.get("category", "general")
                entry["created_at"] = datetime.now().isoformat(timespec="seconds")
                self.data["last_memory"] = entry["fact"]
                self.save()
                return entry

        new_entry = {
            "key": key.strip(),
            "category": category or "general",
            "fact": cleaned_fact.rstrip(".") + ".",
            "normalized_fact": normalized_fact,
            "created_at": datetime.now().isoformat(timespec="seconds"),
        }
        facts.append(new_entry)
        self.data["last_memory"] = new_entry["fact"]
        self.save()
        return new_entry

    def get_memories(self):
        return list(self.data.get("remembered_facts", []))

    def get_memory_count(self):
        return len(self.data.get("remembered_facts", []))

    def get_last_memory(self):
        return self.data.get("last_memory", "")

    def describe_memories(self, limit=5):
        memories = [entry["fact"] for entry in self.get_memories() if entry.get("fact")]
        if not memories:
            return "I do not have any saved memories yet."
        return " | ".join(memories[:limit])

    def find_memory(self, query):
        """Return the memory entry that best matches the given question."""
        normalized_query = self._normalize_text(query)
        if not normalized_query:
            return None

        query_tokens = {
            token
            for token in normalized_query.split()
            if token not in self.STOP_WORDS and len(token) > 1
        }
        if not query_tokens:
            return None

        best_match = None
        best_score = 0

        for entry in self.get_memories():
            haystack = " ".join(
                filter(
                    None,
                    [
                        entry.get("normalized_fact", ""),
                        self._normalize_text(entry.get("key", "")),
                        self._normalize_text(entry.get("category", "")),
                    ],
                )
            )
            entry_tokens = {
                token for token in haystack.split() if token not in self.STOP_WORDS and len(token) > 1
            }
            overlap = len(query_tokens & entry_tokens)
            if overlap > best_score:
                best_score = overlap
                best_match = entry

        return best_match if best_score > 0 else None

    def get_frequent_commands(self, top_n=3):
        """Return the most-used commands."""
        counts = self.data.get("command_counts", {})
        return sorted(counts.items(), key=lambda item: item[1], reverse=True)[:top_n]
