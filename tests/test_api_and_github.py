"""API, GitHub-client and analyzer edge-case tests (T08-T15).

The GitHub client is tested against httpx.MockTransport, so no real network
request is made and the tests run offline.
"""
from unittest.mock import patch

import httpx
import pytest

import src.github_client as gh
from src.analyzer import analyze_python_code
from src.github_client import fetch_python_files_from_github, parse_github_url


def _fake_github(monkeypatch, handler):
    """Make github_client use an in-memory transport that answers with `handler`."""
    real_client = httpx.Client

    def client_factory(*args, **kwargs):
        return real_client(*args, transport=httpx.MockTransport(handler), **kwargs)

    monkeypatch.setattr(gh.httpx, "Client", client_factory)


# --- T08: GitHub client error handling -------------------------------------

@pytest.mark.parametrize(
    "status, expected_error",
    [(404, LookupError), (403, PermissionError)],
)
def test_t08a_github_client_maps_http_errors(monkeypatch, status, expected_error):
    _fake_github(monkeypatch, lambda request: httpx.Response(status))
    with pytest.raises(expected_error):
        fetch_python_files_from_github("https://github.com/octocat/Hello-World")


def test_t08b_github_client_maps_network_failure(monkeypatch):
    def handler(request):
        raise httpx.ConnectError("connection refused", request=request)

    _fake_github(monkeypatch, handler)
    with pytest.raises(ConnectionError):
        fetch_python_files_from_github("https://github.com/octocat/Hello-World")


@pytest.mark.parametrize(
    "raised, expected_status",
    [
        (LookupError("not found"), 404),
        (PermissionError("rate limit"), 403),
        (ConnectionError("network down"), 502),
        (ValueError("no .py files"), 422),
    ],
)
def test_t08c_github_endpoint_returns_matching_http_status(client, raised, expected_status):
    with patch("src.main.fetch_python_files_from_github", side_effect=raised):
        resp = client.post("/api/analyze-github", json={"repo_url": "https://github.com/octocat/Hello-World"})
    assert resp.status_code == expected_status
    assert resp.json()["detail"] == str(raised)


# --- T09: GitHub directory handling ----------------------------------------

def test_t09a_directory_keeps_only_python_files_up_to_limit(monkeypatch):
    listing = [
        {"type": "file", "name": "a.py", "path": "a.py", "download_url": "https://raw.example/a.py"},
        {"type": "file", "name": "README.md", "path": "README.md", "download_url": "https://raw.example/README.md"},
        {"type": "dir", "name": "pkg", "path": "pkg", "download_url": None},
        {"type": "file", "name": "b.py", "path": "b.py", "download_url": "https://raw.example/b.py"},
        {"type": "file", "name": "c.py", "path": "c.py", "download_url": "https://raw.example/c.py"},
    ]

    def handler(request):
        if request.url.host == "api.github.com":
            return httpx.Response(200, json=listing)
        return httpx.Response(200, text=f"# {request.url.path}\n")

    _fake_github(monkeypatch, handler)
    monkeypatch.setattr(gh, "MAX_REPO_FILES", 2)
    files = fetch_python_files_from_github("https://github.com/octocat/Hello-World")
    assert [f["filename"] for f in files] == ["octocat/Hello-World/a.py", "octocat/Hello-World/b.py"]


def test_t09b_single_non_python_file_is_rejected(monkeypatch):
    _fake_github(monkeypatch, lambda request: httpx.Response(
        200, json={"type": "file", "name": "notes.txt", "path": "notes.txt", "download_url": "https://raw.example/notes.txt"}))
    with pytest.raises(ValueError, match="not a Python"):
        fetch_python_files_from_github("https://github.com/octocat/Hello-World/blob/main/notes.txt")


# --- T10-T11: scan history API ---------------------------------------------

def test_t10_scan_history_lists_newest_first(client):
    for name in ["first.py", "second.py", "third.py"]:
        client.post("/api/analyze", json={"filename": name, "source_code": "def f():\n    return 1\n"})
    resp = client.get("/api/scans")
    assert resp.status_code == 200
    assert [s["filename"] for s in resp.json()["scans"]] == ["third.py", "second.py", "first.py"]


def test_t11_deleting_unknown_scan_returns_404(client):
    resp = client.delete("/api/scans/999999")
    assert resp.status_code == 404
    assert resp.json()["detail"] == "Scan record not found."


# --- T12: URL parser boundaries --------------------------------------------

@pytest.mark.parametrize(
    "url, expected",
    [
        ("https://github.com/psf/requests", ("psf", "requests", "", "")),
        ("https://github.com/psf/requests.git", ("psf", "requests", "", "")),
        ("https://github.com/psf/requests/tree/main/src/requests", ("psf", "requests", "main", "src/requests")),
    ],
)
def test_t12a_parser_accepts_repo_tree_and_git_urls(url, expected):
    assert parse_github_url(url) == expected


@pytest.mark.parametrize("url", ["https://gitlab.com/psf/requests", "github.com/psf", "not a url"])
def test_t12b_parser_rejects_non_github_urls(url):
    with pytest.raises(ValueError, match="Invalid GitHub URL"):
        parse_github_url(url)


# --- T13-T14: analyzer behaviour -------------------------------------------

def test_t13_nested_function_does_not_inflate_parent_complexity():
    code = (
        "def outer(x):\n"
        "    def inner(y):\n"
        "        if y:\n"
        "            return 1\n"
        "        return 0\n"
        "    return inner(x)\n"
    )
    scores = {f["name"]: f["complexity"] for f in analyze_python_code(code)["functions"]}
    assert scores == {"outer": 1, "inner": 2}


def test_t14_placeholders_and_short_values_are_not_flagged():
    code = 'API_KEY = "changeme"\nPASSWORD = "abc"\nSECRET = "your_api_key"\nTOKEN_LABEL = "access token"\n'
    assert analyze_python_code(code)["warnings"] == []


# --- T15: dashboard smoke test ---------------------------------------------

def test_t15_dashboard_page_is_served(client):
    resp = client.get("/")
    assert resp.status_code == 200
    assert "text/html" in resp.headers["content-type"]
    assert "RepoLens" in resp.text
