<div align="center">

<img src="assets/scenes/opening-layout.svg" width="100%" alt="Between Dreams and Code. An anime-style portrait of Dhruv at sunset on the left; on the right the title Between Dreams & Code, the name Dhruv Sehgal, the tagline Building things today. Imagining what comes next, and AI, Machine Learning, Engineering.">

**BETWEEN DREAMS & CODE**<br>
**Dhruv Sehgal** · [PROFESSIONAL TITLE]<br>
*Building things today. Imagining what comes next.*<br>
AI / Machine Learning / Engineering

[Person](#chapter-01--the-person-behind-the-screen) · [Arsenal](#chapter-02--the-arsenal) · [Journey](#chapter-03--the-journey) · [Worlds](#chapter-04--worlds-ive-built) · [Status](#chapter-05--character-status) · [Contact](#chapter-06--the-story-continues)

</div>

<img src="assets/branding/divider-01.svg" width="100%" alt="">

## Chapter 01 — The Person Behind the Screen

<img src="assets/scenes/workspace-illustration.svg" width="100%" alt="An empty, sunlit workspace: a laptop on a desk in front of a window over a city skyline at golden hour, with a lamp, a mug, a plant and a bookshelf.">

I build software around applied AI. Since February 2026 my public repositories have covered a local-first desktop assistant, repository analysis with retrieval-augmented generation, explainable market machine learning, an AI career platform and a virtual office of AI employees. Chapter 04 has the details.

- **Role:** [PROFESSIONAL TITLE]
- **Education:** [EDUCATION]
- **Interests:** [INTERESTS]

<details>
<summary>The character sheet behind the artwork</summary>

<br>

The portrait, the sunset sky in the banner and the expression crops all come from one original character sheet. It is an anime-style interpretation of me, and every image on this page that shows the character is cut from it without alteration.

<img src="assets/character/reference.png" width="100%" alt="Character design sheet titled Dhruv: a large anime portrait on a sunset sky, front, side and back full-body views in a navy bandhgala jacket, four expression studies, a colour palette and small detail crops.">

*The profile and interest notes printed on the sheet are part of the artwork, not verified facts.*

</details>

<img src="assets/branding/divider-02.svg" width="100%" alt="">

## Chapter 02 — The Arsenal

<img src="assets/scenes/arsenal-illustration.svg" width="100%" alt="A dusk landscape with a low sun and six equipment slots with icons for programming, AI and machine learning, backend, data, infrastructure and tools.">

Everything below appears in my repositories' READMEs or dependency manifests. It is an inventory of what I have used, not a proficiency ranking.

**Programming**<br>
`Python` `TypeScript` `JavaScript` `Rust` `SQL` `C++` `PowerShell` `Shell`

**AI and machine learning**<br>
`scikit-learn` `TensorFlow` `LSTM / GRU / Transformer models` `KMeans / GMM / HMM` `retrieval-augmented generation` `ChromaDB` `BM25` `sentence-transformers` `LangGraph` `Tree-sitter` `Ollama` `Groq` `Gemini` `Whisper` `VADER`

**Backend**<br>
`FastAPI` `Flask` `Pydantic` `REST` `WebSocket` `JWT` `Supabase` `PostgreSQL` `SQLite` `Node.js`

**Data and analytics**<br>
`pandas` `NumPy` `SciPy` `NetworkX` `yfinance` `walk-forward validation` `backtesting`

**Infrastructure**<br>
`Docker` `Docker Compose` `Nginx` `GitHub Actions` `Prometheus` `Sentry` `Render` `Railway`

**Development tools**<br>
`React` `Vite` `Tailwind CSS` `Tauri` `Phaser` `pytest` `Vitest` `ESLint` `mypy` `Git`

<img src="assets/branding/divider-03.svg" width="100%" alt="">

## Chapter 03 — The Journey

<img src="assets/scenes/journey-illustration.svg" width="100%" alt="A winding path across layered hills toward a torii gate and a low sun, with five numbered milestones and drifting cherry-blossom petals.">

1. **Education:** [EDUCATION]
2. **Experience:** [EXPERIENCE]
3. **Current role:** [PROFESSIONAL TITLE]
4. **2026, building in public:** GitHub profile created on 19 February 2026. By 15 December 2026 it held 18 public repositories.
5. **Career milestones:** [MILESTONES]

<img src="assets/branding/divider-04.svg" width="100%" alt="">

## Chapter 04 — Worlds I've Built

<img src="assets/scenes/projects-illustration.svg" width="100%" alt="A sunset skyline of five towers, one for each featured project, joined by a thin light thread.">

Five projects, in the order I'd explain them. The diagrams are concept sketches drawn from each README, not screenshots, and the problem lines summarise each README's stated purpose. Each status line says what the repository itself claims, and where I have not run something I say so.

### ZORO

<img src="assets/projects/zoro.svg" width="640" alt="Concept diagram of ZORO: a desktop shell, backend and settings feed a local-first AI brain with memory and read-only tools. Voice and PC control are planned.">

**A personal AI assistant for Windows 11** that runs in the background, shows a HUD dashboard and chats in English, Hindi and Hinglish (typed today; voice is planned).

- **Problem:** an assistant that understands, remembers and acts on a PC through a permissioned tool layer, local-first so nothing leaves the machine unless I opt in.
- **Stack:** `Tauri 2` `Rust` `React 19` `TypeScript` `Python` `FastAPI` `SQLite` `Ollama`
- **Status:** **In development; implementation written, target-machine execution not yet verified.** Phase 1 (desktop shell, dashboard, backend, telemetry, settings, startup) and Phase 2 (streaming local chat, optional cloud providers, memory, read-only tools) are written. Voice, computer control and personal data are planned.
- **Repository:** [dhrv9023/ZORO](https://github.com/dhrv9023/ZORO)

<details>
<summary>Technical decisions</summary>

- Local-first AI: Ollama with Qwen 2.5 3B by default, sized for a 4 GB GPU. Cloud providers (Groq, Gemini, OpenRouter, Claude API) each need an explicit opt-in.
- The backend listens on `127.0.0.1` and is secured with a per-launch token.
- The Rust shell owns the tray, autostart and single instance, and supervises the backend.

</details>

### CodeAutopsy × Reponnator

<img src="assets/projects/reponnator.svg" width="640" alt="Concept diagram: a public GitHub repo URL is ingested, parsed into an AST call graph and indexed with vectors and BM25, producing an architecture diagram, an architectural story and a question-and-answer assistant.">

**Reverse-engineers a public GitHub repository** from its URL into an architecture diagram, a written architectural story and a Q&A assistant.

- **Problem:** most tools explain what code does; this one tries to explain why it was built that way.
- **Stack:** `Python` `FastAPI` `Tree-sitter` `ChromaDB` `NetworkX` `LangGraph` `Groq` `Gemini` `React` `TypeScript` `Vite` `Docker`
- **Status:** **Implemented according to repository documentation** (an 8-phase pipeline and 16 REST endpoints); no verified public demo.
- **Repository:** [dhrv9023/Reponnator](https://github.com/dhrv9023/Reponnator)

<details>
<summary>Technical decisions</summary>

- A real AST call graph from Tree-sitter across 7 languages, instead of text similarity.
- Retrieval fuses BM25 and semantic scores, then expands through an in-memory call graph. The LLM is the last step.
- Long-running phases run as async background jobs, and the API enforces phase order with a `409 Conflict`.

</details>

### StockBuddy

<img src="assets/projects/stockbuddy.svg" width="640" alt="Schematic of the StockBuddy pipeline: market data, features, regimes and machine learning, backtest, explainable attribution. The line is decorative, not market data.">

**A quantitative market-intelligence platform** that discovers market regimes, matches scenarios, backtests allocations and explains its outputs.

- **Problem:** market models that look good because of lookahead bias or hidden costs. This project is built around avoiding both.
- **Stack:** `Python` `Flask` `scikit-learn` `TensorFlow` `pandas` `SciPy` `Docker` `Nginx` `Prometheus` `GitHub Actions`
- **Status:** **Phases 1–7 reported complete.** Its README reports 130 tests; they have not been independently re-run.
- **Repository:** [dhrv9023/git_project](https://github.com/dhrv9023/git_project) (named `git_project` on GitHub)

<details>
<summary>Technical decisions</summary>

- Scalers are fitted only on training splits, with 5-fold expanding walk-forward validation.
- A 0.10% round-trip transaction cost is subtracted when portfolios rebalance.
- Overfitting is checked with the Deflated Sharpe Ratio and the Probability of Backtest Overfitting.

</details>

### Kareerist

<img src="assets/projects/kareerist.svg" width="640" alt="Concept diagram: a resume and a job description feed an ATS match score, leading to AI analysis, a mock interview and a cover letter, all under a credit-based usage system.">

**An AI career toolkit for job seekers:** ATS match scoring, LLM analysis, mock interviews and cover letters under a credit system.

- **Problem:** going beyond a generic resume checker by combining rule-based scoring, embedding similarity and LLM feedback in one flow.
- **Stack:** `React` `TypeScript` `Vite` `Tailwind CSS` `Python` `FastAPI` `Groq` `Supabase` `scikit-learn`
- **Status:** **Components reported complete according to documentation;** no verified public deployment.
- **Repository:** [dhrv9023/prsnl](https://github.com/dhrv9023/prsnl) (named `prsnl` on GitHub; all rights reserved, not open source)

<details>
<summary>Technical decisions</summary>

- ATS scoring combines embedding cosine similarity, TF-IDF keyword density and rule-based signals.
- Credits are refunded when an AI call fails, and rate limiting is applied on the API.
- Security hardening covers input sanitisation, multi-tenant isolation and row-level security.

</details>

### Project HQ

<img src="assets/projects/office.svg" width="640" alt="Concept floor plan: a founder approves what five AI employees propose; requests go through a local provider service that holds the API key and calls Google Gemini.">

**A virtual office where one person manages a workforce of AI employees**, drawn as an isometric scene.

- **Problem:** letting AI employees act without bypassing approvals. Every action they propose goes through the same permission and approval checks as the founder's own UI.
- **Stack:** `React 19` `TypeScript` `Vite` `Phaser 3` `Tailwind CSS` `Zustand` `IndexedDB` `Node.js` `Google Gemini` `Vitest`
- **Status:** **In development; Phase 2.1.** It is a local, single-user setup, not a hosted backend.
- **Repository:** [dhrv9023/OFFICE](https://github.com/dhrv9023/OFFICE)

<details>
<summary>Technical decisions</summary>

- The browser never holds the API key. A local provider service on loopback keeps it and calls Gemini.
- Phaser only renders. It never owns data, and lint rules enforce the layer boundaries.

</details>

<img src="assets/branding/divider-05.svg" width="100%" alt="">

## Chapter 05 — Character Status

<!-- stats:banner:start -->
> **Automatically updated statistics.** Last updated 29 December 2026 from public GitHub data by a scheduled workflow. Figures cover public activity only.

<!-- stats:banner:end -->
<!-- stats:metrics:start -->
<div align="center">

<img src="assets/stats/character-status-compact.svg" width="480" alt="Character status as of 29 December 2026: 20 repositories, 0 stars, 0 followers, 1 following, 445 contributions in 2026, 80 active days.">

</div>

| Metric | Value |
|---|---|
| Public repositories | 20 |
| Stars received | 0 |
| Followers / following | 0 / 1 |
| Contributions in 2026 | 445 |
| Active contribution days in 2026 | 80 |

<!-- stats:metrics:end -->
The account is under a year old, so zeros are expected and shown as they are.

### Mission calendar

<!-- stats:calendar:start -->
<div align="center">

<img src="assets/stats/contributions-compact.svg" width="480" alt="Contribution calendar for the 26 weeks ending 29 December 2026: 333 contributions on 61 days.">

</div>

The last 26 weeks hold 333 contributions on 61 days. Across all of 2026 the total is 445 contributions on 80 days.

<!-- stats:calendar:end -->
### Streak log

<!-- stats:streak:start -->
<div align="center">

<img src="assets/stats/streak-compact.svg" width="480" alt="Streaks as of 29 December 2026: current streak 9 days, longest streak 9 days, 445 contributions in 2026.">

</div>

Current streak: **9 days**. Longest streak: **9 days**. Both are counted within 2026 only, and the account was created on 19 February 2026.

<!-- stats:streak:end -->
### Ability distribution

<!-- stats:languages:start -->
<div align="center">

<img src="assets/stats/languages-compact.svg" width="480" alt="Language share by bytes of code: TypeScript 46.4%, Python 39.8%, JavaScript 12.5%, PLpgSQL 1.0%, Shell 0.1%, PowerShell 0.1%, other 0.1%.">

</div>

| Language | Share |
|---|---|
| TypeScript | 46.4% |
| Python | 39.8% |
| JavaScript | 12.5% |
| PLpgSQL | 1.0% |
| Shell, PowerShell, other | 0.3% combined |

**Jupyter Notebook is reported separately:** 13,265 bytes in one repository (`DADS`).

<!-- stats:languages:end -->
<details>
<summary>How these numbers were measured</summary>

<br>

- **Bytes, not proficiency.** Each figure is the number of bytes GitHub attributes to a language across my public repositories. It measures how much code exists, not how well I know a language. One large project can dominate it: about 45% of the TypeScript sits in a single repository, Project HQ.
- **Excluded:** HTML and CSS are left out of the chart. Notebooks are counted separately.
- **Scope:** 14 of my 18 public repositories contain countable code. Forks are excluded, and I did not filter vendored or generated files.
- **Sources:** profile counts and language bytes from the GitHub REST API, and the contribution calendar from GitHub's public contribution page, all captured on 15 December 2026. Contribution figures are public activity only.
- **Streaks:** computed from the calendar. A day without contributions today does not break the current streak until the day ends.

</details>

<img src="assets/branding/divider-06.svg" width="100%" alt="">

## Chapter 06 — The Story Continues

<img src="assets/scenes/ending-layout.svg" width="100%" alt="A calm sea at sunset with a low sun, a framed anime portrait of Dhruv looking up at the sky, and the line: The story is still being written.">

**What I'm working toward:** [AMBITIONS]

### Current explorations

These are learning roadmaps I'm working through, not finished products.

- **[map](https://github.com/dhrv9023/map):** a 2026 roadmap for AI infrastructure engineering, with a 168-day data-structures-and-algorithms study plan.
- **[DriftWatch](https://github.com/dhrv9023/driftwatch):** a learning and build roadmap for monitoring LLM output drift. It is a plan for a system, not a built one.

### Get in touch

- **GitHub:** [github.com/dhrv9023](https://github.com/dhrv9023)
- **LinkedIn:** [LINKEDIN URL]
- **Email:** [EMAIL]
- **Resume:** [RESUME LINK]

<!-- Trophy Archive: intentionally omitted until verified achievements are supplied. -->

<div align="center">

*The story is still being written.*

</div>
