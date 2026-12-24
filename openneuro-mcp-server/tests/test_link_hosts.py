from openneuro_mcp.service import _github_link


def test_link_hosts():
    assert _github_link("https://github.com/example/project")
    assert _github_link("https://www.GitHub.com/example")
    assert not _github_link("https://example.test/github.com")
    assert not _github_link("https://othergithub.com")
    assert not _github_link("file:///github.com")
    assert not _github_link(None)
