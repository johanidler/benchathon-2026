# benchathon-2026

A multi-agent pipeline that solves German legal exam cases ("Klausuren") using Claude and the Claude Agent SDK.

Built during the [Benchathon 2026](https://what-a-benger.net/) by the Legal Tech Verband Deutschland, where participants solved legal cases with and without AI assistance. Solutions were graded by an LLM judge on the [BenGER platform](https://what-a-benger.net/) (TU Munich).

## Context

I'm a machine learning engineer, not a jurist. My idea was simple: instead of throwing a single prompt at a legal case, decompose the legal reasoning process into sub-problems and let specialized agents handle each one.

The system scored **18/18** on one case and **17/18** on others — the highest scores in the competition. I didn't do any manual editing or steering; I pasted in the case text and used the output as-is.

To be clear: this is not a breakthrough in ML. It's prompt engineering and orchestration with an off-the-shelf model (Claude Opus). The legal domain just happens to be well-suited for this kind of decomposition — legal reasoning follows a structured, rule-based pattern (if X, then check Y) that maps naturally to a pipeline.

## How it works

The pipeline has **4 phases** with **12 agents** total:

```
Phase 1: Analysis & Research (3 agents, parallel)
├── 1a: Case fact analysis (Sachverhaltsanalyse)
├── 1b: Legal norm research + verification (with web search)
└── 1c: Exam type classification & schemas

Phase 2: Problem Finding (3 agents, parallel)
├── 2a: Plaintiff perspective — find every possible claim
├── 2b: Defendant perspective — find every defense
└── 2c: Deep analysis of legal disputes & prioritization

Phase 3: Synthesis (2 agents, sequential)
├── 3: Examination schema & outline
└── 4: Full legal opinion in Gutachtenstil

Phase 4: Iterative Refinement (4 agents per round, loops until convergence)
├── 5a: Content critic (correctness, completeness)
├── 5b: Methodology critic (legal style, structure)
├── 5c: Formality critic (norm citations, language) + web verification
└── 5d: Revision — incorporates all criticism into improved opinion
    └── Scoring agent — stops loop when improvement < 3 points
```

A single case run takes ~15–20 minutes.

## Key design decisions

- **Adversarial problem finding**: Agents 2a and 2b argue opposing sides (plaintiff vs. defendant) to surface all possible legal issues before synthesis. This avoids the single-perspective bias you get from a single prompt.
- **Parallel where possible**: Phases 1, 2, and the critic stage in Phase 4 run agents concurrently via `asyncio.gather`.
- **Iterative refinement with early stopping**: The critique-revise loop runs up to 3 rounds but stops early when the scoring agent sees diminishing returns (< 3 point improvement).
- **Web-grounded verification**: The norm research agent (1b) and formality critic (5c) have web search access to verify that cited laws actually exist and are current.

## Usage

```bash
# Install dependencies
uv sync

# Run on a case file
uv run python main.py --file path/to/case.txt --case-name my_case

# Outputs are saved to cases/my_case/
```

Requires an `ANTHROPIC_API_KEY` environment variable.

## Limitations

- **LLM judge, not a human judge**: The 18/18 score comes from an LLM-based grading system, not from a human legal expert. The judge works by comparing submissions against a human-written reference solution ("Musterlösung") that contains the expected norms, legal reasoning, and conclusions. While this is more grounded than open-ended LLM evaluation, LLM judges still have known biases (e.g., favoring verbose, well-structured text — exactly what this pipeline optimizes for).
- **Self-referential scoring**: The internal scoring agent uses the same model family as the pipeline itself, which may inflate perceived quality.
- **No guarantee of legal correctness**: The system can produce plausible-sounding but wrong legal analysis. It has no access to legal databases (Juris, Beck-online) — only web search.
- **German law only**: All prompts and legal reasoning are specific to the German legal system.
- **Cost**: Each run invokes Claude Opus many times across 12+ agent calls. This is not cheap.

## License

MIT
