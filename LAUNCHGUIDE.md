# HappyWan API MCP Server

## Overview

- **Name:** HappyWan API MCP Server
- **Tagline:** Generate and edit HappyWan, Wan 3.0 and HappyHorse 1.1 videos from any MCP-compatible assistant
- **Homepage:** https://muapi.ai
- **Repository:** https://github.com/Anil-matcha/happywan-mcp
- **License:** MIT
- **Category:** Video Generation, AI, MCP

## Description

Exposes HappyWan and HappyWan Prime (text, image and reference to video, video edit and extend; 2-45 second clips; up to 10 image, 5 video and 5 audio references), Wan 3.0 and HappyHorse 1.1 text-to-video, image-to-video, reference-to-video, HappyHorse video editing, and result retrieval through MuAPI. Includes stdio MCP transport and an HTTP bridge with discovery, asynchronous tasks, prediction polling, and SSE status streaming.

## Setup

```bash
export MUAPI_API_KEY=your_muapi_key_here
python -m pip install -r requirements.txt
python mcp_stdio.py
```

## Transport

- **stdio:** `python mcp_stdio.py`
- **HTTP bridge:** `python mcp_server.py`, default port `8000`

## Authentication

The stdio process reads `MUAPI_API_KEY` (or legacy `MUAPIAPP_API_KEY`) from its environment. The HTTP bridge accepts the same environment variable or an `Authorization: Bearer ...` / `x-api-key` header.

## Tool count

Thirty-one tools: twenty HappyWan tools (five standard, five `happywan_prime_*`, five `happywan_spicy_*`, five `happywan_prime_spicy_*`), three Wan 3.0 generation tools, three HappyHorse 1.1 generation tools, HappyHorse 1.1 video edit, and `happywan_get_result`.
