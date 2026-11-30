### Hi, I'm Razvan 👋

Senior AI Engineer in Cluj, Romania. 12 years shipping web products; now I build **LLM features and agents into TypeScript products**, with the checks that make them safe to ship.

**How I build with AI**
- The model interprets, code computes: numbers come from SQL, never from the LLM.
- Risky actions wait for a person's approval.
- The agent that writes a change never approves it: a fresh reviewer agent gets only the task and the diff and reruns the tests.

**Projects**
- **Compass**: hotel analytics agents. A morning brief ranked by money, answers that show the SQL behind every number, and workflows described in one sentence. One MCP server with 24 tools serves the chat, the workflows and Claude Desktop. Angular, Cloudflare Workers and Durable Objects, Postgres + pgvector. Its synthetic data: [compass-datagen](https://github.com/razvanFrandes/compass-datagen) · first prototype: [compass-poc](https://github.com/razvanFrandes/compass-poc)
- **[CucuBau Sound](https://github.com/razvanFrandes/cucubau-sound)**: a free Chrome extension that records any browser tab into a sample library, with key and BPM analysis in a worker.
- **[Java Coach](https://github.com/razvanFrandes/java-coach)**: upload a CV, get an AI summary of skills, gaps and a learning path. Also teaching material.
- **commit-warden** *(coming soon)*: a commit guard that stops coding agents from deleting failing tests, leaking secrets or editing the checks.

**Stack:** TypeScript, React, Next.js, Angular, Node.js, Hono · Claude Agent SDK, Anthropic & OpenAI APIs, MCP · Cloudflare Workers, Durable Objects · PostgreSQL, pgvector, SQLite

Open to Senior AI Engineer roles, full-time or B2B, remote EU or Cluj · [razvanfrandes.com](https://razvanfrandes.com) · [LinkedIn](https://www.linkedin.com/in/razvan-frandes)
