#!/usr/bin/env python3
"""CDK app for MCP Frollo deployment."""

import aws_cdk as cdk

from stacks.mcp_stack import McpFrolloStack

app = cdk.App()

McpFrolloStack(
    app,
    "McpFrolloStack",
    description="MCP server for Frollo Financial API",
)

app.synth()
