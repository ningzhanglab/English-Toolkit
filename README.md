# Project Name

> **Starter README:** Replace this title and the placeholder text when creating a project from the template.

## Purpose

In 2–3 sentences, explain what this project does, who it serves, and the problem it solves.

## Start here

Describe the shortest path for a new reader or contributor to use the project. Include concrete setup and run commands **only after** they have been tested for this project.

## Repository structure

Describe the main folders and identify which files are sources versus generated outputs. Update this section as the project takes shape.

## Reproducibility and data

Document dependencies, environment setup, data provenance and licensing, and how to reproduce important outputs. Never commit private data, credentials, secrets, or unlicensed material.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for human contributors and [AGENTS.md](AGENTS.md) for AI-agent maintenance instructions. `CLAUDE.md` and `.github/copilot-instructions.md` are one-line pointers to `AGENTS.md` for tools that look for those filenames; keep rules out of those pointer files.

## Project history

- [CHANGELOG.md](CHANGELOG.md) summarizes significant user-facing changes.
- [records/README.md](records/README.md) explains when to write a detailed decision, experiment, or evaluation record.
- Git commits and pull requests are the authoritative record of file changes.

## Before publishing this project

- [ ] Replace the starter title, purpose, and setup instructions.
- [ ] Tailor `AGENTS.md` and `CONTRIBUTING.md` to the project's audience.
- [ ] Add appropriate tests and CI only after selecting the actual language and build tools.
- [ ] Choose an appropriate license and verify data/content sharing permissions.
- [ ] Delete the example comment in `CHANGELOG.md` and replace the "Project-specific checks" section of `CONTRIBUTING.md` with real commands.
- [ ] Delete the "About this template" section below.
- [ ] Remove placeholder guidance that no longer applies.

This template is intentionally language-neutral; it does not assume Python, JavaScript, LaTeX, or a particular research method.

## About this template

`CHANGELOG.md` is left blank for the project you create. Changes to the template itself are tracked in its Git history; notable ones:

- 2026-12-10: Record-keeping rules now live in one place each (`records/README.md`, `CHANGELOG.md`), with `AGENTS.md` pointing to them.
- 2026-10-31: `logs/` renamed to `records/`. Projects created earlier can rename the folder and update links.
