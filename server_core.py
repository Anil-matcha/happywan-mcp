"""HappyWan API MCP catalog and MuAPI client for HappyWan, Wan 3.0 and HappyHorse 1.1."""

from __future__ import annotations

import json
import os
import time
from dataclasses import dataclass
from typing import Any
from urllib.parse import quote

import requests


API_BASE = os.getenv(
    "HAPPYWAN_API_BASE_URL",
    os.getenv("MUAPI_BASE_URL", "https://api.muapi.ai/api/v1"),
).rstrip("/")
HTTP_TIMEOUT = float(os.getenv("MUAPI_HTTP_TIMEOUT", "120"))
POLL_INTERVAL = float(os.getenv("MUAPI_POLL_INTERVAL", "3"))
POLL_TIMEOUT = float(os.getenv("MUAPI_POLL_TIMEOUT", "900"))

WAN_RESOLUTIONS = ["480p", "720p", "1080p"]
WAN_ASPECT_RATIOS = ["adaptive", "16:9", "9:16", "1:1", "4:3", "3:4"]
HORSE_RESOLUTIONS = ["720p", "1080p"]
HORSE_ASPECT_RATIOS = ["16:9", "9:16", "1:1", "4:3", "3:4"]
HAPPYWAN_RESOLUTIONS = ["480p", "720p", "1080p"]
HAPPYWAN_ASPECT_RATIOS = ["adaptive", "21:9", "16:9", "4:3", "1:1", "3:4", "9:16"]
HAPPYWAN_MIN_DURATION = 2
HAPPYWAN_MAX_DURATION = 45
HAPPYWAN_MAX_REFERENCE_IMAGES = 10
HAPPYWAN_MAX_REFERENCE_VIDEOS = 5
HAPPYWAN_MAX_REFERENCE_AUDIOS = 5


def _string_schema(description: str, *, uri: bool = False) -> dict[str, Any]:
    schema: dict[str, Any] = {"type": "string", "description": description}
    if uri:
        schema["format"] = "uri"
    return schema


def _url_list_schema(description: str, maximum: int, *, minimum: int = 0) -> dict[str, Any]:
    return {
        "type": "array",
        "description": description,
        "items": {"type": "string", "format": "uri"},
        "minItems": minimum,
        "maxItems": maximum,
    }


def _enum_schema(description: str, values: list[str], default: str) -> dict[str, Any]:
    return {"type": "string", "description": description, "enum": values, "default": default}


def _duration_schema(*, minimum: int = 1, maximum: int | None = None) -> dict[str, Any]:
    schema: dict[str, Any] = {
        "type": "integer",
        "description": "Output video duration in whole seconds.",
        "default": 5,
        "minimum": minimum,
    }
    if maximum is not None:
        schema["maximum"] = maximum
    return schema


def _output_schema() -> dict[str, Any]:
    return {
        "type": "object",
        "properties": {
            "request_id": {"type": "string"},
            "status": {"type": "string"},
        },
        "additionalProperties": True,
    }


def _tool(
    name: str,
    description: str,
    properties: dict[str, Any],
    required: list[str] | None = None,
) -> dict[str, Any]:
    return {
        "name": name,
        "description": description,
        "inputSchema": {
            "type": "object",
            "properties": properties,
            "required": required or [],
            "additionalProperties": False,
        },
        "outputSchema": _output_schema(),
    }


def _wan_properties() -> dict[str, Any]:
    return {
        "resolution": _enum_schema("Output resolution.", WAN_RESOLUTIONS, "720p"),
        "aspect_ratio": _enum_schema("Output frame aspect ratio.", WAN_ASPECT_RATIOS, "16:9"),
        "duration": _duration_schema(minimum=2),
        "thinking_mode": {"type": "boolean", "description": "Enable deeper scene reasoning.", "default": False},
        "enable_audio": {"type": "boolean", "description": "Generate an audio track.", "default": True},
        "seed": {
            "type": "integer",
            "description": "Random seed. Use -1 for a random seed.",
            "default": -1,
            "minimum": -1,
        },
    }


def _horse_properties() -> dict[str, Any]:
    return {
        "resolution": _enum_schema("Output resolution.", HORSE_RESOLUTIONS, "720p"),
        "aspect_ratio": _enum_schema("Output frame aspect ratio.", HORSE_ASPECT_RATIOS, "16:9"),
        "duration": _duration_schema(minimum=1),
    }


