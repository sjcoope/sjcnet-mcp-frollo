# Design & Architecture

**Date:** 2026-01-15
**Status:** In Progress
**Phase:** 2 of 5

---

## 1. System Architecture Overview

The MCP server acts as a bridge between ChatGPT and the Frollo Financial API, translating natural language finance queries into API calls and returning structured data.

```mermaid
flowchart LR
    subgraph Client
        A[ChatGPT]
    end

    subgraph AWS
        B[API Gateway]
        C[Lambda Function<br/>MCP Server]
        D[DynamoDB<br/>Token Cache]
        E[Secrets Manager<br/>Credentials]
    end

    subgraph External
        F[Frollo API]
    end

    A <-->|Streamable HTTP| B
    B <--> C
    C <--> D
    C <--> E
    C <-->|OAuth 2.0| F
```

### Key Design Decisions

| Decision | Choice | Rationale |
|----------|--------|-----------|
| **Deployment** | Lambda (primary) | Cost-effective for personal use, scales to zero |
| **Transport** | Streamable HTTP | Stateless, ChatGPT compatible |
| **Token Storage** | DynamoDB | Serverless, low latency, TTL support |
| **Credentials** | Secrets Manager | Secure storage for Frollo OAuth credentials |
| **Fallback** | EC2 | If Lambda cold starts prove problematic |

---

## 2. Component Diagram

```mermaid
flowchart TB
    subgraph MCP Server
        direction TB
        H[Request Handler]
        T[Tool Registry]
        A[Auth Manager]
        FC[Frollo Client]

        H --> T
        T --> FC
        FC --> A
    end

    subgraph Tools
        T1[get_accounts]
        T2[get_balances]
        T3[get_transactions]
        T4[get_spending_by_category]
        T5[search]
        T6[fetch]
    end

    subgraph External Services
        DDB[(DynamoDB)]
        SM[(Secrets Manager)]
        FROLLO[Frollo API]
    end

    T --> Tools
    A --> DDB
    A --> SM
    FC --> FROLLO
```

### Component Responsibilities

| Component | Responsibility |
|-----------|----------------|
| **Request Handler** | Receives MCP requests, routes to appropriate tool |
| **Tool Registry** | Registers and exposes MCP tools to clients |
| **Auth Manager** | Handles OAuth token lifecycle (get, cache, refresh) |
| **Frollo Client** | HTTP client wrapper for Frollo API calls |

---

## 3. Authentication Flows

### 3.1 Frollo API Authentication

The MCP server authenticates with Frollo using OAuth 2.0. Tokens are cached in DynamoDB with TTL.

```mermaid
sequenceDiagram
    participant MCP as MCP Server
    participant DDB as DynamoDB
    participant SM as Secrets Manager
    participant Frollo as Frollo API

    MCP->>DDB: Check for cached token
    alt Token exists and valid
        DDB-->>MCP: Return cached token
    else Token missing or expired
        MCP->>SM: Get OAuth credentials
        SM-->>MCP: client_id, client_secret
        MCP->>Frollo: POST /oauth/token
        Frollo-->>MCP: access_token (30 min TTL)
        MCP->>DDB: Cache token with TTL
    end
    MCP->>Frollo: API request with Bearer token
    Frollo-->>MCP: Response data
```

### 3.2 MCP Endpoint Authentication (ChatGPT → MCP Server)

ChatGPT authenticates with the MCP server via OAuth 2.0 through API Gateway.

```mermaid
sequenceDiagram
    participant User as User
    participant ChatGPT as ChatGPT
    participant Auth as Auth Provider<br/>(Auth0/Cognito)
    participant API as API Gateway
    participant MCP as MCP Server

    User->>ChatGPT: Add MCP Server connector
    ChatGPT->>Auth: OAuth authorization request
    Auth->>User: Login prompt
    User->>Auth: Credentials
    Auth-->>ChatGPT: Authorization code
    ChatGPT->>Auth: Exchange code for token
    Auth-->>ChatGPT: access_token

    Note over ChatGPT,MCP: Subsequent requests
    ChatGPT->>API: MCP request + Bearer token
    API->>API: Validate token
    API->>MCP: Forward request
    MCP-->>API: Response
    API-->>ChatGPT: Response
```

### Authentication Design Decisions

