"""Terminology Harvester (unfamiliar jargon/topic/dep discovery) & Convergence Logic."""

from __future__ import annotations

import re
from collections import Counter

from gh_ref.models import QueryMatrix, RepoRecord, TermHarvestReport

GENERIC_TOPICS = {
    "python", "python3", "rust", "golang", "go", "typescript", "javascript", "nodejs",
    "cpp", "c", "java", "cli", "tool", "tools", "library", "framework", "app",
    "open-source", "opensource", "mit", "docker", "linux", "macos", "windows",
    "cross-platform", "ai", "ml", "llm", "machine-learning", "deep-learning",
    "automation", "utility", "awesome", "awesome-list", "hacktoberfest",
}

ENGLISH_STOPWORDS = {
    "the", "and", "for", "with", "that", "this", "from", "your", "you", "are",
    "was", "were", "have", "has", "had", "not", "but", "all", "any", "can",
    "will", "one", "two", "use", "using", "used", "into", "out", "over",
    "more", "most", "free", "fast", "simple", "easy", "open", "source",
    "local", "based", "built", "powered", "support", "supports", "files",
    "file", "code", "project", "application", "software", "system", "data",
    "make", "made", "just", "like", "also", "other", "new", "modern",
}

GENERIC_DEPS = {
    "pytest", "black", "ruff", "mypy", "flake8", "isort", "setuptools", "wheel",
    "typing-extensions", "requests", "urllib3", "certifi", "pydantic", "click",
    "typer", "rich", "tqdm", "pyyaml", "python-dotenv", "httpx", "aiohttp",
    "numpy", "scipy", "pandas", "react", "react-dom", "typescript", "vite",
    "eslint", "prettier", "tailwindcss", "axios", "lodash", "zod", "serde",
    "serde_json", "tokio", "anyhow", "thiserror", "clap", "log", "tracing",
}

_TOKEN_RE = re.compile(r"[a-zA-Z][a-zA-Z0-9_-]{2,28}")


def _extract_known_vocab(matrix: QueryMatrix | None) -> set[str]:
    if matrix is None:
        return set()
    blobs: list[str] = [matrix.goal]
    blobs.extend(matrix.direct_queries)
    blobs.extend(matrix.cross_domain_queries)
    blobs.extend(matrix.code_fingerprints)
    blobs.extend(matrix.package_queries)
    blobs.extend(matrix.awesome_queries)
    blobs.extend(matrix.community_queries)
    blobs.extend(matrix.academic_queries)
    for st in matrix.subtasks:
        blobs.append(st.name)
        blobs.append(st.description)
        blobs.extend(st.queries)
        blobs.extend(st.cross_domain_queries)
        blobs.extend(st.code_fingerprints)
        blobs.extend(st.package_queries)
    vocab: set[str] = set()
    for b in blobs:
        for tok in _TOKEN_RE.findall(b.lower()):
            vocab.add(tok)
            vocab.add(tok.replace("-", ""))
            vocab.add(tok.replace("_", ""))
    return vocab


def harvest_unfamiliar_terms(
    valuable_repos: list[RepoRecord],
    matrix: QueryMatrix | None = None,
    top_k: int = 15,
) -> TermHarvestReport:
    """Mine high-frequency unfamiliar Topics, Dependencies, and technical terms from hit repos.

    Feeds Round N+1 supplementary recall so domain jargon unknown to the user initially
    (e.g. 'durable-execution', 'silero-vad') is automatically discovered and searched.
    """
    known = _extract_known_vocab(matrix)
    topic_counts: Counter[str] = Counter()
    dep_counts: Counter[str] = Counter()
    kw_counts: Counter[str] = Counter()

    def _is_novel(term: str, generic_set: set[str]) -> bool:
        tl = term.lower().strip()
        if len(tl) < 3 or tl in generic_set or tl in known:
            return False
        if tl.replace("-", "") in known or tl.replace("_", "") in known:
            return False
        return True

    for repo in valuable_repos:
        for t in set(repo.topics):
            if _is_novel(t, GENERIC_TOPICS):
                topic_counts[t.lower()] += 1
        for d in set(repo.manifest_deps):
            if _is_novel(d, GENERIC_DEPS):
                dep_counts[d.lower()] += 1
        desc_tokens = set(_TOKEN_RE.findall((repo.description or "").lower()))
        for tok in desc_tokens:
            if _is_novel(tok, GENERIC_TOPICS | GENERIC_DEPS | ENGLISH_STOPWORDS):
                kw_counts[tok] += 1

    min_freq = 2 if len(valuable_repos) >= 4 else 1
    return TermHarvestReport(
        new_topics=[(k, v) for k, v in topic_counts.most_common(top_k) if v >= min_freq],
        new_deps=[(k, v) for k, v in dep_counts.most_common(top_k) if v >= min_freq],
        new_keywords=[(k, v) for k, v in kw_counts.most_common(top_k) if v >= min_freq],
    )