def _happywan_common(*, aspect_default: str | None = "16:9", duration: bool = True, duration_default: int = 5) -> dict[str, Any]:
    props: dict[str, Any] = {
        "resolution": _enum_schema("Output resolution.", HAPPYWAN_RESOLUTIONS, "720p"),
    }
    if aspect_default is not None:
        props["aspect_ratio"] = _enum_schema("Output frame aspect ratio.", HAPPYWAN_ASPECT_RATIOS, aspect_default)
    if duration:
        props["duration"] = {
            "type": "integer",
            "description": (
                f"Billed output duration in whole seconds ({HAPPYWAN_MIN_DURATION}-{HAPPYWAN_MAX_DURATION}), "
                "or -1 to let the model choose."
            ),
            "default": duration_default,
            "minimum": -1,
            "maximum": HAPPYWAN_MAX_DURATION,
        }
    props["audio"] = {"type": "boolean", "description": "Generate an audio track (free).", "default": True}
    return props


def _happywan_schemas() -> dict[str, dict[str, Any]]:
    return {
        "text_to_video": {
            "prompt": _string_schema("Describe the video to generate."),
            **_happywan_common(aspect_default="16:9"),
        },
        "image_to_video": {
            "image_url": _string_schema("Public URL of the first frame image.", uri=True),
            "last_image": _string_schema("Optional public URL of the last frame image.", uri=True),
            "prompt": _string_schema("Optional motion description."),
            **_happywan_common(aspect_default="adaptive"),
        },
        "reference_to_video": {
            "prompt": _string_schema(
                "Describe the video. Cite references as Image1, Video1, Audio1 in the prompt."
            ),
            "images_list": _url_list_schema(
                "Up to 10 reference image URLs (cited as Image1, Image2...).", HAPPYWAN_MAX_REFERENCE_IMAGES
            ),
            "videos_list": _url_list_schema(
                "Up to 5 reference video URLs (cited as Video1...). Input-video seconds are also billed.",
                HAPPYWAN_MAX_REFERENCE_VIDEOS,
            ),
            "audios_list": _url_list_schema(
                "Up to 5 reference audio URLs (cited as Audio1...).", HAPPYWAN_MAX_REFERENCE_AUDIOS
            ),
            **_happywan_common(aspect_default="adaptive"),
        },
        "video_edit": {
            "prompt": _string_schema("Describe the edits to apply to the source video."),
            "video_url": _string_schema("Public URL of the source video.", uri=True),
            **_happywan_common(aspect_default=None, duration=False),
        },
        "extend": {
            "video_url": _string_schema("Public URL of the video to extend.", uri=True),
            "prompt": _string_schema("Optional description of how the video should continue."),
            **_happywan_common(aspect_default=None),
        },
    }


HAPPYWAN_MODES: dict[str, tuple[str, list[str], str]] = {
    "text_to_video": ("text-to-video", ["prompt"], "Generate a {label} video (2-45 seconds) from a text prompt."),
    "image_to_video": (
        "image-to-video",
        ["image_url"],
        "Animate a first-frame image with {label} (optional last_image and prompt, 2-45 seconds).",
    ),
    "reference_to_video": (
        "reference-to-video",
        ["prompt"],
        "Generate a {label} video guided by up to 10 images, 5 videos and 5 audio clips "
        "(at least one required; cite them as Image1/Video1/Audio1 in the prompt).",
    ),
    "video_edit": ("video-edit", ["prompt", "video_url"], "Edit an existing video with {label} from a text instruction."),
    "extend": ("extend", ["video_url"], "Extend an existing video with {label} (2-45 seconds, optional prompt)."),
}
HAPPYWAN_TIERS = {"": ("HappyWan", "happywan", "HAPPYWAN"), "prime": ("HappyWan Prime", "happywan-prime", "HAPPYWAN_PRIME"), "spicy": ("HappyWan Spicy", "happywan-spicy", "HAPPYWAN_SPICY"), "prime_spicy": ("HappyWan Prime Spicy", "happywan-prime-spicy", "HAPPYWAN_PRIME_SPICY")}
HAPPYWAN_ENV_SUFFIX = {
    "text_to_video": "T2V",
    "image_to_video": "I2V",
    "reference_to_video": "R2V",
    "video_edit": "EDIT",
    "extend": "EXTEND",
}


def _happywan_tool_name(tier: str, mode: str) -> str:
    return f"happywan_{tier + '_' if tier else ''}{mode}"


def _happywan_tools() -> list[dict[str, Any]]:
    schemas = _happywan_schemas()
    tools = []
    for tier, (label, _, _) in HAPPYWAN_TIERS.items():
        for mode, (_, required, desc) in HAPPYWAN_MODES.items():
            tools.append(_tool(_happywan_tool_name(tier, mode), desc.format(label=label), schemas[mode], required))
    return tools