| Aspect | Decision | Notes |
|--------|----------|-------|
| **Auth Provider** | TBD (Auth0 or Cognito) | Both integrate well with API Gateway |
| **Token Validation** | API Gateway authorizer | Offload validation from Lambda |
| **User Context** | Single user | Personal use, no multi-tenancy needed |

---

## 4. Request Flow - Tool Execution

### 4.1 Standard Tool Request (e.g., get_accounts)

```mermaid
sequenceDiagram
    participant ChatGPT
    participant API as API Gateway
    participant Lambda as MCP Server
    participant DDB as DynamoDB
    participant Frollo as Frollo API

    ChatGPT->>API: POST /mcp<br/>{"method": "tools/call", "params": {"name": "get_accounts"}}
    API->>Lambda: Invoke

    Lambda->>DDB: Get cached Frollo token
    DDB-->>Lambda: Token (or miss)

    opt Token refresh needed
        Lambda->>Frollo: POST /oauth/token
        Frollo-->>Lambda: New token
        Lambda->>DDB: Cache token
    end

    Lambda->>Frollo: GET /accounts
    Frollo-->>Lambda: Account data
    Lambda->>Lambda: Transform to MCP response
    Lambda-->>API: MCP Response
    API-->>ChatGPT: Response
```

### 4.2 Deep Research Flow (search → fetch)

```mermaid
sequenceDiagram
    participant ChatGPT
    participant MCP as MCP Server
    participant Frollo as Frollo API

    Note over ChatGPT: User asks: "What subscriptions am I paying for?"

    ChatGPT->>MCP: search("recurring payments subscriptions")
    MCP->>Frollo: GET /transactions?filter=recurring
    Frollo-->>MCP: Transaction list
    MCP->>MCP: Score and rank results
    MCP-->>ChatGPT: SearchResults with URIs

    loop For each relevant result
        ChatGPT->>MCP: fetch("transaction://12345")
        MCP->>Frollo: GET /transactions/12345
        Frollo-->>MCP: Full transaction details
        MCP-->>ChatGPT: Transaction details
    end

    Note over ChatGPT: Synthesize answer from fetched data
```

---

## 5. Tool Design

### 5.1 Core Tools (Priority)

#### get_accounts

```python
@mcp.tool()
async def get_accounts() -> list[Account]:
    """
    Get all linked bank accounts with current balances.

    Returns a list of accounts including:
    - Account name and number (masked)
    - Account type (transaction, savings, credit card, loan)
    - Current balance and available funds
    - Institution name
    """
```

#### get_balances

```python
@mcp.tool()
async def get_balances(
    account_ids: list[str] | None = None
) -> list[Balance]:
    """
    Get current balances for accounts.

    Args:
        account_ids: Optional list of account IDs. If not provided, returns all.

    Returns balance information including:
    - Current balance
    - Available balance
    - Currency
    - Last updated timestamp
    """
```

#### get_transactions

```python
@mcp.tool()
async def get_transactions(
    account_id: str | None = None,
    from_date: str | None = None,
    to_date: str | None = None,
    category: str | None = None,
    merchant: str | None = None,
    min_amount: float | None = None,
    max_amount: float | None = None,
    limit: int = 100
) -> list[Transaction]:
    """
    Get transactions with optional filters.

    Args:
        account_id: Filter by specific account
        from_date: Start date (ISO 8601, default: 30 days ago)
        to_date: End date (ISO 8601, default: today)
        category: Filter by category (e.g., "groceries", "entertainment")
        merchant: Filter by merchant name (partial match)
        min_amount: Minimum transaction amount
        max_amount: Maximum transaction amount
        limit: Max results to return (default: 100, max: 500)
    """
```

#### get_spending_by_category

```python
@mcp.tool()
async def get_spending_by_category(
    from_date: str | None = None,
    to_date: str | None = None,
    account_id: str | None = None
) -> list[CategorySpending]:
    """
    Get spending breakdown by category for budgeting.

    Args:
        from_date: Start date (ISO 8601, default: start of current month)
        to_date: End date (ISO 8601, default: today)
        account_id: Optional filter by account

    Returns spending totals per category, sorted by amount descending.
    """
```

### 5.2 Deep Research Tools

#### search

```python
@mcp.tool()
async def search(
    query: str,
    limit: int = 20
) -> list[SearchResult]:
    """
    Search financial data for ChatGPT Deep Research.

    Searches across:
    - Transaction descriptions and merchants
    - Account names
    - Categories

    Args:
        query: Search query string
        limit: Maximum results (default: 20)

    Returns:
        List of SearchResult with uri, title, snippet, relevance_score
    """
```

