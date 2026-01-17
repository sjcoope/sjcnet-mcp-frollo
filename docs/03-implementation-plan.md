# Implementation Plan

**Date:** 2026-01-15
**Status:** Complete
**Phase:** 3 of 5

---

## Approach

**Start small, deploy early, iterate.**

Build a minimal proof of concept that validates the Lambda + ChatGPT workflow before adding complexity. Each milestone produces a deployable, testable artifact.

---

## Milestones Overview

```
┌─────────────────────────────────────────────────────────────────────┐
│  Milestone 1: Lambda + API Gateway (mock data)                      │
│  ✓ Validates: Lambda deployment, Streamable HTTP, FastMCP runtime   │
└─────────────────────────────────────────────────────────────────────┘
                                  │
                                  ▼
┌─────────────────────────────────────────────────────────────────────┐
│  Milestone 2: ChatGPT Connection                                    │
│  ✓ Validates: MCP protocol, tool discovery, response format         │
└─────────────────────────────────────────────────────────────────────┘
                                  │
                                  ▼
┌─────────────────────────────────────────────────────────────────────┐
│  Milestone 3: Frollo API Integration                                │
│  ✓ Validates: Real API calls, data transformation, auth flow        │
└─────────────────────────────────────────────────────────────────────┘
                                  │
                                  ▼
┌─────────────────────────────────────────────────────────────────────┐
│  Milestone 4: Production Hardening                                  │
│  ✓ Validates: OAuth, token caching, security, all tools             │
└─────────────────────────────────────────────────────────────────────┘
```

---

## Milestone 1: Lambda + API Gateway (Mock Data)

**Goal:** Deploy MCP server to Lambda, returning mock data

### Tasks

| # | Task | Details | Status |
|---|------|---------|--------|
| 1.1 | Project setup | `pyproject.toml`, src structure, dependencies | ✓ Done |
| 1.2 | Create MCP server | FastMCP with `get_accounts` tool (mock data) | ✓ Done |
| 1.3 | Lambda handler | Wrap FastMCP for Lambda + Streamable HTTP | ✓ Done |
| 1.4 | CDK infrastructure | Lambda + API Gateway via AWS CDK | ✓ Done |
| 1.5 | Deploy to AWS | `cdk deploy` to target account/region | Pending |
| 1.6 | Test endpoint | Verify MCP protocol works via curl/httpie | Pending |

### Deliverables

- Lambda function deployed
- API Gateway endpoint returning MCP responses
- `get_accounts` returns mock account data

### Technical Details

**Project Structure:**
```
mcp-frollo/
├── src/
│   └── mcp_frollo/
│       ├── __init__.py
│       ├── server.py      # FastMCP server definition
│       ├── handler.py     # Lambda entry point
│       ├── models.py      # Pydantic models
│       └── tools/
│           └── accounts.py
├── infra/
│   ├── app.py             # CDK app entry point
│   ├── cdk.json           # CDK config
│   ├── requirements.txt   # CDK dependencies
│   └── stacks/
│       └── mcp_stack.py   # Lambda + API Gateway stack
└── pyproject.toml
```

**Dependencies:**
```toml
[project]
dependencies = [
    "mcp>=1.25.0",
    "mangum>=0.17.0",      # ASGI adapter for Lambda
]
```

**Mock Response Example:**
```json
{
  "accounts": [
    {
      "id": "acc-001",
      "name": "Everyday Account",
      "account_number_masked": "****1234",
      "account_type": "transaction",
      "institution_name": "Mock Bank",
      "balance": {
        "current": 1250.00,
        "available": 1200.00,
        "currency": "AUD"
      }
    }
  ]
}
```

---

## Milestone 2: ChatGPT Connection

**Goal:** Connect ChatGPT to the deployed MCP server

### Tasks

| # | Task | Details |
|---|------|---------|
| 2.1 | Configure API Gateway | Ensure HTTPS, CORS if needed |
| 2.2 | Add basic auth | API key via API Gateway (temporary) |
| 2.3 | Register in ChatGPT | Add MCP server as connector |
| 2.4 | Test tool discovery | Verify ChatGPT sees `get_accounts` |
| 2.5 | Test tool execution | Ask ChatGPT to list accounts |

### Deliverables

- ChatGPT successfully calls `get_accounts`
- Mock account data displayed in ChatGPT response

### ChatGPT Setup Steps

1. ChatGPT Settings → Developer Mode → Enable
2. Add Connector → MCP Server
3. Enter endpoint URL: `https://{api-id}.execute-api.{region}.amazonaws.com/prod/mcp`
4. Configure authentication (API key)
5. Test with: "What bank accounts do I have?"

