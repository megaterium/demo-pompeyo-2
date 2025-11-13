# DemoPompeyo2Fn

Get 7-day weather forecast for any city using the free Open-Meteo API.

## Overview

This is a Chask organization-specific Lambda function that provides weather forecasts for cities worldwide.

## Configuration

- **Runtime**: python3.12
- **Handler**: handler.lambda_handler
- **Timeout**: 120s
- **Memory**: 256MB
- **Layers**: {{ cookiecutter.layers }}

## Parameters

### Required

- **city** (string): City name to get weather forecast for (e.g., "London", "New York", "Tokyo")

## Environment Variables

Configure environment variables in `manifest.yml`:

```yaml
function:
  environment:
    BASE_DOMAIN: your-domain.ngrok-free.app  # Required for orchestrator communication
```

**Important:**
- `BASE_DOMAIN` is required if your Lambda sends responses to the orchestrator via Kafka
- Use domain name only (no `https://` prefix)
- For local development with ngrok: Set to your ngrok domain
- See INSTRUCTIONS.md for detailed documentation

## Project Structure

```
DemoPompeyo2Fn/
├── manifest.yml          # Function configuration
├── src/
│   ├── handler.py        # ⚠️ Infrastructure code (DO NOT MODIFY)
│   └── backend/
│       ├── __init__.py
│       └── function_logic.py  # ✏️ Your business logic (MODIFY THIS)
├── README.md             # This file
├── INSTRUCTIONS.md       # AI agent documentation
└── .gitignore
```

## Architecture

### Handler Pattern

This function uses a **resilient handler pattern** that separates infrastructure code from business logic:

**handler.py** (Infrastructure - DO NOT MODIFY):
- Parses Lambda events
- Handles errors and edge cases
- **Guarantees agent liberation** via finally block
- Sends error responses automatically

**backend/function_logic.py** (Your Code - MODIFY THIS):
- Contains `FunctionBackend` class
- Implement `process_request()` method
- Extract parameters and call APIs
- Return results as strings

### Example Implementation

This function fetches weather data using the Open-Meteo API:

1. **Geocoding**: Converts city name to coordinates
2. **Weather API**: Fetches 7-day forecast for those coordinates
3. **Formatting**: Returns formatted weather data with:
   - Daily high/low temperatures (°C)
   - Weather conditions (clear, cloudy, rain, etc.)
   - Precipitation amounts (mm)

**API Features:**
- ✅ No API key required
- ✅ Completely free
- ✅ 7-day forecast
- ✅ Global coverage

**Benefits:**
- ✅ Clean separation of concerns
- ✅ Agent never gets stuck (guaranteed liberation)
- ✅ Automatic error handling
- ✅ Simple developer interface

## Local Development

### Prerequisites

- Python python3.12 or higher
- AWS CLI configured
- SAM CLI (for local testing)

### Testing Locally

```bash
# Install dependencies (if any)
pip install -r requirements.txt

# Test with SAM CLI
sam local invoke -e event.json
```

Example `event.json`:
```json
{
  "organization_id": "test-org-uuid",
  "params": {
    "city": "London"
  },
  "access_token": "test-token"
}
```

## Deployment

### Via Chask CLI

```bash
# First time setup
chask setup

# Deploy function
chask function publish
```

This will:
1. Validate manifest.yml
2. Build Lambda function with SAM CLI
3. Deploy to AWS with CloudFormation
4. Register function in Chask database
5. Assign to your organization

### Manual Deployment

For advanced use cases, you can deploy manually using SAM CLI:

```bash
sam build
sam deploy --guided
```

## Usage

Once deployed, this function can be invoked by the Chask orchestrator when:
- An agent needs to call an organization-specific function
- The function name matches "DemoPompeyo2Fn"
- The request comes from your organization

## Built-in Layers

This function includes Chask's built-in layers:

- **foundationMinimal**: Core utilities, database access, S3 helpers
- **foundationApi**: Chask API client, request helpers

## Environment Variables

### Automatic Environment Variables

The following environment variables are automatically set by Chask:

- `MODE`: Environment mode (LOCAL, DEVELOPMENT, PRODUCTION)
- `AWS_REGION`: AWS region (default: us-east-1)

### Custom Environment Variables

You can set custom environment variables in `manifest.yml`:

```yaml
function:
  name: MyFunctionFn

  # Environment variables
  environment:
    BASE_DOMAIN: your-domain.ngrok-free.app  # Domain only, no https://
    CUSTOM_VAR: some_value
```

