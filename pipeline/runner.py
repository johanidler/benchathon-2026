"""Pipeline orchestrator: phases, parallel execution, and refinement loop."""

import asyncio
import sys
from pathlib import Path

from claude_agent_sdk import ClaudeAgentOptions, ResultMessage, query

from .agents import AGENTS
from .prompts import SYSTEM_PROMPTS, build_user_prompt
from .utils import parse_score, print_step, print_substep, save_output


async def run_agent(step: str, user_prompt: str) -> str:
    """Run a single agent and return its text output."""
    config = AGENTS[step]
    system_prompt = SYSTEM_PROMPTS[step]

    print_substep(config.name)

    options = ClaudeAgentOptions(
        allowed_tools=config.tools if config.tools else [],
        model=config.model,
        thinking={"type": "adaptive"},
        permission_mode="bypassPermissions",
        system_prompt=system_prompt,
    )

    result = ""
    async for msg in query(prompt=user_prompt, options=options):
        if isinstance(msg, ResultMessage):
            result = msg.result
    return result


async def run_pipeline(case_dir: Path, case_text: str, max_rounds: int = 3) -> None:
    """Run the full 4-phase pipeline."""

    # ================================================================
    # Phase 1: Analyse & Recherche (3 parallel agents)
    # ================================================================
    print_step("Phase 1: Analyse & Recherche")

    p1a = build_user_prompt("1a", case_text)
    p1b = build_user_prompt("1b", case_text)
    p1c = build_user_prompt("1c", case_text)

    step1a, step1b, step1c = await asyncio.gather(
        run_agent("1a", p1a),
        run_agent("1b", p1b),
        run_agent("1c", p1c),
    )

    save_output(case_dir / "step1a_sachverhalt.md", step1a)
    save_output(case_dir / "step1b_normrecherche.md", step1b)
    save_output(case_dir / "step1c_klausurtyp.md", step1c)

    # ================================================================
    # Phase 2: Problemfindung (3 parallel agents)
    # ================================================================
    print_step("Phase 2: Problemfindung")

    p2a = build_user_prompt("2a", case_text, step1a=step1a, step1b=step1b, step1c=step1c)
    p2b = build_user_prompt("2b", case_text, step1a=step1a, step1b=step1b, step1c=step1c)
    p2c = build_user_prompt("2c", case_text, step1a=step1a, step1b=step1b, step1c=step1c)

    step2a, step2b, step2c = await asyncio.gather(
        run_agent("2a", p2a),
        run_agent("2b", p2b),
        run_agent("2c", p2c),
    )

    save_output(case_dir / "step2a_klaeger.md", step2a)
    save_output(case_dir / "step2b_beklagter.md", step2b)
    save_output(case_dir / "step2c_tiefenanalyse.md", step2c)

    # ================================================================
    # Phase 3: Synthese & Gutachten (sequential)
    # ================================================================
    print_step("Phase 3: Synthese & Gutachten")

    # Step 3: Pruefungsschema & Gliederung
    p3 = build_user_prompt(
        "3", case_text,
        step1a=step1a, step1b=step1b, step1c=step1c,
        step2a=step2a, step2b=step2b, step2c=step2c,
    )
    step3 = await run_agent("3", p3)
    save_output(case_dir / "step3_gliederung.md", step3)

    # Step 4: Gutachten-Erstellung
    p4 = build_user_prompt(
        "4", case_text,
        step1a=step1a, step1b=step1b, step1c=step1c,
        step2a=step2a, step2b=step2b, step2c=step2c,
        step3=step3,
    )
    current_gutachten = await run_agent("4", p4)
    save_output(case_dir / "step4_gutachten.md", current_gutachten)

    # ================================================================
    # Phase 4: Iterativer Verbesserungsloop
    # ================================================================
    print_step("Phase 4: Iterativer Verbesserungsloop")

    previous_score = 0

    for round_num in range(1, max_rounds + 1):
        print_substep(f"Runde {round_num}/{max_rounds}")

        # --- 3 parallel critics ---
        p5a = build_user_prompt(
            "5a", case_text, step3=step3, gutachten=current_gutachten,
        )
        p5b = build_user_prompt(
            "5b", case_text, step3=step3, gutachten=current_gutachten,
        )
        p5c = build_user_prompt("5c", gutachten=current_gutachten)

        kritik_inhalt, kritik_methodik, kritik_formalia = await asyncio.gather(
            run_agent("5a", p5a),
            run_agent("5b", p5b),
            run_agent("5c", p5c),
        )

        save_output(case_dir / f"round{round_num}_kritik_inhalt.md", kritik_inhalt)
        save_output(case_dir / f"round{round_num}_kritik_methodik.md", kritik_methodik)
        save_output(case_dir / f"round{round_num}_kritik_formalia.md", kritik_formalia)

        # --- Refinement ---
        p5d = build_user_prompt(
            "5d",
            gutachten=current_gutachten,
            kritik_inhalt=kritik_inhalt,
            kritik_methodik=kritik_methodik,
            kritik_formalia=kritik_formalia,
        )
        current_gutachten = await run_agent("5d", p5d)
        save_output(case_dir / f"round{round_num}_gutachten.md", current_gutachten)

        # --- Scoring ---
        p_score = build_user_prompt("score", gutachten=current_gutachten)
        score_text = await run_agent("score", p_score)
        save_output(case_dir / f"round{round_num}_score.md", score_text)

        current_score = parse_score(score_text)
        improvement = current_score - previous_score

        print(
            f"  Score: {current_score}/100 (Verbesserung: +{improvement})",
            file=sys.stderr,
        )

        if round_num > 1 and improvement < 3:
            print(
                f"  Verbesserung < 3 Punkte. Loop beendet.",
                file=sys.stderr,
            )
            break

        previous_score = current_score

    # ================================================================
    # Final Output
    # ================================================================
    save_output(case_dir / "final_gutachten.md", current_gutachten)
    print_step("Fertig! final_gutachten.md gespeichert.")
