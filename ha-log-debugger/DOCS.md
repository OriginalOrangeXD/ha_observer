# HA Log Debugger

AI-powered debugging assistant for Home Assistant addon logs using Claude.

## Overview

HA Log Debugger monitors your Home Assistant addon logs and uses Anthropic's Claude AI to help you debug issues. The addon requires human approval before any logs are sent to the AI, ensuring you maintain control over your data.

## Features

- **Log Collection**: View logs from all installed Home Assistant addons
- **AI Analysis**: Send logs to Claude for intelligent debugging suggestions
- **Human Approval**: All requests require explicit approval before sending data
- **Privacy-First**: No automatic data collection or sending
- **Clean Interface**: Modern web UI accessible through Home Assistant's Ingress

## Setup

### 1. Install the Addon

Add this repository to your Home Assistant addon store, then install "HA Log Debugger".

### 2. Configure API Key

You'll need an Anthropic API key to use the AI debugging features:

1. Visit [console.anthropic.com](https://console.anthropic.com)
2. Create an account or sign in
3. Navigate to "API Keys"
4. Create a new API key
5. Add the key to the addon configuration:

```yaml
anthropic_api_key: "sk-ant-..."
```

### 3. Configure Options

| Option | Description | Default |
|--------|-------------|---------|
| `anthropic_api_key` | Your Anthropic API key | Required |
| `auto_collect_interval` | Interval for auto-collection (seconds) | 300 |
| `log_lines_to_fetch` | Default number of log lines to fetch | 500 |
| `monitored_addons` | List of addon slugs to monitor | [] |
| `debug_mode` | Enable debug logging | false |

## Usage

### Viewing Addon Logs

1. Open the addon from the sidebar (or navigate to the addon and click "OPEN WEB UI")
2. Click on any addon card to view its logs
3. Use the dropdown to adjust the number of log lines displayed

### Creating a Debug Request

1. Navigate to an addon's log page
2. Describe the issue you're experiencing
3. Optionally add additional context
4. Click "Create Debug Request"

### Approving Requests

1. Review the logs that will be sent
2. If satisfied, click "Approve and Send to Claude"
3. Wait for the analysis to complete
4. Review the AI's suggestions

### Privacy Considerations

- Logs are only sent when you explicitly approve a request
- Review the log content before approving
- Consider redacting sensitive information from error descriptions
- API keys and tokens in logs should be rotated after debugging

## Troubleshooting

### "API not configured"

Make sure you've added your Anthropic API key in the addon configuration.

### "Addon not found"

The addon may not have proper Supervisor API access. Check that `hassio_api: true` and `hassio_role: manager` are set in the addon config.

### Empty addon list

Ensure the addon has started successfully and check the addon logs for errors.

## API Endpoints

The addon exposes several API endpoints for advanced users:

- `GET /api/addons` - List all addons
- `GET /api/addon/<slug>/logs` - Get logs for an addon
- `POST /api/debug-request` - Create a debug request
- `POST /api/request/<id>/approve` - Approve a request
- `POST /api/request/<id>/reject` - Reject a request
- `GET /api/health` - Health check

## Support

For issues and feature requests, please visit the [GitHub repository](https://github.com/OriginalOrangeXD/ha_observer).
