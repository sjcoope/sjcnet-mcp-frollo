"""AWS Lambda handler for MCP server."""

from mangum import Mangum

from mcp_frollo.server import create_mcp_server


def handler(event, context):
    """Lambda handler that creates a fresh MCP app for each invocation."""
    mcp = create_mcp_server()
    app = mcp.streamable_http_app()
    mangum_handler = Mangum(app, lifespan="on")
    return mangum_handler(event, context)