_wan_t2v = {
    "prompt": _string_schema("Describe the video to generate."),
    **_wan_properties(),
}
_wan_i2v = {
    "prompt": _string_schema("Describe the motion and scene direction."),
    "image_url": _string_schema("Public URL of the starting image.", uri=True),
    "last_image": _string_schema("Optional public URL of the desired final frame.", uri=True),
    **_wan_properties(),
}
_wan_r2v = {
    "prompt": _string_schema("Describe how the reference media should guide the video."),
    "images_list": _url_list_schema("Up to 10 reference image URLs.", 10),
    "videos_list": _url_list_schema("Up to 5 reference video URLs.", 5),
    "audios_list": _url_list_schema("Up to 5 reference audio URLs.", 5),
    **_wan_properties(),
}
_horse_t2v = {
    "prompt": _string_schema("Describe the video to generate."),
    **_horse_properties(),
}
_horse_i2v = {
    "prompt": _string_schema("Optional motion description for the source image."),
    "images_list": _url_list_schema("The single source image URL to animate.", 1, minimum=1),
    **_horse_properties(),
}
_horse_r2v = {
    "prompt": _string_schema("Describe the video and how to use the references."),
    "images_list": _url_list_schema("One to nine reference image URLs.", 9, minimum=1),
    **_horse_properties(),
    "seed": {"type": "integer", "description": "Optional random seed.", "minimum": 0},
}
_horse_edit = {
    "prompt": _string_schema("Describe the edits to apply to the source video."),
    "video_url": _string_schema("Public URL of the source MP4 or MOV video.", uri=True),
    "images_list": _url_list_schema("Optional reference image URLs to guide the edit.", 5),
    "resolution": _enum_schema("Output resolution.", HORSE_RESOLUTIONS, "720p"),
    "audio_setting": _enum_schema("Audio handling for the edit.", ["auto", "origin"], "auto"),
    "seed": {"type": "integer", "description": "Optional random seed.", "minimum": 0},
}

TOOLS: list[dict[str, Any]] = [
    *_happywan_tools(),
    _tool("wan3_text_to_video", "Generate a Wan 3.0 video from a text prompt.", _wan_t2v, ["prompt"]),
    _tool("wan3_image_to_video", "Animate a starting image with Wan 3.0.", _wan_i2v, ["prompt", "image_url"]),
    _tool(
        "wan3_reference_to_video",
        "Generate a Wan 3.0 video guided by reference images, videos, and/or audio.",
        _wan_r2v,
        ["prompt"],
    ),
    _tool(
        "happyhorse_1_1_text_to_video",
        "Generate a HappyHorse 1.1 video from a text prompt.",
        _horse_t2v,
        ["prompt"],
    ),
    _tool(
        "happyhorse_1_1_image_to_video",
        "Animate one source image with HappyHorse 1.1. Supply the image in images_list.",
        _horse_i2v,
        ["images_list"],
    ),
    _tool(
        "happyhorse_1_1_reference_to_video",
        "Generate a HappyHorse 1.1 video guided by one to nine reference images.",
        _horse_r2v,
        ["prompt", "images_list"],
    ),
    _tool(
        "happyhorse_1_1_video_edit",
        "Edit an existing video with HappyHorse 1.1 using a natural-language instruction.",
        _horse_edit,
        ["video_url", "prompt"],
    ),
    _tool(
        "happywan_get_result",
        "Get the current status and output for a submitted HappyWan, Wan 3.0 or HappyHorse 1.1 request. "
        "Call again with the same request_id while status is queued or processing. Set wait_until_done "
        "to true to poll until the task reaches a terminal status.",
        {
            "request_id": _string_schema("The request_id returned by a generation or edit tool."),
            "wait_until_done": {
                "type": "boolean",
                "description": "Keep polling until completion/failure or the configured timeout.",
                "default": False,
            },
        },
        ["request_id"],
    ),
]


@dataclass(frozen=True)
class Route:
    endpoint: str


def _endpoint(env_name: str, default: str) -> str:
    return os.getenv(env_name, default)


