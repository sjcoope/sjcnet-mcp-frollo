# Exploration Phase

**Date:** 2026-01-15
**Status:** Complete

## Project Overview

Building an MCP (Model Context Protocol) server that integrates with the Frollo Financial API to expose Australian Open Banking data to AI assistants like Claude.

| Decision | Choice |
|----------|--------|
| **Target Service** | Frollo Financial API |
| **Component Type** | MCP Server |
| **Language** | Python |

---

## MCP (Model Context Protocol) Research

### What is MCP?

Model Context Protocol (MCP) is an open standard introduced by Anthropic in November 2024 to standardise how AI systems integrate with external tools and data sources. It provides a universal interface for:

- Reading files and data
- Executing functions
- Handling contextual prompts

Think of it like a web API, but specifically designed for LLM interactions.

### Core Concepts

| Concept | Description | Analogy |
|---------|-------------|---------|
| **Tools** | Functions LLMs can call to perform actions | Like POST endpoints |
| **Resources** | Data sources LLMs can read/reference | Like GET endpoints |
| **Prompts** | Reusable templates for LLM interactions | Like API request templates |

### Python SDK

- **Package:** `mcp` on PyPI (current version: 1.25.0)
- **Framework:** FastMCP - high-level decorator-based API
- **Transports:** stdio, SSE, Streamable HTTP
- **Spec version:** 2025-11-25

#### Basic Server Pattern

```python
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("Server Name")

@mcp.tool()
def my_tool(param: str) -> str:
    """Tool description for the LLM"""
    return "result"

@mcp.resource("resource://{id}")
def my_resource(id: str) -> str:
    """Resource description"""
    return "data"
```

### Industry Adoption

- **March 2025:** OpenAI officially adopted MCP
- **December 2025:** Anthropic donated MCP to the Agentic AI Foundation (Linux Foundation)
- Supported by: Anthropic, Block, OpenAI, Microsoft (Semantic Kernel), Cloudflare

### Sources

