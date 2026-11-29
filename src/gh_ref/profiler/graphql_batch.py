"""Batch GitHub GraphQL v4 Repository Profiler (25 repos per single GraphQL request)."""

from __future__ import annotations

import asyncio
from typing import Any

from gh_ref.http_client import AsyncAPIClient
from gh_ref.models import RepoRecord, utcnow_iso
from gh_ref.profiler.junk_gate import apply_junk_gate_and_badges, is_code_filename
from gh_ref.workspace import parse_manifest_dependencies

_REPO_FRAGMENT = """
fragment RepoProfile on Repository {
  nameWithOwner
  url
  description
  stargazerCount
  forkCount
  isArchived
  isFork
  parent { nameWithOwner }
  createdAt
  pushedAt
  diskUsage
  defaultBranchRef { name }
  licenseInfo { spdxId }
  primaryLanguage { name }
  languages(first: 6, orderBy: {field: SIZE, direction: DESC}) {
    edges {
      size
      node { name }
    }
  }
  repositoryTopics(first: 12) {
    nodes {
      topic { name }
    }
  }
  rootTree: object(expression: "HEAD:") {
    ... on Tree {
      entries {
        name
        type
        object {
          ... on Tree {
            entries {
              name
              type
            }
          }
        }
      }
    }
  }
  pyproject: object(expression: "HEAD:pyproject.toml") { ... on Blob { text } }
  reqs: object(expression: "HEAD:requirements.txt") { ... on Blob { text } }
  pkgjson: object(expression: "HEAD:package.json") { ... on Blob { text } }
  cargo: object(expression: "HEAD:Cargo.toml") { ... on Blob { text } }
  gomod: object(expression: "HEAD:go.mod") { ... on Blob { text } }
  readmeUpper: object(expression: "HEAD:README.md") { ... on Blob { byteSize text } }
  readmeLower: object(expression: "HEAD:readme.md") { ... on Blob { byteSize text } }
}
"""


def _build_batch_query(batch: list[str]) -> str:
    fields: list[str] = []
    for idx, full_name in enumerate(batch):
        owner, name = full_name.split("/", 1)
        owner_esc = owner.replace('"', '\\"')
        name_esc = name.replace('"', '\\"')
        fields.append(
            f'  r{idx}: repository(owner: "{owner_esc}", name: "{name_esc}") {{ ...RepoProfile }}'
        )
    return "query BatchProfile {\n" + "\n".join(fields) + "\n}\n" + _REPO_FRAGMENT


def _parse_graphql_node(node: dict[str, Any]) -> RepoRecord:
    full_name = node["nameWithOwner"]
    owner, name = full_name.split("/", 1)

    languages: dict[str, int] = {}
    for edge in (node.get("languages") or {}).get("edges") or []:
        lang_name = ((edge or {}).get("node") or {}).get("name")
        if lang_name:
            languages[lang_name] = int(edge.get("size") or 0)

    topics = [
        t["topic"]["name"]
        for t in ((node.get("repositoryTopics") or {}).get("nodes") or [])
        if t and t.get("topic") and t["topic"].get("name")
    ]

    # Parse 2-level root tree & count code files
    root_entries: list[str] = []
    code_file_count = 0
    tree_entries = (node.get("rootTree") or {}).get("entries") or []
    for entry in tree_entries:
        ename = entry.get("name", "")
        etype = entry.get("type", "")
        if etype == "tree":
            sub_entries = (entry.get("object") or {}).get("entries") or []
            sub_names = [s.get("name", "") for s in sub_entries[:5]]
            for s in sub_entries:
                if s.get("type") == "blob" and is_code_filename(s.get("name", "")):
                    code_file_count += 1
            if sub_names:
                root_entries.append(f"{ename}/{{{','.join(sub_names)}}}")
            else:
                root_entries.append(f"{ename}/")
        else:
            root_entries.append(ename)
            if is_code_filename(ename):
                code_file_count += 1

    # Parse manifest dependencies
    manifest_deps: list[str] = []
    manifest_map = [
        ("pyproject.toml", node.get("pyproject")),
        ("requirements.txt", node.get("reqs")),
        ("package.json", node.get("pkgjson")),
        ("Cargo.toml", node.get("cargo")),
        ("go.mod", node.get("gomod")),
    ]
    seen_dep: set[str] = set()
    for fname, blob in manifest_map:
        if isinstance(blob, dict) and blob.get("text"):
            for dep in parse_manifest_dependencies(fname, blob["text"]):
                if dep.lower() not in seen_dep:
                    seen_dep.add(dep.lower())
                    manifest_deps.append(dep)

    readme_blob = node.get("readmeUpper") or node.get("readmeLower") or {}
    readme_text = readme_blob.get("text") or "" if isinstance(readme_blob, dict) else ""
    readme_len = int(readme_blob.get("byteSize") or len(readme_text)) if isinstance(readme_blob, dict) else 0

    record = RepoRecord(
        repo_full_name=full_name,
        html_url=node.get("url") or f"https://github.com/{full_name}",
        owner=owner,
        name=name,
        description=(node.get("description") or "").strip(),
        stars=int(node.get("stargazerCount") or 0),
        forks=int(node.get("forkCount") or 0),
        archived=bool(node.get("isArchived")),
        is_fork=bool(node.get("isFork")),
        parent_full_name=(node.get("parent") or {}).get("nameWithOwner"),
        default_branch=(node.get("defaultBranchRef") or {}).get("name") or "main",
        created_at=node.get("createdAt"),
        pushed_at=node.get("pushedAt"),
        license_spdx=(node.get("licenseInfo") or {}).get("spdxId"),
        primary_lang=(node.get("primaryLanguage") or {}).get("name"),
        languages=languages,
        topics=topics,
        manifest_deps=manifest_deps[:60],
        root_entries=root_entries[:25],
        code_file_count=code_file_count,
        total_size_kb=int(node.get("diskUsage") or 0),
        readme_length=readme_len,
        readme_excerpt=readme_text[:2000],
        fetched_at=utcnow_iso(),
    )
    return apply_junk_gate_and_badges(record)