**Search Implementation Strategy:**

```mermaid
flowchart TD
    Q[Query: "coffee spending"] --> P[Parse Query]
    P --> S1[Search Transactions<br/>merchant LIKE 'coffee']
    P --> S2[Search Transactions<br/>category = 'cafe']
    P --> S3[Search Transactions<br/>description LIKE 'coffee']

    S1 --> M[Merge & Deduplicate]
    S2 --> M
    S3 --> M

    M --> R[Rank by Relevance]
    R --> L[Limit Results]
    L --> O[Return SearchResults]
```

#### fetch

```python
@mcp.tool()
async def fetch(uri: str) -> dict:
    """
    Fetch detailed information for a resource URI.

    Supported URI schemes:
    - account://{account_id} - Full account details
    - transaction://{transaction_id} - Full transaction details
    - category://{category_name} - Category spending summary

    Args:
        uri: Resource URI from search results

    Returns:
        Full details for the requested resource
    """
```

### 5.3 Tool Summary

| Tool | Priority | Frollo API | Description |
|------|----------|------------|-------------|
| `get_accounts` | High | GET /accounts | List all accounts |
| `get_balances` | High | GET /accounts/balances | Bulk balances |
| `get_transactions` | High | GET /transactions | Transaction list with filters |
| `get_spending_by_category` | High | Derived | Spending aggregation |
| `search` | High | Multiple | Deep Research search |
| `fetch` | High | Multiple | Deep Research fetch |

---

## 6. Data Models

```mermaid
classDiagram
    class Account {
        +str id
        +str name
        +str account_number_masked
        +AccountType account_type
        +str institution_name
        +Balance balance
        +str status
    }

    class Balance {
        +str account_id
        +Decimal current
        +Decimal available
        +str currency
        +datetime updated_at
    }

    class Transaction {
        +str id
        +str account_id
        +Decimal amount
        +str currency
        +str description
        +str merchant_name
        +str category
        +date transaction_date
        +date posted_date
        +TransactionType type
    }

    class CategorySpending {
        +str category
        +Decimal total_amount
        +int transaction_count
        +str period
    }

    class SearchResult {
        +str uri
        +str title
        +str snippet
        +float relevance_score
        +str result_type
    }

    Account --> Balance
    Transaction --> Account
```

### Pydantic Models

```python
from pydantic import BaseModel
from decimal import Decimal
from datetime import date, datetime
from enum import Enum

class AccountType(str, Enum):
    TRANSACTION = "transaction"
    SAVINGS = "savings"
    CREDIT_CARD = "credit_card"
    LOAN = "loan"
    MORTGAGE = "mortgage"
    INVESTMENT = "investment"

class Balance(BaseModel):
    account_id: str
    current: Decimal
    available: Decimal | None
    currency: str = "AUD"
    updated_at: datetime

class Account(BaseModel):
    id: str
    name: str
    account_number_masked: str
    account_type: AccountType
    institution_name: str
    balance: Balance
    status: str

class Transaction(BaseModel):
    id: str
    account_id: str
    amount: Decimal
    currency: str = "AUD"
    description: str
    merchant_name: str | None
    category: str | None
    transaction_date: date
    posted_date: date | None
    type: str  # debit/credit

class CategorySpending(BaseModel):
    category: str
    total_amount: Decimal
    transaction_count: int
    period: str  # e.g., "2026-01"

class SearchResult(BaseModel):
    uri: str
    title: str
    snippet: str
    relevance_score: float
    result_type: str  # account, transaction, category
```

---

## 7. AWS Infrastructure

### 7.1 Lambda Architecture (Primary)

```mermaid
flowchart TB
    subgraph Internet
        ChatGPT[ChatGPT]
    end

    subgraph AWS Region
        subgraph Public
            APIGW[API Gateway<br/>REST API]
        end

        subgraph Private
            Lambda[Lambda Function<br/>Python 3.12]
            DDB[(DynamoDB<br/>token-cache)]
            SM[(Secrets Manager<br/>frollo-credentials)]
        end

        subgraph Monitoring
            CW[CloudWatch<br/>Logs & Metrics]
            Alarm[CloudWatch Alarms]
        end
    end

    subgraph External
        Frollo[Frollo API]
    end

    ChatGPT -->|HTTPS| APIGW
    APIGW -->|Invoke| Lambda
    Lambda -->|Read/Write| DDB
    Lambda -->|Read| SM
    Lambda -->|HTTPS| Frollo
    Lambda -->|Logs| CW
    CW --> Alarm
```