---

## Milestone 3: Frollo API Integration

**Goal:** Replace mock data with real Frollo API calls

### Tasks

| # | Task | Details |
|---|------|---------|
| 3.1 | Create Frollo client | HTTP client for Frollo API |
| 3.2 | Implement auth | OAuth token retrieval (hardcoded creds initially) |
| 3.3 | Map API responses | Transform Frollo response to our models |
| 3.4 | Update get_accounts | Call real Frollo API |
| 3.5 | Store credentials | Move creds to Secrets Manager |
| 3.6 | Test end-to-end | Verify real data in ChatGPT |

### Deliverables

- Real account data from Frollo displayed in ChatGPT
- Credentials stored securely in Secrets Manager

### Frollo API Integration

**Endpoints to implement:**
```
GET /api/v2/accounts
Authorization: Bearer {access_token}
```

**Token retrieval:**
```
POST /oauth/token
Content-Type: application/x-www-form-urlencoded

grant_type=password
client_id={client_id}
username={username}
password={password}
scope=offline_access
```

---

## Milestone 4: Production Hardening

**Goal:** Add remaining tools, proper auth, and monitoring

### Tasks

| # | Task | Details |
|---|------|---------|
| 4.1 | DynamoDB token cache | Cache Frollo tokens with TTL |
| 4.2 | OAuth for ChatGPT | Auth0/Cognito integration |
| 4.3 | Add remaining tools | get_balances, get_transactions, get_spending_by_category |
| 4.4 | Add Deep Research | search and fetch tools |
| 4.5 | Error handling | Structured errors, retries |
| 4.6 | Monitoring | CloudWatch logs, alarms |
| 4.7 | Security review | WAF rules, input validation |

### Deliverables

- All 6 tools working
- OAuth authentication for ChatGPT
- Token caching in DynamoDB
- CloudWatch monitoring

---

## Deferred Items

Items explicitly out of scope for initial implementation:

| Item | Reason | When to Add |
|------|--------|-------------|
| Multi-user support | Not needed for personal use | If requirements change |
| Local development server | User preference | Never (Lambda-only) |
| Rate limiting | Low usage expected | If abuse detected |

---

## Dependencies & Prerequisites

### AWS Resources Needed

| Resource | Purpose | Setup |
|----------|---------|-------|
| AWS Account | Deployment | Existing |
| IAM User/Role | Deployment permissions | Create with Lambda, API GW, Secrets Manager, DynamoDB access |
| API Gateway | HTTP endpoint | Created in Milestone 1 |
| Lambda | Compute | Created in Milestone 1 |
| Secrets Manager | Frollo credentials | Created in Milestone 3 |
| DynamoDB | Token cache | Created in Milestone 4 |

### Frollo Requirements

| Requirement | Status |
|-------------|--------|
| API credentials | ✓ User has access |
| Sandbox environment | TBD - check if available |
| Required scopes | TBD - document when known |

### ChatGPT Requirements

| Requirement | Status |
|-------------|--------|
| Pro/Team/Enterprise subscription | ✓ User confirmed |
| Developer Mode enabled | To be enabled |

---

## Risk Register

| Risk | Impact | Mitigation |
|------|--------|------------|
| FastMCP doesn't work in Lambda | High | Test early in M1, fallback to raw MCP implementation |
| Mangum ASGI adapter issues | Medium | Alternative: AWS Lambda Web Adapter |
| ChatGPT MCP protocol changes | Medium | Pin MCP spec version, monitor updates |
| Frollo API rate limits | Low | Implement caching, respect limits |

---

## Success Criteria

### Milestone 1 Complete When:
- [ ] Lambda deployed and responding to HTTP requests
- [ ] MCP protocol handshake works
- [ ] `get_accounts` returns mock data

### Milestone 2 Complete When:
- [ ] ChatGPT connects to MCP server
- [ ] ChatGPT discovers `get_accounts` tool
- [ ] Can ask "What accounts do I have?" and get mock response

### Milestone 3 Complete When:
- [ ] Real Frollo account data returned
- [ ] Credentials stored in Secrets Manager
- [ ] End-to-end flow works with real data

### Milestone 4 Complete When:
- [ ] All 6 tools implemented and working
- [ ] OAuth authentication for ChatGPT
- [ ] Token caching operational
- [ ] Monitoring in place

---

## Next Steps

1. **User confirms plan** - Review milestones and approach
2. **Move to Execution phase** - Begin Milestone 1 implementation