async def _fallback_rest_profile(client: AsyncAPIClient, full_name: str) -> RepoRecord | None:
    status, data, _ = await client.github_get(f"/repos/{full_name}", bucket="core")
    if status != 200 or not isinstance(data, dict):
        return None
    owner, name = full_name.split("/", 1)
    lic = (data.get("license") or {}).get("spdx_id")
    lang = data.get("language")
    rec = RepoRecord(
        repo_full_name=data.get("full_name") or full_name,
        html_url=data.get("html_url") or f"https://github.com/{full_name}",
        owner=owner,
        name=name,
        description=(data.get("description") or "").strip(),
        stars=int(data.get("stargazers_count") or 0),
        forks=int(data.get("forks_count") or 0),
        archived=bool(data.get("archived")),
        is_fork=bool(data.get("fork")),
        parent_full_name=(data.get("parent") or {}).get("full_name"),
        default_branch=data.get("default_branch") or "main",
        created_at=data.get("created_at"),
        pushed_at=data.get("pushed_at"),
        license_spdx=lic,
        primary_lang=lang,
        languages={lang: 1} if lang else {},
        topics=list(data.get("topics") or []),
        total_size_kb=int(data.get("size") or 0),
        fetched_at=utcnow_iso(),
    )
    return apply_junk_gate_and_badges(rec)


async def profile_repos_batch(
    client: AsyncAPIClient,
    repo_names: list[str],
    batch_size: int = 10,
) -> list[RepoRecord]:
    """Batch-profile GitHub repositories via GraphQL (with recursive split + REST fallback)."""
    unique_names: list[str] = []
    seen: set[str] = set()
    for r in repo_names:
        if "/" in r and r.lower() not in seen:
            seen.add(r.lower())
            unique_names.append(r)

    if not unique_names:
        return []

    if not client.token_pool.has_tokens:
        res = await asyncio.gather(
            *[_fallback_rest_profile(client, r) for r in unique_names[:40]],
            return_exceptions=True,
        )
        return [r for r in res if isinstance(r, RepoRecord)]

    batches = [unique_names[i : i + batch_size] for i in range(0, len(unique_names), batch_size)]

    async def _run_batch(batch: list[str]) -> list[RepoRecord]:
        gql = _build_batch_query(batch)
        status, payload = await client.github_graphql(gql)
        if status != 200 or not isinstance(payload, dict) or not payload.get("data"):
            if len(batch) > 1:
                mid = len(batch) // 2
                left = await _run_batch(batch[:mid])
                right = await _run_batch(batch[mid:])
                return left + right
            # Single-repo GraphQL failure: fall back to REST API so nothing stays unprofiled
            rest_rec = await _fallback_rest_profile(client, batch[0])
            if rest_rec is not None:
                return [rest_rec]
            return [
                RepoRecord(
                    repo_full_name=batch[0],
                    junk_status="unavailable",
                    junk_reason="Repository deleted, private, or failed metadata fetch",
                    fetched_at=utcnow_iso(),
                )
            ]

        records: list[RepoRecord] = []
        data_map = payload.get("data") or {}
        for idx, orig_name in enumerate(batch):
            node = data_map.get(f"r{idx}")
            if isinstance(node, dict) and node.get("nameWithOwner"):
                rec = _parse_graphql_node(node)
                records.append(rec)
                # If repo was transferred/renamed (e.g. VikParuchuri/marker -> datalab-to/marker),
                # also cache an alias row under orig_name so hit lookups resolve cleanly.
                if rec.repo_full_name.lower() != orig_name.lower():
                    alias = rec.model_copy(update={"repo_full_name": orig_name})
                    records.append(alias)
            else:
                records.append(
                    RepoRecord(
                        repo_full_name=orig_name,
                        junk_status="unavailable",
                        junk_reason="Repository deleted, private, or renamed",
                        fetched_at=utcnow_iso(),
                    )
                )
        return records

    results = await asyncio.gather(*[_run_batch(b) for b in batches], return_exceptions=True)
    out: list[RepoRecord] = []
    for res in results:
        if isinstance(res, list):
            out.extend(res)
    return out
