"""Mocked async integration tests for all 7 recall channels, GraphQL batch profiler, and snowball engines."""

from __future__ import annotations

import base64

import httpx
import pytest
import respx

from gh_ref.auth import TokenPool
from gh_ref.channels import run_all_channels
from gh_ref.http_client import AsyncAPIClient
from gh_ref.models import QueryMatrix, RepoRecord, SubtaskSpec
from gh_ref.profiler.graphql_batch import profile_repos_batch
from gh_ref.snowball.author_stars import expand_author_stars
from gh_ref.snowball.curated_lists import expand_curated_user_lists


@pytest.mark.asyncio
async def test_all_seven_channels_mocked() -> None:
    matrix = QueryMatrix(
        goal="Automatic podcast silence cutter",
        direct_queries=["podcast silence cutter"],
        subtasks=[
            SubtaskSpec(
                id="st1",
                name="VAD alignment",
                queries=["voice activity detection ffmpeg"],
                code_fingerprints=["silero-vad faster-whisper"],
                package_queries=["silence-cut"],
            )
        ],
        awesome_queries=["awesome audio"],
        issue_queries=['"alternative to" jumpcutter'],
        community_queries=["auto cut silence video"],
        academic_queries=["speech silence segmentation"],
    )

    awesome_md = base64.b64encode(
        b"- [Unsilence](https://github.com/lagrassa/unsilence) - fast silence remover\n"
    ).decode()

    with respx.mock(assert_all_called=False) as mock:
        mock.get("https://api.github.com/search/repositories").mock(
            return_value=httpx.Response(
                200,
                json={
                    "total_count": 2,
                    "items": [
                        {"full_name": "WyattBlue/auto-editor", "description": "Effort free video editing"},
                        {"full_name": "curated/awesome-audio", "description": "Awesome audio tools"},
                    ],
                },
            )
        )
        mock.get("https://api.github.com/repos/curated/awesome-audio/readme").mock(
            return_value=httpx.Response(200, json={"content": awesome_md})
        )
        mock.get("https://api.github.com/repos/WyattBlue/auto-editor/readme").mock(
            return_value=httpx.Response(404, json={})
        )
        mock.get("https://api.github.com/search/issues").mock(
            return_value=httpx.Response(
                200,
                json={
                    "items": [
                        {
                            "repository_url": "https://api.github.com/repos/carykh/jumpcutter",
                            "comments": 5,
                            "title": "Faster alternative?",
                            "body": "Try https://github.com/dark-horse/silent-trimmer",
                        }
                    ]
                },
            )
        )
        mock.post("https://sourcegraph.com/.api/graphql").mock(
            return_value=httpx.Response(
                200,
                json={
                    "data": {
                        "search": {
                            "results": {
                                "results": [
                                    {
                                        "__typename": "FileMatch",
                                        "repository": {"name": "github.com/sg/zero-readme-cutter"},
                                        "file": {"path": "requirements.txt"},
                                    }
                                ]
                            }
                        }
                    }
                },
            )
        )
        mock.get("https://api.github.com/search/code").mock(
            return_value=httpx.Response(
                200,
                json={
                    "items": [
                        {
                            "repository": {"full_name": "secret/codename-scissor"},
                            "path": "pyproject.toml",
                        }
                    ]
                },
            )
        )
        mock.get("https://registry.npmjs.org/-/v1/search").mock(
            return_value=httpx.Response(
                200,
                json={
                    "objects": [
                        {
                            "package": {
                                "name": "vid-trim",
                                "description": "Silence cut video trimmer",
                                "keywords": ["silence", "cut"],
                                "links": {"repository": "https://github.com/npmorg/vid-trim"},
                            }
                        },
                        {
                            "package": {
                                "name": "redux-thunk",
                                "description": "Thunk middleware for Redux",
                                "keywords": ["redux"],
                                "links": {"repository": "https://github.com/reduxjs/redux-thunk"},
                            }
                        },
                    ]
                },
            )
        )
        mock.get("https://crates.io/api/v1/crates").mock(
            return_value=httpx.Response(
                200,
                json={
                    "crates": [
                        {
                            "name": "rs-cut",
                            "description": "Rust silence cutter",
                            "keywords": ["silence"],
                            "repository": "https://github.com/rustdev/rs-cut",
                        }
                    ]
                },
            )
        )
        mock.get("https://pkg.go.dev/search").mock(
            return_value=httpx.Response(200, text='<a href="/github.com/godev/gocut">gocut</a>')
        )
        mock.get(url__regex=r"https://pypi\.org/pypi/.*/json").mock(
            return_value=httpx.Response(
                200,
                json={
                    "info": {
                        "name": "silero-vad",
                        "summary": "VAD",
                        "project_urls": {"Source": "https://github.com/snakers4/silero-vad"},
                    }
                },
            )
        )
        mock.get("https://hn.algolia.com/api/v1/search").mock(
            return_value=httpx.Response(
                200,
                json={
                    "hits": [
                        {
                            "title": "Show HN: Weirdly named audio cutter",
                            "url": "https://github.com/hnuser/orpheus-cut",
                        }
                    ]
                },
            )
        )
        mock.get("https://export.arxiv.org/api/query").mock(
            return_value=httpx.Response(
                200,
                text="""<?xml version="1.0" encoding="UTF-8"?>
                <feed xmlns="http://www.w3.org/2005/Atom">
                  <entry>
                    <title>Fast Speech Pause Detection</title>
                    <summary>Code at https://github.com/lab/pause-net</summary>
                  </entry>
                </feed>""",
            )
        )
        mock.get("https://api.semanticscholar.org/graph/v1/paper/search").mock(
            return_value=httpx.Response(200, json={"data": []})
        )
        mock.get("https://huggingface.co/api/spaces").mock(return_value=httpx.Response(200, json=[]))
        mock.get("https://huggingface.co/api/papers/search").mock(return_value=httpx.Response(200, json=[]))

        async with AsyncAPIClient(token_pool=TokenPool(tokens=["fake_tok"])) as client:
            hits, stats = await run_all_channels(client, matrix)

    repos = {h.repo_full_name for h in hits}
    assert "WyattBlue/auto-editor" in repos
    assert "lagrassa/unsilence" in repos
    assert "dark-horse/silent-trimmer" in repos
    assert "secret/codename-scissor" in repos
    assert "sg/zero-readme-cutter" in repos
    assert "npmorg/vid-trim" in repos
    assert "reduxjs/redux-thunk" not in repos
    assert "rustdev/rs-cut" in repos
    assert "godev/gocut" in repos
    assert "snakers4/silero-vad" in repos
    assert "hnuser/orpheus-cut" in repos
    assert "lab/pause-net" in repos
    assert all(s["status"] == "ok" for s in stats.values())


