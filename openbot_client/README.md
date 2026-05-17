# OpenBot Client

Local execution agent for OpenCloud. Runs on the user's PC.

## Architecture

```
OpenCloud → OpenBot Client → Skill / OpenClaw
```

The Client is the **gatekeeper** for all local execution:
- Only executes cloud-authorized tasks
- Safety Guard before every execution
- No model API keys stored locally
- No billing logic

## Setup

```bash
cd openbot_client
pip install -r requirements.txt
python main.py --setup
```

This stores config at `~/.openbot/client_config.json`.

## Run

```bash
# Continuous polling
python main.py

# One-shot
python main.py --once
```

## Configuration

`~/.openbot/client_config.json`:
```json
{
  "cloud_url": "http://127.0.0.1:8100/api/v1",
  "device_id": "dev_xxxxxxxxxxxx",
  "device_token": "dtok_xxxxxxxxxxxx",
  "poll_interval_seconds": 5
}
```

## Registered Skills (v0.1)

| Skill | Description | Risk Level |
|-------|-------------|------------|
| `screenshot` | Capture screen | low |
| `find_file` | Search files by name | low |
| `send_file` | Copy file to outbox | medium |
| `zip_files` | Pack files into archive | medium |
| `generate_docx` | Create Word document | low |

## Agent Adapters (v0.2+)

`agent_adapters/openclaw_adapter.py` — bridge to OpenClaw local Agent engine.
In v0.1 this is a stub interface.
