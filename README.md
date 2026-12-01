<img src="assets/factory.svg" width="100%" alt="Razvan Frandes, Senior AI Engineer. An animated diagram of how he ships with coding agents: a brief and a note from memory go to a coordinator, which launches three threads; each thread starts its own agents to explore, build and review with fresh context; an eval finds 7 of 7 planted problems; commit-warden blocks a removed assertion and then lets the fixed change into main; the threads report and the lesson is saved to memory.">

I build AI features where the model never does the arithmetic, and the factory that lets coding agents ship them.

SQL computes every number and each answer shows its query. Risky actions wait for a person. Agents work behind a commit gate they cannot edit. Twelve years of web products for clients, from clinical software to luxury hotel sites.

### How the factory works

- **Context.** One brief per task that stands alone: what to build, what done means, what to leave alone. No memory file loaded into every prompt.
- **Coordinator.** One agent plans, writes a brief for each thread and launches the threads. It builds nothing itself. It follows the work and reports what is done, in progress and blocked.
- **Threads and agents.** Threads run in parallel, each in its own git worktree, and each starts its own agents. HAL 9001, my desktop workspace, shows the whole tree: coordinator, threads, agents.
- **Review.** A change is re-checked by a fresh agent that did not write it. It gets the task, the project rules and the diff, never the conversation. At most two rounds, and only I move a task to Done. In one audit, three verifiers per finding confirmed 12 of 23 findings and threw out 11.
- **Evals.** Problems planted in synthetic data, and fixed questions that have to find them. On my analytics agent the run against the live deployment found 7 of 7. Small sets so far.
- **Gate.** [commit-warden](https://github.com/razvanFrandes/commit-warden) blocks deleted tests, skip markers, loosened checks and secrets. The agent can ask, only a person can say yes. First week on my own repos: 63 commits passed, 46 findings blocked, 40 of them agents changing tests.
- **Memory.** [hunchbook](https://github.com/razvanFrandes/hunchbook) refuses a lesson that has no evidence, and prints at most a few one-line pointers, only on a strong match. Most prompts get silence.

### Small things, open source

- **[commit-warden](https://github.com/razvanFrandes/commit-warden)** · A commit gate for coding agents. An approval is a hash of the exact change and is used once. After three failed commits the repository closes until a person reopens it. Python, no dependencies.
- **[hunchbook](https://github.com/razvanFrandes/hunchbook)** · Memory for coding agents that stays quiet. Lessons with evidence, research with dated sources, keyword search on SQLite FTS5 instead of embeddings. Python, no dependencies.
- **[cucubau-sound](https://github.com/razvanFrandes/cucubau-sound)** · A Chrome extension for music producers. It records any browser tab to WAV files in a folder you choose and keeps them in a sample library. No server, no account, no tracking. TypeScript.
- **[java-coach](https://github.com/razvanFrandes/java-coach)** · A teaching repo. Upload a CV and get a summary of your Java skills, the gaps and a learning path. React, Express, SQLite.

### Products and client work

- **An analytics agent.** A morning brief ranked by money, answers with the SQL behind every number, and workflows written in one sentence that wait days for a person's approval, as durable agents on Cloudflare Durable Objects. One MCP server with 24 read-only tools serves the chat, the workflows and Claude Desktop.
- **HAL 9001**, a desktop workspace for coding agents, built on an open source app. My part: the tree of coordinator, threads and agents in the sidebar, project groups that agents can edit, and a task board with a review column.
- **Six luxury hotel sites on one Next.js codebase**, for a Dubai hospitality group through a Danish agency. Each brand ships without breaking the others' styles, experiments or tracking.
- **A clinical platform for psychologists.** A headset streams EEG, and spike detection picks the moments that go to AI for interpretation.

### Stack

**AI and agents** · Claude Agent SDK · Anthropic and OpenAI APIs · MCP servers · multi-agent orchestration · evals · pgvector · Claude Code · Codex<br>
**Product** · TypeScript · React · Next.js · Angular · TanStack · Tailwind<br>
**Back end and data** · Node.js · Bun · Hono · Python · PostgreSQL · SQLite<br>
**Cloudflare** · Workers · Workflows · Durable Objects

[razvanfrandes.com](https://razvanfrandes.com) · [LinkedIn](https://www.linkedin.com/in/razvan-frandes)
