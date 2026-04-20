def mock_searxng_search(query: str):
    q = query.lower()

    if "ai" in q:
        return [
            "AI surpasses human coding benchmarks",
            "Companies replace junior devs with AI tools"
        ]
    elif "crypto" in q:
        return [
            "Bitcoin hits new high after ETF approval",
            "Governments tighten crypto regulations"
        ]
    elif "space" in q or "spacex" in q or "mars" in q:
        return [
            "SpaceX successfully tests Starship for Mars missions",
            "Private space travel industry grows rapidly"
        ]
    elif "market" in q or "finance" in q:
        return [
            "Stock volatility rises globally",
            "Interest rates expected to shift"
        ]
    else:
        return [
            "Tech industry shows mixed growth",
            "Automation debate intensifies"
        ]