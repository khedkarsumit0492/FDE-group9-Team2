"""SOP retriever interface - increment 2.3 (TODO).

Every answer must cite document *and* section.
"""

from typing import Protocol

from pydantic import BaseModel


class Citation(BaseModel):
    document: str
    section: str
    text: str
    score: float | None = None


class Retriever(Protocol):
    def retrieve(self, query: str, top_k: int = 5) -> list[Citation]: ...
