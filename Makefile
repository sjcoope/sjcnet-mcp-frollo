# MCP Frollo Makefile
# Run 'make help' for available targets

.PHONY: help install lint test synth diff deploy destroy logs invoke test-endpoint describe update-config

# Load environment variables from .makefile.env if it exists
-include .makefile.env
export

# Default AWS region (override with AWS_REGION env var)
AWS_REGION ?= ap-southeast-2
STACK_NAME ?= McpFrolloStack

#---------------------------------------------------------------------------
# Help
#---------------------------------------------------------------------------

help:
	@echo "MCP Frollo - Available targets:"
	@echo ""
	@echo "Development:"
	@echo "  install        Install dependencies with uv"
	@echo "  lint           Run ruff linting"
	@echo "  test           Run pytest"
	@echo ""
	@echo "CDK Deployment:"
	@echo "  synth          Generate CloudFormation template"
	@echo "  diff           Preview infrastructure changes"
	@echo "  deploy         Deploy stack (auto-updates config)"
	@echo "  destroy        Tear down stack"
	@echo ""
	@echo "Testing & Debugging:"
	@echo "  logs           Stream Lambda CloudWatch logs"
	@echo "  invoke         Invoke Lambda with test payload"
	@echo "  test-endpoint  Test the MCP endpoint"
	@echo "  describe       Show current deployment info"
	@echo ""
	@echo "Configuration:"
	@echo "  update-config  Fetch stack outputs and update .makefile.env"

#---------------------------------------------------------------------------
# Development
#---------------------------------------------------------------------------

install:
	uv sync

lint:
	uv run ruff check src/

test:
	uv run pytest

#---------------------------------------------------------------------------
# CDK Deployment
#---------------------------------------------------------------------------

synth:
	cd infra && cdk synth

diff:
	cd infra && cdk diff

deploy:
	cd infra && cdk deploy --require-approval never
	@echo ""
	@echo "Updating local config..."
	@$(MAKE) update-config

destroy:
	cd infra && cdk destroy

#---------------------------------------------------------------------------
# Testing & Debugging
#---------------------------------------------------------------------------

# Stream Lambda logs in real-time
logs:
ifndef LAMBDA_FUNCTION_NAME
	@echo "Error: LAMBDA_FUNCTION_NAME not set. Run 'make update-config' first."
	@exit 1
endif
	aws logs tail /aws/lambda/$(LAMBDA_FUNCTION_NAME) --follow --region $(AWS_REGION)

# Invoke Lambda directly with a test MCP initialize request
invoke:
ifndef LAMBDA_FUNCTION_NAME
	@echo "Error: LAMBDA_FUNCTION_NAME not set. Run 'make update-config' first."
	@exit 1
endif
	aws lambda invoke \
		--function-name $(LAMBDA_FUNCTION_NAME) \
		--region $(AWS_REGION) \
		--payload '{"version": "2.0", "rawPath": "/mcp", "rawQueryString": "", "headers": {"host": "test.lambda-url.ap-southeast-2.on.aws", "content-type": "application/json", "accept": "application/json"}, "requestContext": {"accountId": "anonymous", "apiId": "test", "domainName": "test.lambda-url.ap-southeast-2.on.aws", "domainPrefix": "test", "http": {"method": "POST", "path": "/mcp", "protocol": "HTTP/1.1", "sourceIp": "127.0.0.1", "userAgent": "curl/test"}, "requestId": "test-request-id", "routeKey": "$$default", "stage": "$$default", "time": "01/Jan/2024:00:00:00 +0000", "timeEpoch": 1704067200}, "body": "{\"jsonrpc\": \"2.0\", \"id\": 1, \"method\": \"initialize\", \"params\": {\"protocolVersion\": \"2024-11-05\", \"capabilities\": {}, \"clientInfo\": {\"name\": \"test\", \"version\": \"1.0\"}}}", "isBase64Encoded": false}' \
		--cli-binary-format raw-in-base64-out \
		/dev/stdout

# Test the MCP endpoint via Function URL
test-endpoint:
ifndef FUNCTION_URL
	@echo "Error: FUNCTION_URL not set. Run 'make update-config' first."
	@exit 1
endif
	@echo "Testing Function URL: $(FUNCTION_URL)mcp"
	curl -s -X POST "$(FUNCTION_URL)mcp" \
		-H "Content-Type: application/json" \
		-H "Accept: application/json" \
		-d '{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2024-11-05", "capabilities": {}, "clientInfo": {"name": "test", "version": "1.0"}}}'

# Show current deployment info
describe:
	@echo "Current deployment configuration:"
	@echo ""
	@echo "Stack Name:      $(STACK_NAME)"
	@echo "AWS Region:      $(AWS_REGION)"
	@echo "Lambda Function: $(LAMBDA_FUNCTION_NAME)"
	@echo "Function URL:    $(FUNCTION_URL)"
	@echo "API Gateway URL: $(API_GATEWAY_URL)"
	@echo ""
	@if [ -z "$(LAMBDA_FUNCTION_NAME)" ]; then \
		echo "Warning: Config not loaded. Run 'make update-config' after deployment."; \
	fi

#---------------------------------------------------------------------------
# Configuration
#---------------------------------------------------------------------------

# Fetch stack outputs and save to .makefile.env
update-config:
	@echo "Fetching stack outputs from $(STACK_NAME)..."
	@aws cloudformation describe-stacks \
		--stack-name $(STACK_NAME) \
		--region $(AWS_REGION) \
		--query 'Stacks[0].Outputs' \
		--output json > /tmp/stack-outputs.json 2>/dev/null || \
		(echo "Error: Could not fetch stack outputs. Is the stack deployed?" && exit 1)
	@echo "# Auto-generated by 'make update-config'" > .makefile.env
	@echo "# Do not edit manually - values will be overwritten on next update" >> .makefile.env
	@echo "" >> .makefile.env
	@echo "LAMBDA_FUNCTION_NAME=$$(cat /tmp/stack-outputs.json | python3 -c "import sys,json; outputs={o['OutputKey']:o['OutputValue'] for o in json.load(sys.stdin)}; print(outputs.get('LambdaFunctionName',''))")" >> .makefile.env
	@echo "FUNCTION_URL=$$(cat /tmp/stack-outputs.json | python3 -c "import sys,json; outputs={o['OutputKey']:o['OutputValue'] for o in json.load(sys.stdin)}; print(outputs.get('FunctionUrl',''))")" >> .makefile.env
	@echo "API_GATEWAY_URL=$$(cat /tmp/stack-outputs.json | python3 -c "import sys,json; outputs={o['OutputKey']:o['OutputValue'] for o in json.load(sys.stdin)}; print(outputs.get('ApiGatewayUrl',''))")" >> .makefile.env
	@rm /tmp/stack-outputs.json
	@echo "Config saved to .makefile.env"
	@echo ""
	@cat .makefile.env
