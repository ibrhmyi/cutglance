# Decisions

- Cutglance suggests a quick editorial review. Two December 15, 2026 web searches for “Cutglance” with demo review and software video editor terms surfaced no matching product in this space.
- GitHub's integration denied createRepository. Use the requested local Git fallback and document the owner's push and Pages steps.
- Follow the [Agent Skills specification](https://agentskills.io/specification) with a matching lowercase directory and name, YAML description, short instructions and relative scripts and references. Keep media outside the installed tree.
- [Codex](https://developers.openai.com/codex/skills/) scans project .agents/skills up to the repo root and ~/.agents/skills. It sees descriptions before loading instructions, so include the natural demo prompt in the trigger.
- [CLI reference](https://developers.openai.com/codex/cli/reference/) documents --image. The [prompting guide](https://developers.openai.com/cookbook/examples/gpt-5/codex_prompting_guide) describes view_image for local files. I found no documented general audio-file attachment in the CLI reference. Use images, levels and timed text without assuming audio input.
- Read the [skills CLI](https://github.com/vercel-labs/skills) 1.11.0 packaged agents and troubleshooting docs. Project installs use .agents/skills for Codex and Cursor and .claude/skills for Claude Code. Set DISABLE_TELEMETRY=1 to turn off installer telemetry and audit requests.
- Use synthetic bank data for repeatable before/after results. B includes captions of the spoken words so a text-and-vision host can assess speech alignment. This bypasses speech recognition.
- Request separate agents with GPT-6.3 Astra to prevent cross-video hints. Record the actual host.
- Use native HTML with an embedded video and controls so the report can open entirely offline.