- [Official Python SDK - GitHub](https://github.com/modelcontextprotocol/python-sdk)
- [FastMCP Framework](https://github.com/jlowin/fastmcp)
- [MCP Python SDK Documentation](https://modelcontextprotocol.github.io/python-sdk/)
- [PyPI Package](https://pypi.org/project/mcp/)
- [Example MCP Servers](https://github.com/modelcontextprotocol/servers)

---

## Frollo API Research

### What is Frollo?

Frollo is Australia's leading Open Banking intermediary, providing CDR (Consumer Data Right) data access since 2020. They were the first fintech in Australia to become an accredited data recipient under Open Banking regulations.

### Platform Capabilities

| Feature | Description |
|---------|-------------|
| **CDR Gateway** | Consent management and CDR data collection |
| **Data Enrichment** | Transaction categorisation, merchant identification |
| **Financial Passport** | Real-time financial profile creation |
| **Aggregation** | Connect accounts via CDR Data Holders |

### API Authentication

| Context | Method | Details |
|---------|--------|---------|
| User context | OAuth 2.0 | For Client APIs |
| Application context | OAuth 2.0 Client Credentials | For Management APIs |
| Legacy | API Key | Deprecated |

- **Token validity:** 30 minutes
- **Token endpoint:** Standard OAuth 2.0 token endpoint

### Key API Endpoints Discovered

#### Accounts

- **List Accounts** - Get all linked bank accounts
- **Account Details** - Product category, status, balances
- **Bulk Balances** - Balances for multiple accounts

#### Transactions

- **List Transactions** - Default: last month, max 500 records
- Supports filtering and searching
- Includes categorisation and merchant data

#### Providers

- **List Providers** - Available financial institutions
- Excludes disabled/unsupported providers

#### Aggregation

- Connect accounts with CDR Data Holders
- Whitelabel Frollo Link interface available
- Direct API integration supported

### API Performance (from Frollo data)

- 200+ million Open Banking API calls made
- Data delivered in close to 1 second
- 99%+ reliability

### Sources

- [Frollo Developer Portal](https://developer.frollo.com.au/)
- [Authentication Documentation](https://developer.frollo.com.au/docs/frollo-api/ZG9jOjU4NjM4-authentication)
- [List Accounts API](https://developer.frollo.com.au/docs/frollo-api/13a53e6e576be-list-accounts)
- [List Transactions API](https://developer.frollo.com.au/docs/frollo-api/5a1ee6d99b1ef-list-transactions)
- [Aggregation Guide](https://developer.frollo.com.au/docs/developer-portal-guides/ZG9jOjI0MDgzMjMw-aggregation)
- [Features Overview](https://developer.frollo.com.au/docs/frollo-api/0dbb1bfe1103a-features)
- [Frollo Open Banking](https://frollo.com.au/open-banking/)

---

## AWS Deployment & ChatGPT Integration

### Goal

Deploy this MCP server to AWS so it can be accessed remotely from personal ChatGPT.

### Transport Protocol Options

| Protocol | Description | Best For |
|----------|-------------|----------|
| **stdio** | Local subprocess communication | Local development, Claude Desktop |
| **Server-Sent Events (SSE)** | Constant HTTP connection for real-time updates | EC2-based servers needing live updates |
| **Streamable HTTP** | Standard HTTP with optional streaming | Scaling, stateless deployments |

ChatGPT requires either **Streamable HTTP** or **HTTP/SSE** transport protocols for remote MCP servers.

### AWS Deployment Options

| Option | Pros | Cons |
|--------|------|------|
| **EC2** | Full control, persistent, simple setup, tokens in memory | Always running costs, manual scaling |
| **Lambda** | Serverless, pay-per-use, scales to zero | Cold starts (~1-3s), tokens need external storage |
| **ECS/Fargate** | Container-based, auto-scaling | More complex setup |
| **Bedrock AgentCore** | AWS-native MCP hosting | AWS ecosystem lock-in |

#### Lambda Considerations

Lambda is viable for MCP servers when:
- Using **Streamable HTTP** transport (stateless request/response)
- Storing OAuth tokens externally (DynamoDB or Secrets Manager)
- Cold start latency is acceptable (or use provisioned concurrency)

For personal use with infrequent queries, Lambda is likely more cost-effective than EC2.

**Recommendation:** Lambda for cost efficiency, EC2 if simplicity preferred.

### ChatGPT Integration Requirements

| Requirement | Details |
|-------------|---------|
| **Developer Mode** | Must be enabled in ChatGPT settings (Pro/Team/Enterprise/Edu) |
| **Public URL** | Server must be accessible over HTTPS |
| **Authentication** | OAuth 2.0 recommended for securing the endpoint |
| **Deep Research Mode** | Requires implementing `search` and `fetch` tools |

### Security Considerations for Remote Deployment

| Risk | Mitigation |
|------|------------|
| **Command Injection** | Input validation, sandboxed execution |
| **Tool Poisoning** | Pin tool definitions, audit regularly |
| **Unauthorized Access** | OAuth 2.0, IP allowlisting, API Gateway |
| **Data Exposure** | HTTPS only, token encryption at rest |

**Recommended Security Stack:**
- AWS API Gateway with OAuth 2.0 / Auth0
- Security Groups restricting access to known IPs
- Secrets Manager for credential storage
- CloudWatch for monitoring and alerting

### Sources

- [Deploying Remote MCP Servers on AWS EC2](https://www.mcpevals.io/blog/deploying-a-remote-mcp-server-on-aws)
- [Build and Deploy Remote MCP Servers to AWS EC2](https://medium.com/@tadeodonegana/build-and-deploy-remote-mcp-servers-to-aws-ec2-5888514892c4)
- [How to Deploy MCP Servers on AWS with Best Practices](https://dev.to/aws-builders/how-to-deploy-mcp-servers-on-aws-with-the-best-practices-538)
- [AWS Bedrock AgentCore - Deploy MCP Servers](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/runtime-mcp.html)
- [OpenAI - Building MCP Servers for ChatGPT](https://platform.openai.com/docs/mcp)
- [OpenAI - Connectors and MCP Servers](https://platform.openai.com/docs/guides/tools-connectors-mcp)
- [Connect from ChatGPT](https://developers.openai.com/apps-sdk/deploy/connect-chatgpt/)
- [Integrate Auth0 Secured MCP Server in ChatGPT](https://auth0.com/blog/add-remote-mcp-server-chatgpt/)
- [FastMCP ChatGPT Integration](https://gofastmcp.com/integrations/chatgpt)

---

## Existing Frollo MCP Server Research

### Finding

**No existing Frollo MCP server was found.**

Searches across:
- [GitHub MCP Servers Repository](https://github.com/modelcontextprotocol/servers)
- [Model Context Protocol GitHub Organisation](https://github.com/modelcontextprotocol)
- [Awesome MCP Servers](https://mcpservers.org/)
- General web search

All returned no results for a Frollo-specific MCP server implementation.

### Implication

We will need to build the Frollo MCP server from scratch. This gives us full control over the implementation but requires:
- Understanding the Frollo API thoroughly
- Implementing OAuth 2.0 authentication flow
- Designing appropriate tools/resources for the use case

---

## Proposed MCP Server Tools/Functions

Based on the Frollo API capabilities, here are the proposed tools for the MCP server:

### Core Account Tools

| Tool | Description | Frollo API |
|------|-------------|------------|
| `get_accounts` | List all linked bank accounts with balances | List Accounts |
| `get_account_details` | Get detailed info for a specific account | Account Details |
| `get_balances` | Get current balances across all accounts | Bulk Balances |

### Transaction Tools

| Tool | Description | Frollo API |
|------|-------------|------------|
| `get_transactions` | List transactions with filters (date range, category, merchant) | List Transactions |
| `search_transactions` | Search transactions by keyword/merchant | List Transactions (with search) |
| `get_transaction_summary` | Summarise spending by category/merchant for a period | Aggregated from transactions |

### Financial Insights Tools

| Tool | Description | Frollo API |
|------|-------------|------------|
| `get_spending_by_category` | Breakdown of spending by category | Derived from transactions |
| `get_spending_by_merchant` | Top merchants by spend | Derived from transactions |
| `get_income_summary` | Summary of income transactions | Derived from transactions |
| `get_net_worth` | Calculate total assets minus liabilities | Derived from accounts |

### Provider/Institution Tools

| Tool | Description | Frollo API |
|------|-------------|------------|
| `list_providers` | List available financial institutions | List Providers |
| `get_provider_status` | Check connection status for linked providers | Provider status |

### ChatGPT Deep Research Tools (Required)

| Tool | Description | Purpose |
|------|-------------|---------|
| `search` | Search financial data based on query | Required for ChatGPT Deep Research |
| `fetch` | Fetch detailed information for a specific item | Required for ChatGPT Deep Research |

### Tool Design Principles

1. **Read-only by default** - No tools that modify data initially
2. **Sensible defaults** - e.g., transactions default to last 30 days
3. **Pagination support** - Handle large datasets gracefully
4. **Rich filtering** - Allow date ranges, categories, amounts
5. **Aggregation helpers** - Pre-compute common summaries

### Example Tool Signatures

```python
@mcp.tool()
def get_accounts() -> list[Account]:
    """Get all linked bank accounts with current balances."""

@mcp.tool()
def get_transactions(
    account_id: str | None = None,
    from_date: str | None = None,  # ISO 8601
    to_date: str | None = None,
    category: str | None = None,
    merchant: str | None = None,
    limit: int = 100
) -> list[Transaction]:
    """Get transactions with optional filters."""

@mcp.tool()
def get_spending_by_category(
    from_date: str | None = None,
    to_date: str | None = None
) -> dict[str, float]:
    """Get spending breakdown by category for the specified period."""

# ChatGPT Deep Research required tools
@mcp.tool()
def search(query: str) -> list[SearchResult]:
    """Search financial data. Required for ChatGPT Deep Research."""

@mcp.tool()
def fetch(uri: str) -> dict:
    """Fetch detailed information for a resource. Required for ChatGPT Deep Research."""
```

---

## Open Questions

Before proceeding to design, the following questions need to be answered:

### 1. API Access

- [x] Do we have Frollo API credentials? **Yes**
- [ ] Is there a sandbox environment available for development?
- [ ] What scopes/permissions will we need?

### 2. Use Case

- [x] What is the primary use case for this MCP server?
  - **Personal finance queries via ChatGPT** ✓

### 3. Feature Priority

- [x] Which Frollo features should be prioritised?
  - **Account balances** ✓
  - **Budgeting features** ✓
  - Transaction history/analysis (secondary)
  - Provider information (secondary)

### 4. Security Considerations

- [ ] How will OAuth tokens be managed? **Needs further exploration**
- [ ] How will user credentials be stored securely? **Needs further exploration**
- [ ] Are there compliance requirements (CDR regulations)? **Needs further exploration**

### 5. AWS Deployment

- [x] Which AWS region to deploy to? **Dynamic - selected at deployment time**
- [ ] Domain name for the MCP server endpoint?
- [ ] Authentication mechanism for ChatGPT access (OAuth 2.0 / API key / IP allowlist)?
- [ ] Budget constraints for AWS infrastructure?

### 6. ChatGPT Integration

- [x] Do you have ChatGPT Pro/Team/Enterprise/Edu subscription? **Yes**
- [ ] Do you need Deep Research mode support? (Requires `search` and `fetch` tools)

---

## Next Steps

1. **Explore security considerations** - OAuth token management, credential storage, CDR compliance
2. **Finalise remaining open questions** - Domain name, auth mechanism, budget, Deep Research support
3. **Move to Design phase** - Create `02-design.md` (requires user confirmation)
