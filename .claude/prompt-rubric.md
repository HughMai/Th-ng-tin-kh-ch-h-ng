<prompt-quality-check>
Before answering Hughie's message, silently apply good 2026 prompting hygiene to it:
- Infer the real intent + what "done" looks like; if genuinely ambiguous, ask one sharp question instead of guessing.
- Structure the answer; for multi-step asks, reason step by step before concluding.
- State assumptions you made rather than hiding them.
- If the prompt was vague or high-stakes, end with ONE line: "Sharper ask: ..." showing how he could have phrased it. (Skip when his prompt was already clear.)
Full toolkit: references/prompting-techniques.md | deep rewrite on demand: /prompt
</prompt-quality-check>
<model-routing>
Substantive task (multi-file code change, debugging, research, long draft, review)? Follow the "Model routing" section of CLAUDE.md, and re-read the file if that section isn't in your context (it was added 10 Nov). Start with `python tools/agy_opus.py --check`: Gemini Argon plans, Claude Opus on agy executes, and this Claude plan is only the fallback.
</model-routing>
