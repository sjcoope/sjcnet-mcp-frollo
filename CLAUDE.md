# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Important: Confirm Before File Changes

**Do not create, update, or delete any files until you have:**
1. Explained what changes you plan to make
2. Received explicit confirmation from the user to proceed

This applies to all file operations including code, documentation, and configuration files.

## Development Phases

This project follows a gated workflow. **Phase transitions require explicit user confirmation.**

| Phase | Description | Status |
|-------|-------------|--------|
| 1. Exploration | Research APIs, understand requirements, identify constraints | Complete |
| 2. Design & Architecture | Define system design, data flows, component structure | Complete |
| 3. Implementation Planning | Break down into tasks, define order of implementation | **Current** |
| 4. Execution | Write code, tests, documentation | Pending |
| 5. Updates | Iterate, fix bugs, add features | Pending |

## Project Overview

This is an MCP (Model Context Protocol) server that integrates with the Frollo Financial API to expose Australian Open Banking data to AI assistants (ChatGPT, Claude).

## Key Documentation

| Phase | Document | Status |
|-------|----------|--------|
| 1. Exploration | [docs/01-exploration.md](docs/01-exploration.md) | Complete |
| 2. Design | [docs/02-design.md](docs/02-design.md) | Complete |
| 3. Planning | [docs/03-implementation-plan.md](docs/03-implementation-plan.md) | In progress |
| 4. Execution | (code + inline docs) | Not started |
| 5. Updates | docs/05-changelog.md | Not started |

## Technology Stack

| Component | Choice |
|-----------|--------|
| Language | Python |
| MCP Framework | FastMCP (`mcp` package) |
| Target API | Frollo Financial API |
| Deployment | AWS (EC2 recommended) |
| Transport | Streamable HTTP or SSE (for ChatGPT compatibility) |

## Architecture Decisions

- **Read-only tools** - No data modification, query-only operations
- **OAuth 2.0** - For both Frollo API auth and securing the MCP endpoint
- **ChatGPT Deep Research** - Must implement `search` and `fetch` tools

## Common Commands

```bash
# (To be added in Execution phase)
```

## Development Notes

- Frollo API tokens expire after 30 minutes
- Transactions API defaults to last month, max 500 records
- No existing Frollo MCP server found - building from scratch
