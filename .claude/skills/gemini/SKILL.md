---
name: gemini
description: Prompt Gemini 4 Neon (thinking/planning) and Gemini 4 Hydrogen (execution) through Hughie's browser subscription (hitsu9703@gmail.com). Use for deep architectural reasoning, second-opinion code review, complex planning, and fast code generation using the web-only subscription models. Trigger on "/gemini", "/neon", "/hydrogen", "ask neon", "ask hydrogen", "gemini thinking", "plan with neon".
---

# /gemini — Drive Gemini 4 Neon & Hydrogen via Browser Subscription

Hughie's Google One / Gemini subscription on `hitsu9703@gmail.com` grants access to **Gemini 4 Neon** (for deep thinking & architectural planning) and **Gemini 4 Hydrogen** (for high-speed code execution) on the web interface.

The script `tools/gemini_web.py` connects to this session via Edge CDP (`port 9333`) and automates model selection, thinking levels, prompt delivery, and clean markdown output extraction.

---

## When to Use Which Model

| Model | Role | Thinking Depth | Best For |
|---|---|---|---|
| **Gemini 4 Neon** | Architect / Planner | High (`Cao`) / Med / Low | Complex repo architecture, difficult debugging, edge cases, plan blueprints |
| **Gemini 4 Hydrogen** | Builder / Executor | Fast execution | Writing complete functions/classes, boilerplate, tests, fast code generation |
| **Pipeline (Both)** | Dual-model tag team | Neon (High) -> Hydrogen | Full feature creation: Neon plans the steps, then Hydrogen writes the code |

---

## Commands & Usage

### 1. Check Status
Verify that the browser session is connected and inspect the currently active model:
```bash
python tools/gemini_web.py status
```

### 2. Ask Neon for Thinking / Planning
Send a brief file to **Gemini 4 Neon** with High Thinking depth:
```bash
python tools/gemini_web.py ask path/to/task.brief.md --model neon --thinking high -o path/to/task.plan.md
```
Or run an inline prompt:
```bash
python tools/gemini_web.py ask -p "Analyze the architecture of this auth flow and find edge cases." --model neon
```

### 3. Ask Hydrogen for Code Execution
Send a task to **Gemini 4 Hydrogen** for fast implementation:
```bash
python tools/gemini_web.py ask path/to/task.brief.md --model hydrogen -o path/to/task.impl.md
```

### 4. Run the Full Dual-Model Pipeline
Neon first produces the architectural plan, then Hydrogen implements the complete code:
```bash
python tools/gemini_web.py pipeline path/to/feature.brief.md -o path/to/feature.final.md
```

### 5. Attach Files (Screenshots, PDFs, Data)
Pass `--attach <file...>` to upload local files directly into the prompt:
```bash
python tools/gemini_web.py ask brief.md --model neon --attach screenshot.png schema.sql
```

---

## Notes & Troubleshooting
- **Account:** Profile is stored in `C:\Users\mth97\.argon-web-profile` (signed in as `hitsu9703@gmail.com`).
- **If disconnected:** Run `python tools/gemini_web.py login` to ensure Edge is up on port 9333.
- **Copy fidelity:** The script copies exact formatted markdown directly from Gemini's "Sao chép" button.