@pytest.mark.asyncio
async def test_graphql_batch_profiler_and_snowball_author_stars_and_co_lists() -> None:
    gql_profile_resp = {
        "data": {
            "r0": {
                "nameWithOwner": "secret/codename-scissor",
                "url": "https://github.com/secret/codename-scissor",
                "description": "Minimal audio tool",
                "stargazerCount": 3,
                "forkCount": 0,
                "isArchived": False,
                "isFork": False,
                "parent": None,
                "createdAt": "2024-06-01T00:00:00Z",
                "pushedAt": "2024-07-01T00:00:00Z",
                "diskUsage": 42,
                "defaultBranchRef": {"name": "main"},
                "licenseInfo": None,
                "primaryLanguage": {"name": "Python"},
                "languages": {"edges": [{"size": 8000, "node": {"name": "Python"}}]},
                "repositoryTopics": {"nodes": [{"topic": {"name": "vad"}}]},
                "rootTree": {
                    "entries": [
                        {
                            "name": "src",
                            "type": "tree",
                            "object": {"entries": [{"name": "cutter.py", "type": "blob"}]},
                        },
                        {"name": "pyproject.toml", "type": "blob"},
                    ]
                },
                "pyproject": {"text": 'dependencies = ["faster-whisper", "silero-vad"]'},
                "reqs": None,
                "pkgjson": None,
                "cargo": None,
                "gomod": None,
                "readmeUpper": None,
                "readmeLower": None,
            }
        }
    }

    author_stars_resp = {
        "data": {
            "user": {
                "starredRepositories": {
                    "totalCount": 900,  # > 500 -> triggers inception window filter!
                    "pageInfo": {"hasNextPage": False, "endCursor": None},
                    "edges": [
                        {
                            "starredAt": "2024-05-10T00:00:00Z",  # inside creation window (2024-06-01 - 180d)
                            "node": {"nameWithOwner": "competitor/pre-research-gem", "description": "Peer"},
                        },
                        {
                            "starredAt": "2020-01-01T00:00:00Z",  # way outside window -> skipped
                            "node": {"nameWithOwner": "old/unrelated-repo", "description": "Old"},
                        },
                    ],
                }
            }
        }
    }

    co_list_resp = {
        "data": {
            "u0": {
                "login": "curator1",
                "lists": {
                    "nodes": [
                        {
                            "name": "audio-gems",
                            "slug": "audio-gems",
                            "items": {
                                "nodes": [
                                    {"nameWithOwner": "secret/codename-scissor", "description": "Seed 1"},
                                    {"nameWithOwner": "peer/seed-two", "description": "Seed 2"},
                                    {"nameWithOwner": "curator-pick/hidden-gold", "description": "Gold"},
                                ]
                            },
                        }
                    ]
                },
            }
        }
    }

    with respx.mock(assert_all_called=False) as mock:
        mock.get(url__regex=r"https://api\.github\.com/repos/.*/contributors").mock(
            return_value=httpx.Response(200, json=[{"login": "curator1", "type": "User"}])
        )
        mock.get(url__regex=r"https://api\.github\.com/repos/.*/forks").mock(
            return_value=httpx.Response(200, json=[])
        )
        route = mock.post("https://api.github.com/graphql")
        route.side_effect = [
            httpx.Response(200, json=gql_profile_resp),
            httpx.Response(200, json=author_stars_resp),
            httpx.Response(200, json=co_list_resp),
        ]

        async with AsyncAPIClient(token_pool=TokenPool(tokens=["fake_tok"])) as client:
            recs = await profile_repos_batch(client, ["secret/codename-scissor"])
            assert len(recs) == 1
            rec = recs[0]
            assert rec.junk_status == "ok"
            assert "faster-whisper" in rec.manifest_deps
            assert any("无README" in b for b in rec.risk_badges)
            assert any("无开源协议" in b for b in rec.risk_badges)

            star_hits = await expand_author_stars(client, rec, exhaustive=False)
            assert [h.repo_full_name for h in star_hits] == ["competitor/pre-research-gem"]

            list_hits = await expand_curated_user_lists(
                client, [rec, RepoRecord(repo_full_name="peer/seed-two")], exhaustive=False
            )
            assert len(list_hits) == 1
            assert list_hits[0].repo_full_name == "curator-pick/hidden-gold"
            assert list_hits[0].channel == "snowball_co_list"
