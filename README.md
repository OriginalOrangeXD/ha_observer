# HA Log Debugger

A Home Assistant addon that monitors addon logs and uses Claude AI for intelligent debugging assistance.

## Features

- View logs from all installed Home Assistant addons
- Create debug requests with descriptions of issues
- Human approval required before sending any data to AI
- AI-powered analysis and debugging suggestions using Claude
- Clean, modern web interface with Ingress support

## Installation

### Add Repository

1. Navigate to **Settings** → **Add-ons** → **Add-on Store**
2. Click the three dots menu (⋮) → **Repositories**
3. Add this repository URL: `https://github.com/OriginalOrangeXD/ha_observer`
4. Click **Add** → **Close**

### Install Addon

1. Find "HA Log Debugger" in the addon store
2. Click **Install**
3. Configure your Anthropic API key in the **Configuration** tab
4. Start the addon
5. Enable "Show in sidebar" for easy access

## Configuration

```yaml
anthropic_api_key: "sk-ant-your-api-key"
auto_collect_interval: 300
log_lines_to_fetch: 500
monitored_addons: []
debug_mode: false
```

### Getting an API Key

1. Visit [console.anthropic.com](https://console.anthropic.com)
2. Sign up or log in
3. Go to **API Keys**
4. Create a new key
5. Copy and paste into addon configuration

## Usage

1. Open **HA Log Debugger** from the sidebar
2. Click on any addon to view its logs
3. Describe your issue and click **Create Debug Request**
4. Review the logs and click **Approve** to send to Claude
5. Read the AI analysis and follow the debugging suggestions

## Privacy

- No data is sent without explicit human approval
- Review all logs before approving
- Logs are sent to Anthropic's API only when approved
- Consider rotating any exposed credentials after debugging

## Architecture

```
ha-log-debugger/
├── config.yaml          # Addon configuration
├── Dockerfile           # Container build
├── build.yaml           # Build configuration
├── rootfs/
│   ├── etc/services.d/  # Service scripts
│   └── opt/ha-log-debugger/
│       ├── app.py           # Flask application
│       ├── log_collector.py # Supervisor API client
│       ├── claude_client.py # Anthropic API client
│       ├── storage.py       # Request persistence
│       ├── templates/       # Web UI templates
│       └── static/          # CSS and JavaScript
```

## License

MIT License - see LICENSE file for details.
