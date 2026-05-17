"""Agent adapters — bridges to local AI agent execution engines.

OpenCloud → OpenBot Client → OpenClaw

OpenClaw is the local Agent execution engine. It is called THROUGH
OpenBot Client, never directly by OpenCloud.

OpenClaw cannot:
- Receive tasks directly from OpenCloud (must go through Client)
- Bypass billing_record
- Bypass Safety Guard
- Execute tasks without cloud authorization
"""