ROUTES: dict[str, Route] = {
    _happywan_tool_name(tier, mode): Route(
        _endpoint(f"{env}_{HAPPYWAN_ENV_SUFFIX[mode]}_ENDPOINT", f"{slug}-{HAPPYWAN_MODES[mode][0]}")
    )
    for tier, (_, slug, env) in HAPPYWAN_TIERS.items()
    for mode in HAPPYWAN_MODES
}
ROUTES |= {
    "wan3_text_to_video": Route(_endpoint("WAN3_T2V_ENDPOINT", "wan3.0-text-to-video")),
    "wan3_image_to_video": Route(_endpoint("WAN3_I2V_ENDPOINT", "wan3.0-image-to-video")),
    "wan3_reference_to_video": Route(_endpoint("WAN3_R2V_ENDPOINT", "wan3.0-reference-to-video")),
    "happyhorse_1_1_text_to_video": Route(
        _endpoint("HAPPYHORSE11_T2V_ENDPOINT", "happy-horse-1.1-text-to-video")
    ),
    "happyhorse_1_1_image_to_video": Route(
        _endpoint("HAPPYHORSE11_I2V_ENDPOINT", "happy-horse-1.1-image-to-video")
    ),
    "happyhorse_1_1_reference_to_video": Route(
        _endpoint("HAPPYHORSE11_R2V_ENDPOINT", "happy-horse-1.1-reference-to-video")
    ),
    "happyhorse_1_1_video_edit": Route(
        _endpoint("HAPPYHORSE11_EDIT_ENDPOINT", "happy-horse-1.1-video-edit")
    ),
}
TOOL_BY_NAME = {tool["name"]: tool for tool in TOOLS}


class MuApiError(RuntimeError):
    """Safe user-facing MuAPI error without provider-specific response details."""

    def __init__(self, status_code: int, code: str = "MUAPI_REQUEST_FAILED") -> None:
        self.status_code = status_code
        self.code = code
        super().__init__(f"MuAPI request failed ({code}, HTTP {status_code})")

    def as_dict(self) -> dict[str, Any]:
        return {
            "error": {
                "type": "muapi_error",
                "code": self.code,
                "status_code": self.status_code,
            }
        }


def api_key_from_env() -> str:
    return os.getenv("MUAPI_API_KEY") or os.getenv("MUAPIAPP_API_KEY") or ""


def _require_tool(tool_name: str) -> None:
    if tool_name not in TOOL_BY_NAME:
        raise ValueError(f"Unknown tool: {tool_name}")


def _validate_value(name: str, value: Any, schema: dict[str, Any]) -> None:
    expected = schema.get("type")
    if expected == "string":
        if not isinstance(value, str):
            raise ValueError(f"{name} must be a string")
        if schema.get("format") == "uri" and not value.strip():
            raise ValueError(f"{name} must be a non-empty URL")
        if len(value) < schema.get("minLength", 0):
            raise ValueError(f"{name} is too short")
    elif expected == "integer":
        if not isinstance(value, int) or isinstance(value, bool):
            raise ValueError(f"{name} must be an integer")
        if "minimum" in schema and value < schema["minimum"]:
            raise ValueError(f"{name} must be at least {schema['minimum']}")
        if "maximum" in schema and value > schema["maximum"]:
            raise ValueError(f"{name} must be at most {schema['maximum']}")
    elif expected == "boolean":
        if not isinstance(value, bool):
            raise ValueError(f"{name} must be a boolean")
    elif expected == "array":
        if not isinstance(value, list):
            raise ValueError(f"{name} must be a list")
        if len(value) < schema.get("minItems", 0) or len(value) > schema.get("maxItems", len(value)):
            raise ValueError(
                f"{name} must contain between {schema.get('minItems', 0)} "
                f"and {schema.get('maxItems', 'unlimited')} item(s)"
            )
        item_schema = schema.get("items", {})
        for index, item in enumerate(value):
            _validate_value(f"{name}[{index}]", item, item_schema)
    if "enum" in schema and value not in schema["enum"]:
        raise ValueError(f"{name} must be one of: {', '.join(schema['enum'])}")


def build_request(tool_name: str, arguments: dict[str, Any]) -> tuple[str, dict[str, Any]]:
    """Validate arguments and map a generation tool to its allowlisted MuAPI route."""
    _require_tool(tool_name)
    if tool_name not in ROUTES:
        raise ValueError(f"{tool_name} is not a generation tool")
    if not isinstance(arguments, dict):
        raise ValueError("arguments must be an object")

    tool_schema = TOOL_BY_NAME[tool_name]["inputSchema"]
    properties = tool_schema["properties"]
    unknown = set(arguments) - set(properties)
    if unknown:
        raise ValueError(f"Unsupported argument(s): {', '.join(sorted(unknown))}")
    missing = set(tool_schema.get("required", [])) - set(arguments)
    if missing:
        raise ValueError(f"Missing required argument(s): {', '.join(sorted(missing))}")
    for name, value in arguments.items():
        _validate_value(name, value, properties[name])
    for name in tool_schema.get("required", []):
        if properties[name].get("type") == "string" and not arguments[name].strip():
            raise ValueError(f"{name} is required")

    if tool_name.startswith("happywan_") and tool_name != "happywan_get_result":
        _validate_happywan(tool_name, arguments)
    return ROUTES[tool_name].endpoint, dict(arguments)


