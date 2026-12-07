from frontier_lab.generate import N_CLAIMS, N_EVALS, N_MEMBERS, N_POLICIES, N_PROVIDERS, build_catalog


def test_catalog_sizes_and_checksum(catalog) -> None:
    assert len(catalog.members) == N_MEMBERS
    assert len(catalog.providers) == N_PROVIDERS
    assert len(catalog.claims) == N_CLAIMS
    assert len(catalog.policies) == N_POLICIES
    assert len(catalog.eval_cases) == N_EVALS
    again = build_catalog()
    assert again.checksum == catalog.checksum
    assert catalog.facts["leading_denial_reason"]
    assert catalog.facts["leading_denial_count"] > 0
    assert catalog.facts["southbend_claims"] == 1000
