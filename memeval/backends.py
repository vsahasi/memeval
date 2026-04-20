"""Three memory backends: Mem0, naive RAG (ChromaDB), and long-context."""

import uuid
import chromadb
from openai import OpenAI
from mem0 import Memory


class Mem0Backend:
    """Mem0's open-source memory layer with default config."""

    def __init__(self):
        self.memory = Memory()
        self.openai = OpenAI()
        self.name = "Mem0"

    def add_turns(self, turns: list[dict], user_id: str):
        self.memory.add(turns, user_id=user_id)

    def query(self, question: str, user_id: str) -> str:
        # Mem0 API varies across versions — try both calling conventions
        try:
            results = self.memory.search(question, user_id=user_id, limit=5)
        except (TypeError, ValueError):
            results = self.memory.search(
                question, filters={"user_id": user_id}, top_k=5
            )
        # Handle both possible return formats:
        # - dict with "results" key: {"results": [{"memory": ...}, ...]}
        # - list directly: [{"memory": ...}, ...]
        if isinstance(results, dict):
            memories_list = results.get("results", [])
        elif isinstance(results, list):
            memories_list = results
        else:
            memories_list = []

        if not memories_list:
            return "No relevant memories found."

        # Extract memory text, handling both "memory" key and fallbacks
        memory_texts = []
        for r in memories_list:
            if isinstance(r, dict):
                text = r.get("memory") or r.get("text") or r.get("content") or str(r)
            else:
                text = str(r)
            memory_texts.append(f"- {text}")
        memories = "\n".join(memory_texts)

        resp = self.openai.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "system",
                    "content": (
                        f"Answer the user's question using ONLY these memories:\n{memories}\n\n"
                        "If memories conflict, note the contradiction."
                    ),
                },
                {"role": "user", "content": question},
            ],
        )
        return resp.choices[0].message.content

    def reset(self, user_id: str):
        self.memory.delete_all(user_id=user_id)


class NaiveRAGBackend:
    """Naive RAG: embed each turn with OpenAI, store in ChromaDB, retrieve top-k."""

    def __init__(self):
        self.client = chromadb.Client()
        self.openai = OpenAI()
        self.name = "Naive RAG"
        self._collection = None

    def _get_collection(self, user_id: str):
        name = f"user_{user_id.replace('-', '_')[:50]}"
        self._collection = self.client.get_or_create_collection(name)
        return self._collection

    def add_turns(self, turns: list[dict], user_id: str):
        col = self._get_collection(user_id)
        for i, turn in enumerate(turns):
            col.add(
                documents=[f"{turn['role']}: {turn['content']}"],
                ids=[f"turn_{i}_{uuid.uuid4().hex[:8]}"],
            )

    def query(self, question: str, user_id: str) -> str:
        col = self._get_collection(user_id)
        results = col.query(query_texts=[question], n_results=5)
        if not results["documents"][0]:
            return "No relevant memories found."
        context = "\n".join(results["documents"][0])
        resp = self.openai.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "system",
                    "content": (
                        f"Answer the user's question using ONLY this retrieved context:\n{context}\n\n"
                        "If context contains conflicts, note them."
                    ),
                },
                {"role": "user", "content": question},
            ],
        )
        return resp.choices[0].message.content

    def reset(self, user_id: str):
        name = f"user_{user_id.replace('-', '_')[:50]}"
        try:
            self.client.delete_collection(name)
        except Exception:
            pass


class LongContextBackend:
    """Baseline: stuff entire conversation into GPT-4o-mini context window."""

    def __init__(self):
        self.openai = OpenAI()
        self.name = "Long Context"
        self._turns: dict[str, list[dict]] = {}

    def add_turns(self, turns: list[dict], user_id: str):
        self._turns.setdefault(user_id, []).extend(turns)

    def query(self, question: str, user_id: str) -> str:
        turns = self._turns.get(user_id, [])
        if not turns:
            return "No conversation history found."
        conversation = "\n".join(
            f"{t['role']}: {t['content']}" for t in turns
        )
        resp = self.openai.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "system",
                    "content": (
                        f"You are an assistant with the following conversation history:\n{conversation}\n\n"
                        "Answer the user's question based on this history. "
                        "If the history contains conflicting information, note the contradiction."
                    ),
                },
                {"role": "user", "content": question},
            ],
        )
        return resp.choices[0].message.content

    def reset(self, user_id: str):
        self._turns.pop(user_id, None)


ALL_BACKENDS = [Mem0Backend, NaiveRAGBackend, LongContextBackend]