#### BASE_DOMAIN (Required for API Communication)

**IMPORTANT:** If your Lambda function needs to send responses back to the orchestrator via Kafka (which is almost always the case), you MUST set `BASE_DOMAIN`.

```yaml
# manifest.yml
environment:
  BASE_DOMAIN: merry-poodle-great.ngrok-free.app
```

**Key Points:**
- **Do NOT include `https://`** - Only the domain name
- The `foundationApi` layer automatically adds `https://` prefix
- Used by `orchestrator_api_manager.call()` to reach the orchestrator API

**When to set BASE_DOMAIN:**
- **Local development with ngrok**: Set to your ngrok domain
- **Development environment**: Set to dev API domain (or leave unset to use defaults)
- **Production**: Usually not needed (uses production defaults)

**Example in handler:**
```python
# This uses BASE_DOMAIN environment variable internally
orchestrator_api_manager.call(
    "forward_oe_to_kafka",
    orchestration_event=response_event.model_dump(),
    topic="orchestrator",
    access_token=access_token,
    organization_id=org_id,
)
```

## Security

- Function is scoped to your organization via IAM policies
- Has access to organization secrets in AWS Secrets Manager:
  `arn:aws:secretsmanager:*:*:secret:chask/org/<your-org-id>/*`
- Uses Chask API tokens for authentication

## Monitoring

View Lambda execution logs in:
- AWS CloudWatch Logs: `/aws/lambda/DemoPompeyo2Fn`
- Chask dashboard: Organization → Functions → DemoPompeyo2Fn

## Troubleshooting

### Function not found

Ensure the function is deployed and assigned to your organization:
```bash
chask function publish
```

### Timeout errors

Increase timeout in `manifest.yml`:
```yaml
function:
  timeout: 300  # Up to 900 seconds (15 minutes)
```

### Memory errors

Increase memory in `manifest.yml`:
```yaml
function:
  memory_size: 1024  # Up to 10240 MB
```

## Development

### Adding Dependencies

1. Create `requirements.txt` in project root
2. List your dependencies:
   ```
   requests>=2.31.0
   pandas>=2.0.0
   ```
3. Rebuild and deploy

### Adding Custom Layers

To include custom Lambda layers:

1. Create layer directory:
   ```bash
   mkdir -p layers/custom_layer/python
   pip install -t layers/custom_layer/python <package>
   ```

2. Update `manifest.yml`:
   ```yaml
   function:
     layers:
       - foundationMinimal
       - foundationApi
       - custom/custom_layer  # Your custom layer
   ```

## Lambda Layers Best Practices

### Avoid Heavy Dependencies

⚠️ **Avoid heavy scientific packages** (pandas, numpy, scipy) as they cause build issues in Lambda layers.

**Use lightweight alternatives instead**:
- ✅ `openpyxl` for Excel files (instead of pandas)
- ✅ `requests` for HTTP requests
- ✅ `python-dateutil` for date handling (instead of pandas)

### Creating Layers Correctly

```bash
# 1. Create layer structure
mkdir -p layers/your_layer_name/python

# 2. Install with correct platform targeting
pip install --platform manylinux2014_x86_64 \
  --target=layers/your_layer_name/python \
  --python-version 3.12 \
  --only-binary=:all: \
  --upgrade \
  package1 package2 package3

# 3. Clean up unnecessary files
find layers/ -type d -name "tests" -exec rm -rf {} + 2>/dev/null || true
find layers/ -name "*.pyc" -delete
find layers/ -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
find layers/ -name "meson.build" -delete
find layers/ -name "setup.py" -delete
find layers/ -name "pyproject.toml" -delete

# 4. Update manifest.yml
# Add: - custom/your_layer_name
```

### Layer Size Guidelines

- ✅ Keep layers < 10 MB for fast cold starts
- ⚠️ Layers 10-50 MB are acceptable but slower
- ❌ Avoid layers > 50 MB (causes deployment issues)

### Verify Layer Before Publishing

```bash
# Check layer size
du -sh layers/your_layer_name/

# Check dependencies are included
ls layers/your_layer_name/python/

# Test imports locally (Python 3.12)
python3.12 -c "import sys; sys.path.insert(0, 'layers/your_layer_name/python'); import your_package"
```

## Support

For issues or questions:
1. Check Chask documentation: https://docs.chask.io
2. Contact Chask support
3. File an issue in this repository

## License

Proprietary - Organization-specific Chask function
