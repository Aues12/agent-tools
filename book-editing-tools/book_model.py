"""Represent manuscript articles and caller-authored plans during validation.

Public tool requests and results remain JSON-compatible dictionaries.
"""

from __future__ import annotations

from dataclasses import dataclass


ArticleReference = int | str


@dataclass(frozen=True)
class Article:
    """An inventory article's source ordinal, title, and date metadata."""

    ordinal: int
    title: str
    date: str | None
    date_status: str | None

    @classmethod
    def from_inventory(cls, item: dict) -> Article:
        """Extract the identity and date fields used in plan validation."""
        return cls(item["ordinal"], item["title"], item["date"], item["date_status"])

    def as_dict(self) -> dict:
        """Serialize the article fields included in a resolved plan."""
        return {
            "ordinal": self.ordinal,
            "title": self.title,
            "date": self.date,
            "date_status": self.date_status,
        }


@dataclass(frozen=True)
class Part:
    """A titled book division with article references in the requested order."""

    title: str
    references: tuple[ArticleReference, ...]


@dataclass(frozen=True)
class BookPlan:
    """A requested article order, optionally organized into titled parts."""

    parts: tuple[Part, ...] | None = None
    articles: tuple[ArticleReference, ...] | None = None

    @classmethod
    def from_request(
        cls,
        *,
        parts: list[dict] | None = None,
        articles: list[ArticleReference] | None = None,
    ) -> BookPlan:
        """Parse one non-empty layout for later reference resolution.

        Args:
            parts: Ordered mappings with a non-blank `title` and a non-empty
                `articles` list for each part.
            articles: Ordered article references for a flat plan.

        Raises:
            ValueError: Both or neither layout is provided, or the selected
                layout has an invalid shape.
        """
        if (parts is None) == (articles is None):
            raise ValueError("Provide exactly one of parts or articles")
        if articles is not None:
            if not isinstance(articles, list) or not articles:
                raise ValueError("articles must be a non-empty list")
            return cls(articles=tuple(articles))
        if not isinstance(parts, list) or not parts:
            raise ValueError("parts must be a non-empty list")
        parsed = []
        for index, part in enumerate(parts, 1):
            if (
                not isinstance(part, dict)
                or not isinstance(part.get("title"), str)
                or not part["title"].strip()
            ):
                raise ValueError(f"part {index} requires a non-empty title")
            refs = part.get("articles")
            if not isinstance(refs, list) or not refs:
                raise ValueError(f"part {index} requires a non-empty articles list")
            parsed.append(Part(part["title"].strip(), tuple(refs)))
        return cls(parts=tuple(parsed))

    @property
    def layout(self) -> str:
        """Return the result layout label, `parts` or `flat`."""
        return "parts" if self.parts is not None else "flat"

    def groups(self) -> tuple[Part, ...]:
        """Return ordered parts, using a single untitled group for a flat plan."""
        if self.parts is not None:
            return self.parts
        return (Part("", self.articles or ()),)
