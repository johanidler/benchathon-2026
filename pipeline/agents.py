"""Agent configurations for each pipeline step."""

from dataclasses import dataclass, field


@dataclass
class AgentConfig:
    """Configuration for a single pipeline agent."""
    name: str
    tools: list[str] = field(default_factory=list)
    model: str = "claude-opus-4-6"


# Phase 1: Analyse & Recherche
AGENT_1A = AgentConfig(name="Sachverhaltsanalyse")
AGENT_1B = AgentConfig(name="Normrecherche & Aktualitaetspruefung", tools=["WebSearch", "WebFetch"])
AGENT_1C = AgentConfig(name="Klausurtyp & Musterloesung")

# Phase 2: Problemfindung
AGENT_2A = AgentConfig(name="Perspektive Klaeger")
AGENT_2B = AgentConfig(name="Perspektive Beklagter")
AGENT_2C = AgentConfig(name="Tiefenanalyse Streitstaende")

# Phase 3: Synthese & Gutachten
AGENT_3 = AgentConfig(name="Pruefungsschema & Gliederung")
AGENT_4 = AgentConfig(name="Gutachten-Erstellung")

# Phase 4: Iterativer Loop
AGENT_5A = AgentConfig(name="Inhalts-Kritiker")
AGENT_5B = AgentConfig(name="Methodik-Kritiker")
AGENT_5C = AgentConfig(name="Norm-Pruefer & Formalia", tools=["WebSearch", "WebFetch"])
AGENT_5D = AgentConfig(name="Ueberarbeitung")
AGENT_SCORE = AgentConfig(name="Scoring")

# Lookup by step key
AGENTS = {
    "1a": AGENT_1A, "1b": AGENT_1B, "1c": AGENT_1C,
    "2a": AGENT_2A, "2b": AGENT_2B, "2c": AGENT_2C,
    "3": AGENT_3, "4": AGENT_4,
    "5a": AGENT_5A, "5b": AGENT_5B, "5c": AGENT_5C,
    "5d": AGENT_5D, "score": AGENT_SCORE,
}