### 7.2 Infrastructure Components

| Component | Service | Configuration |
|-----------|---------|---------------|
| **API Gateway** | REST API | OAuth 2.0 authorizer, throttling |
| **Lambda** | Python 3.12 | 256MB memory, 30s timeout |
| **DynamoDB** | On-demand | TTL enabled, single table |
| **Secrets Manager** | Standard | Frollo OAuth credentials |
| **CloudWatch** | Logs + Metrics | 7-day retention |

### 7.3 DynamoDB Schema

**Table: mcp-frollo-cache**

| Attribute | Type | Description |
|-----------|------|-------------|
| `pk` | String (Partition Key) | Key identifier (e.g., "frollo_token") |
| `value` | String | Cached value (encrypted token) |
| `ttl` | Number | Unix timestamp for expiry |
| `created_at` | String | ISO timestamp |

### 7.4 EC2 Fallback Architecture

If Lambda cold starts are problematic:

```mermaid
flowchart TB
    subgraph Internet
        ChatGPT[ChatGPT]
    end

    subgraph AWS Region
        subgraph Public Subnet
            ALB[Application Load Balancer]
            EC2[EC2 t3.small<br/>Python + Uvicorn]
        end

        subgraph Private
            SM[(Secrets Manager)]
        end
    end

    subgraph External
        Frollo[Frollo API]
    end

    ChatGPT -->|HTTPS| ALB
    ALB --> EC2
    EC2 -->|Read| SM
    EC2 -->|HTTPS| Frollo
```

EC2 simplification: tokens can be cached in-memory (no DynamoDB needed).

---

## 8. Security Design

### 8.1 Security Layers

```mermaid
flowchart TD
    subgraph Layer 1: Edge
        WAF[AWS WAF<br/>Rate limiting, IP filtering]
    end

    subgraph Layer 2: Authentication
        AUTH[API Gateway Authorizer<br/>OAuth 2.0 token validation]
    end

    subgraph Layer 3: Transport
        TLS[TLS 1.3<br/>HTTPS only]
    end

    subgraph Layer 4: Application
        VAL[Input Validation<br/>Pydantic models]
        READONLY[Read-only Operations<br/>No mutations]
    end

    subgraph Layer 5: Secrets
        SM[Secrets Manager<br/>Encrypted at rest]
        DDB[DynamoDB<br/>Encrypted tokens]
    end

    WAF --> AUTH --> TLS --> VAL --> READONLY
    VAL --> SM
    VAL --> DDB
```

### 8.2 Security Controls

| Threat | Mitigation |
|--------|------------|
| **Unauthorized access** | OAuth 2.0 + API Gateway authorizer |
| **DDoS / Abuse** | API Gateway throttling, WAF rate limits |
| **Token theft** | Tokens encrypted in DynamoDB, short TTL (30 min) |
| **Credential exposure** | Secrets Manager, no credentials in code |
| **Injection attacks** | Pydantic validation, parameterised queries |
| **Data exposure** | Read-only tools, no PII in logs |

### 8.3 CDR Compliance Considerations

As a downstream consumer of Frollo's CDR data:

| Requirement | Approach |
|-------------|----------|
| **Data minimisation** | Only request/store data needed for tools |
| **Consent** | User controls via Frollo Link (out of scope) |
| **Audit logging** | CloudWatch logs with request IDs |
| **Data retention** | No persistent storage of financial data |

---

## 9. Open Design Questions

| Question | Options | Recommendation |
|----------|---------|----------------|
| **Auth Provider** | Auth0, Cognito, Custom | Auth0 (simpler ChatGPT integration) |
| **Search Implementation** | Simple text match, Fuzzy search, Vector search | Start with simple text match |
| **Error Handling** | Return errors to ChatGPT, Retry silently | Return structured errors |
| **Caching** | Cache Frollo responses? | No - always fetch fresh data |

---

## 10. Next Steps

1. **Finalise auth provider choice** - Auth0 vs Cognito
2. **Review with user** - Confirm design meets requirements
3. **Move to Implementation Planning** - Create `03-implementation-plan.md`