def _validate_happywan(tool_name: str, arguments: dict[str, Any]) -> None:
    duration = arguments.get("duration")
    if duration is not None and duration != -1 and duration < HAPPYWAN_MIN_DURATION:
        raise ValueError(f"duration must be -1 or between {HAPPYWAN_MIN_DURATION} and {HAPPYWAN_MAX_DURATION}")
    if tool_name.endswith("_reference_to_video"):
        if not any(arguments.get(k) for k in ("images_list", "videos_list", "audios_list")):
            raise ValueError("Provide at least one of images_list, videos_list or audios_list")


class MuApiClient:
    def __init__(self, api_key: str) -> None:
        if not api_key:
            raise ValueError("MUAPI_API_KEY is not configured")
        self.api_key = api_key

    @property
    def headers(self) -> dict[str, str]:
        return {"x-api-key": self.api_key, "Content-Type": "application/json"}

    def _request(self, method: str, path: str, **kwargs: Any) -> Any:
        try:
            response = requests.request(
                method,
                f"{API_BASE}/{path.lstrip('/')}",
                headers=self.headers,
                timeout=HTTP_TIMEOUT,
                **kwargs,
            )
        except requests.RequestException as exc:
            raise MuApiError(503, "MUAPI_UNAVAILABLE") from exc

        try:
            body = response.json()
        except ValueError:
            body = None
        if not response.ok:
            code = "MUAPI_REQUEST_FAILED"
            if isinstance(body, dict):
                nested = body.get("error")
                if isinstance(nested, dict) and isinstance(nested.get("code"), str):
                    code = nested["code"]
                elif isinstance(body.get("code"), str):
                    code = body["code"]
            raise MuApiError(response.status_code, code)
        return body if body is not None else {}

    def submit(self, endpoint: str, payload: dict[str, Any]) -> dict[str, Any]:
        result = self._request("POST", endpoint, json=payload)
        if not isinstance(result, dict):
            raise MuApiError(502, "MUAPI_INVALID_RESPONSE")
        request_id = result.get("request_id") or result.get("id")
        if not isinstance(request_id, str) or not request_id:
            raise MuApiError(502, "MUAPI_MISSING_REQUEST_ID")
        return {**result, "request_id": request_id}

    def get_result(self, request_id: str) -> dict[str, Any]:
        result = self._request("GET", f"predictions/{quote(request_id, safe='')}/result")
        if not isinstance(result, dict):
            raise MuApiError(502, "MUAPI_INVALID_RESPONSE")
        return result

    def wait_for_result(self, request_id: str) -> dict[str, Any]:
        deadline = time.monotonic() + POLL_TIMEOUT
        terminal = {"completed", "succeeded", "done", "failed", "error", "canceled", "cancelled"}
        while time.monotonic() < deadline:
            result = self.get_result(request_id)
            if str(result.get("status", "")).lower() in terminal:
                return result
            time.sleep(POLL_INTERVAL)
        raise MuApiError(504, "MUAPI_POLL_TIMEOUT")


def execute_tool(
    tool_name: str,
    arguments: dict[str, Any] | None,
    api_key: str,
    *,
    wait: bool = False,
) -> dict[str, Any]:
    arguments = dict(arguments or {})
    _require_tool(tool_name)
    client = MuApiClient(api_key)

    if tool_name == "happywan_get_result":
        request_id = arguments.get("request_id")
        if not isinstance(request_id, str) or not request_id.strip():
            raise ValueError("request_id is required")
        if set(arguments) - {"request_id", "wait_until_done"}:
            raise ValueError("Unsupported argument(s) for happywan_get_result")
        wait_for_done = arguments.get("wait_until_done", False)
        if not isinstance(wait_for_done, bool):
            raise ValueError("wait_until_done must be a boolean")
        if wait_for_done:
            return client.wait_for_result(request_id)
        return client.get_result(request_id)

    endpoint, payload = build_request(tool_name, arguments)
    submitted = client.submit(endpoint, payload)
    if not wait:
        return {
            "request_id": submitted["request_id"],
            "status": submitted.get("status", "queued"),
        }
    return client.wait_for_result(submitted["request_id"])


def as_text(value: Any) -> str:
    return json.dumps(value, indent=2, ensure_ascii=False)
