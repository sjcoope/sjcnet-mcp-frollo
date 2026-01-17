"""FastMCP server for Frollo Financial API."""

from mcp.server.fastmcp import FastMCP
from mcp.server.transport_security import TransportSecuritySettings

from mcp_frollo.tools.accounts import get_accounts as _get_accounts


def create_mcp_server() -> FastMCP:
    """Create a fresh MCP server instance for each Lambda invocation."""
    # Disable DNS rebinding protection for Lambda (security handled at API Gateway level)
    transport_security = TransportSecuritySettings(
        enable_dns_rebinding_protection=False,
    )

    mcp = FastMCP(
        name="Frollo Financial",
        instructions="Access Australian Open Banking data via the Frollo API. "
        "Use get_accounts to list all linked bank accounts with balances.",
        stateless_http=True,
        json_response=True,
        transport_security=transport_security,
    )

    @mcp.tool()
    async def get_accounts() -> list[dict]:
        """
        Get all linked bank accounts with current balances.

        Returns a list of accounts including:
        - Account name and number (masked)
        - Account type (transaction, savings, credit card, loan)
        - Current balance and available funds
        - Institution name
        """
        return await _get_accounts()

    return mcp
