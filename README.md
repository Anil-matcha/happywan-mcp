# HappyWan 1.0 API (Happy-Wan 1.0 API) MCP Server

> **HappyWan 1.0 API (also written Happy-Wan 1.0 API, HappyWan API or Happy Wan 1.0 API) is available now on MuAPI** with 20 dedicated **HappyWan**, **HappyWan Prime**, **HappyWan Spicy** and **HappyWan Prime Spicy** endpoints (text-to-video, image-to-video, reference-to-video, video-edit and extend; **clips of 2-45 seconds, 480p/720p/1080p, up to 10 images + 5 videos + 5 audio references**), alongside the **Wan 3.0** and **HappyHorse 1.1** model families it builds on. Get a key at [muapi.ai/access-keys](https://muapi.ai/access-keys); see the [HappyWan API page](https://muapi.ai/happywan) and the [MuAPI MCP docs](https://muapi.ai/docs/mcp).

[![Powered by MuAPI](https://img.shields.io/badge/Powered%20by-MuAPI-6366f1?style=flat-square)](https://muapi.ai)
[![MCP compatible](https://img.shields.io/badge/MCP-compatible-green?style=flat-square)](https://modelcontextprotocol.io)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

A focused MCP server for HappyWan, Wan 3.0 and HappyHorse 1.1 video workflows through MuAPI. HappyWan tools call MuAPI's dedicated `happywan-*` routes; Wan 3.0 and HappyHorse 1.1 tools call those model families directly. Requests are asynchronous: generation tools return a `request_id`, and `happywan_get_result` retrieves the status and output.

## Related Projects

- [HappyWan 1.0 API (Happy-Wan 1.0 API) on MuAPI](https://muapi.ai/happywan) — HappyWan and HappyWan Prime (text, image and reference to video, video edit, extend; 2-45 second clips), plus Wan 3.0 and HappyHorse 1.1.
- [HappyWan Spicy API](https://muapi.ai/happywan-spicy) — high-intensity Wan 3.0 Spicy tier.
- [HappyWan-API](https://github.com/Anil-matcha/HappyWan-API) — Python client and cURL examples for text, image and reference to video.
- [happywan-comfyui](https://github.com/Anil-matcha/happywan-comfyui) — HappyWan-API ComfyUI nodes.
- [n8n-nodes-happywan](https://github.com/Anil-matcha/n8n-nodes-happywan) — HappyWan n8n node.

## Tools

| Tool | Model / route | Purpose |
| --- | --- | --- |
| `happywan_text_to_video` | HappyWan · `happywan-text-to-video` | Generate 2-45 second clips from a prompt |
| `happywan_image_to_video` | HappyWan · `happywan-image-to-video` | Animate a first-frame `image_url` (optional `last_image`, `prompt`) |
| `happywan_reference_to_video` | HappyWan · `happywan-reference-to-video` | Guide generation with up to 10 `images_list`, 5 `videos_list`, 5 `audios_list` (cite as Image1/Video1/Audio1) |
| `happywan_video_edit` | HappyWan · `happywan-video-edit` | Edit a `video_url` from a prompt |
| `happywan_extend` | HappyWan · `happywan-extend` | Extend a `video_url` by 2-45 seconds (optional prompt) |
| `happywan_prime_text_to_video` / `_image_to_video` / `_reference_to_video` / `_video_edit` / `_extend` | HappyWan Prime · `happywan-prime-*` | Same five modes on the Prime tier |
| `happywan_spicy_text_to_video` / `_image_to_video` / `_reference_to_video` / `_video_edit` / `_extend` | HappyWan Spicy · `happywan-spicy-*` | Same five modes on the Spicy tier (15% above standard: $0.0575 / $0.115 / $0.23 per second at 480p / 720p / 1080p) |
| `happywan_prime_spicy_text_to_video` / `_image_to_video` / `_reference_to_video` / `_video_edit` / `_extend` | HappyWan Prime Spicy · `happywan-prime-spicy-*` | Same five modes on the Prime Spicy tier (15% above Prime: $0.08625 / $0.1725 / $0.345 per second at 480p / 720p / 1080p) |
| `wan3_text_to_video` | Wan 3.0 · `wan3.0-text-to-video` | Generate from a prompt |
| `wan3_image_to_video` | Wan 3.0 · `wan3.0-image-to-video` | Animate a starting image, with optional end frame |
| `wan3_reference_to_video` | Wan 3.0 · `wan3.0-reference-to-video` | Guide generation with image, video, and audio references |
| `happyhorse_1_1_text_to_video` | HappyHorse 1.1 · `happy-horse-1.1-text-to-video` | Generate from a prompt |
| `happyhorse_1_1_image_to_video` | HappyHorse 1.1 · `happy-horse-1.1-image-to-video` | Animate one source image |
| `happyhorse_1_1_reference_to_video` | HappyHorse 1.1 · `happy-horse-1.1-reference-to-video` | Guide generation with 1–9 reference images |
| `happyhorse_1_1_video_edit` | HappyHorse 1.1 · `happy-horse-1.1-video-edit` | Edit an existing video from an instruction |
| `happywan_get_result` | MuAPI predictions | Fetch a request's status and output |

Generation inputs use public media URLs. HappyWan (standard, Prime, Spicy and Prime Spicy, separate `happywan_prime_*` / `happywan_spicy_*` / `happywan_prime_spicy_*` tools) accepts `resolution` (`480p`/`720p`/`1080p`, default `720p`) and `audio` (default true) on every tool; text-to-video, image-to-video, reference-to-video and extend take `duration` 2-45 seconds or `-1` to let the model choose (default 5), and generation modes take `aspect_ratio` (`adaptive`, `21:9`, `16:9`, `4:3`, `1:1`, `3:4`, `9:16`; default 16:9 for text, adaptive otherwise). HappyWan reference-to-video needs a prompt plus at least one of `images_list` (max 10), `videos_list` (max 5) or `audios_list` (max 5). Pricing per billed second: HappyWan $0.05/$0.10/$0.20 and Prime $0.075/$0.15/$0.30 at 480p/720p/1080p; edit, extend and reference-with-videos also bill input-video seconds; audio is free. Wan 3.0 reference-to-video accepts up to 10 images, 5 videos, and 5 audio references. HappyHorse image-to-video takes exactly one image in `images_list`; its reference-to-video workflow accepts 1–9 images. HappyHorse video edits accept optional reference images and `audio_setting` (`auto` or `origin`).

## Quick start

```bash
git clone https://github.com/Anil-matcha/happywan-mcp.git
cd happywan-mcp
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export MUAPI_API_KEY=your_muapi_key_here
python mcp_stdio.py
```

Get a key from [MuAPI API Keys](https://muapi.ai/access-keys). The stdio server uses `MUAPI_API_KEY` (or legacy `MUAPIAPP_API_KEY`).

## MCP client configuration

Use the `mcp.json` entry or add the server to Cursor, Claude Desktop, or another stdio MCP client:

```json
{
  "mcpServers": {
    "happywan": {
      "command": "python",
      "args": ["/absolute/path/to/happywan-mcp/mcp_stdio.py"],
      "env": { "MUAPI_API_KEY": "${MUAPI_API_KEY}" }
    }
  }
}
```

Example: call `wan3_text_to_video` with a `prompt`, then call `happywan_get_result` with the returned `request_id`. The result tool returns once by default. Set `wait_until_done: true` to keep polling until the request completes, fails, or reaches `MUAPI_POLL_TIMEOUT`.

## HTTP bridge

```bash
python mcp_server.py   # http://localhost:8000/docs
```

The bridge exposes tool discovery at `GET /mcp/tools`, asynchronous calls at `POST /mcp/tools/{tool_name}/call`, and task status/SSE at `/mcp/predictions/{request_id}` and `/mcp/predictions/{request_id}/stream`.

## Docker

```bash
docker build -t happywan-mcp .
docker run --rm -p 8000:8000 -e MUAPI_API_KEY="$MUAPI_API_KEY" happywan-mcp
```

## Configuration

| Variable | Default | Purpose |
| --- | --- | --- |
| `MUAPI_API_KEY` | — | MuAPI API key |
| `HAPPYWAN_API_BASE_URL` (or `MUAPI_BASE_URL`) | `https://api.muapi.ai/api/v1` | Override the API base URL |
| `MUAPI_HTTP_TIMEOUT` | `120` | Per-request timeout in seconds |
| `MUAPI_POLL_INTERVAL` | `3` | Interval for `wait_until_done` polling |
| `MUAPI_POLL_TIMEOUT` | `900` | Maximum wait for a terminal result |

Each submit route can also be overridden for compatible MuAPI deployments: `HAPPYWAN_T2V_ENDPOINT`, `HAPPYWAN_I2V_ENDPOINT`, `HAPPYWAN_R2V_ENDPOINT`, `HAPPYWAN_EDIT_ENDPOINT`, `HAPPYWAN_EXTEND_ENDPOINT`, the same five prefixed `HAPPYWAN_PRIME_` (e.g. `HAPPYWAN_PRIME_T2V_ENDPOINT`) `HAPPYWAN_SPICY_` (e.g. `HAPPYWAN_SPICY_T2V_ENDPOINT`) and `HAPPYWAN_PRIME_SPICY_` variants, `WAN3_T2V_ENDPOINT`, `WAN3_I2V_ENDPOINT`, `WAN3_R2V_ENDPOINT`, `HAPPYHORSE11_T2V_ENDPOINT`, `HAPPYHORSE11_I2V_ENDPOINT`, `HAPPYHORSE11_R2V_ENDPOINT`, and `HAPPYHORSE11_EDIT_ENDPOINT`.

## Development

The seed repo's unittest layout is retained:

```bash
python -m unittest discover -s tests -v
```

## API references

- [Wan 3.0 API](https://muapi.ai/wan-3)
- [Wan 3.0 text-to-video](https://muapi.ai/playground/wan3.0-text-to-video/api)
- [Wan 3.0 reference-to-video](https://muapi.ai/playground/wan3.0-reference-to-video/api)
- [HappyHorse 1.1 API](https://muapi.ai/happyhorse-1.1)
- [HappyHorse 1.1 text-to-video](https://muapi.ai/playground/happy-horse-1.1-text-to-video/api)
- [HappyHorse 1.1 image-to-video](https://muapi.ai/playground/happy-horse-1.1-image-to-video/api)
- [HappyHorse 1.1 reference-to-video](https://muapi.ai/playground/happy-horse-1.1-reference-to-video/api)
- [HappyHorse 1.1 video edit](https://muapi.ai/playground/happy-horse-1.1-video-edit/api)
- [MuAPI API keys](https://muapi.ai/access-keys)

## HappyWan Spicy & Uncensored HappyWan API (Happy-Wan Spicy)

Looking for an **uncensored HappyWan API** or **HappyWan Spicy API**? On MuAPI, "Spicy" is the high-intensity tier: bolder contrast, stronger motion and more dramatic scenes. The Spicy tier for the HappyWan workflow is **Wan 3.0 Spicy**, live now with text, image and reference inputs (HappyHorse 1.1 has no Spicy tier):

| Endpoint | Input |
| --- | --- |
| `wan3.0-spicy-text-to-video` | Text prompt |
| `wan3.0-spicy-image-to-video` | Start image + prompt |
| `wan3.0-spicy-reference-to-video` | Reference images / videos / audio + prompt |

The routes are the same MuAPI submit-and-poll flow as the standard endpoints; only the model route changes. The nodes/tools in this package currently cover the standard Wan 3.0 and HappyHorse 1.1 routes; for Wan 3.0 Spicy use the routes above directly or the [HappyWan-API Python client](https://github.com/Anil-matcha/HappyWan-API). Details: [Wan Spicy API on MuAPI](https://muapi.ai/wan-spicy).

> **Content policy:** Spicy is a separate model tier, not a moderation bypass and not an anything-goes endpoint. Output must comply with MuAPI's terms and applicable law. Do not generate content involving minors, non-consensual imagery or other prohibited material.

<sub>Keywords: HappyWan API, Happy-Wan API, HappyWan Spicy, uncensored HappyWan, uncensored Happy-Wan API, spicy AI video API, uncensored AI video generator API.</sub>

## License

MIT. See [LICENSE](LICENSE).

<sub>Keywords: HappyWan 1.0 API, Happy-Wan 1.0 API, Happy Wan 1.0 API, HappyWan 1.0, Happy-Wan 1.0, HappyWan API, Happy-Wan API.</sub>
