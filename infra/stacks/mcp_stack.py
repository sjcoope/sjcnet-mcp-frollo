"""CDK stack for MCP Frollo Lambda and API Gateway."""

from pathlib import Path

from aws_cdk import (
    BundlingOptions,
    CfnOutput,
    Duration,
    Stack,
    aws_apigateway as apigw,
    aws_lambda as lambda_,
)
from constructs import Construct


class McpFrolloStack(Stack):
    """Stack containing Lambda function and API Gateway for MCP server."""

    def __init__(self, scope: Construct, construct_id: str, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        # Path to the Lambda code (src directory)
        src_path = Path(__file__).parent.parent.parent / "src"

        # Lambda function with local bundling (no Docker required)
        mcp_lambda = lambda_.Function(
            self,
            "McpFrolloFunction",
            runtime=lambda_.Runtime.PYTHON_3_12,
            architecture=lambda_.Architecture.ARM_64,
            handler="mcp_frollo.handler.handler",
            code=lambda_.Code.from_asset(
                str(src_path),
                bundling=BundlingOptions(
                    image=lambda_.Runtime.PYTHON_3_12.bundling_image,
                    command=[
                        "bash", "-c",
                        "pip install -r requirements.txt -t /asset-output && cp -r . /asset-output/",
                    ],
                ),
            ),
            timeout=Duration.seconds(30),
            memory_size=256,
            description="MCP server for Frollo Financial API",
        )

        # Lambda Function URL (simpler alternative to API Gateway)
        function_url = mcp_lambda.add_function_url(
            auth_type=lambda_.FunctionUrlAuthType.NONE,  # TODO: Add auth for production
            cors=lambda_.FunctionUrlCorsOptions(
                allowed_origins=["*"],
                allowed_methods=[lambda_.HttpMethod.ALL],
                allowed_headers=["*"],
            ),
        )

        # API Gateway REST API
        api = apigw.RestApi(
            self,
            "McpFrolloApi",
            rest_api_name="MCP Frollo API",
            description="API Gateway for MCP Frollo server",
            deploy_options=apigw.StageOptions(
                stage_name="prod",
                throttling_rate_limit=10,
                throttling_burst_limit=20,
            ),
        )

        # /mcp resource with POST and GET methods
        mcp_resource = api.root.add_resource("mcp")
        mcp_integration = apigw.LambdaIntegration(mcp_lambda)
        mcp_resource.add_method("POST", mcp_integration)
        mcp_resource.add_method("GET", mcp_integration)

        # Also handle /mcp/* for MCP protocol paths
        mcp_resource.add_proxy(
            any_method=True,
            default_integration=mcp_integration,
        )

        # Outputs
        CfnOutput(
            self,
            "FunctionUrl",
            value=function_url.url,
            description="Lambda Function URL (direct access)",
        )

        CfnOutput(
            self,
            "ApiGatewayUrl",
            value=f"{api.url}mcp",
            description="API Gateway URL for MCP endpoint",
        )

        CfnOutput(
            self,
            "LambdaFunctionName",
            value=mcp_lambda.function_name,
            description="Lambda function name",
        )
