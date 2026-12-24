from dandi_mcp.intelligence import _literature_url_kind


def test_domains_match_on_label_boundaries():
    assert _literature_url_kind("doi.org") == "doi_url"
    assert _literature_url_kind("pubmed.ncbi.nlm.nih.gov") == "pubmed"
    assert _literature_url_kind("WWW.BIORXIV.ORG.") == "preprint"
    assert _literature_url_kind("notgithub.com") is None
    assert _literature_url_kind("doi.org.example.test") is None
