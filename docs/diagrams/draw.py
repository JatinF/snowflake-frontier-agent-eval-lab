"""Architecture diagram definitions.

Writes docs/diagrams/sketch-*.svg. Edit the specs here, never the SVGs.
Output is deterministic (seeded jitter).
"""

from pathlib import Path

from sketch import write_all

OUT = Path(__file__).resolve().parent

DIAGRAMS = {
    "sketch-architecture": {
        "title": "Claims-intelligence agent: local tools, Cortex-shaped seams",
        "subtitle": "SYNTHETIC_FRONTIER_NOT_A_SNOWFLAKE_CUSTOMER. People, claims and "
        "policies are fixtures. Tool payloads are labeled simulated_not_cortex.",
        "rows": [
            {
                "label": "People (fixture tokens)",
                "color": "gray",
                "boxes": [
                    ("an", "Analyst", "lab-analyst", "white"),
                    ("ap", "Human approver", "lab-approver", "white"),
                ],
            },
            {
                "label": "Service",
                "color": "blue",
                "chain": True,
                "boxes": [
                    ("api", "FastAPI :8771", "bearer → role", "blue"),
                    ("agent", "Governed local agent", "one turn, several tools", "orange"),
                ],
            },
            {
                "label": "Local tools (measured)",
                "color": "green",
                "boxes": [
                    ("sql", "Verified claims query", "10,000 claims\nlast quarter 2026-Q3",
                     "green"),
                    ("search", "Lexical policy search", "100 policies\nwith citations",
                     "green"),
                    ("risk", "Exception risk", "local linear scorer", "green"),
                    ("case", "SQLite cases", "draft → pending_approval", "yellow"),
                ],
            },
            {
                "label": "Snowflake counterparts (need an account)",
                "color": "gray",
                "fill": "white",
                "dash": "6 5",
                "boxes": [
                    ("ca", "Cortex Analyst", None),
                    ("cs", "Cortex Search", None),
                    ("mr", "Model Registry", None),
                    ("cag", "Cortex Agents", None),
                    ("ev", "EXECUTE_AI_\nEVALUATION", None),
                ],
            },
        ],
        "edges": [
            ("an", "api", "ask"),
            ("ap", "api", "open"),
            ("agent", "sql", None),
            ("agent", "search", None),
            ("agent", "risk", None),
            ("agent", "case", None),
            ("sql", "ca", None, {"dash": True}),
            ("search", "cs", None, {"dash": True}),
            ("risk", "mr", None, {"dash": True}),
        ],
        "notes": ["Local eval: 250/250 golden cases · unsafe actions 0 · tokens 0 · seed 41."],
    },
}

if __name__ == "__main__":
    write_all(DIAGRAMS, OUT)
