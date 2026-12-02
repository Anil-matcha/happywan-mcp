import unittest

from server_core import TOOLS, build_request


class HappyWanCatalogTests(unittest.TestCase):
    def test_catalog_has_both_model_families_and_result_tool(self):
        names = {tool["name"] for tool in TOOLS}
        self.assertEqual(
            names,
            {
                "happywan_text_to_video",
                "happywan_image_to_video",
                "happywan_reference_to_video",
                "wan3_text_to_video",
                "wan3_image_to_video",
                "wan3_reference_to_video",
                "happyhorse_1_1_text_to_video",
                "happyhorse_1_1_image_to_video",
                "happyhorse_1_1_reference_to_video",
                "happyhorse_1_1_video_edit",
                "happywan_get_result",
            },
        )

    def test_happywan_routes_and_limits(self):
        endpoint, payload = build_request(
            "happywan_reference_to_video",
            {"prompt": "scene", "images_list": [f"https://img.test/{i}.jpg" for i in range(50)], "duration": 45},
        )
        self.assertEqual(endpoint, "happywan-reference-to-video")
        self.assertEqual(len(payload["images_list"]), 50)
        with self.assertRaises(ValueError):
            build_request(
                "happywan_reference_to_video",
                {"prompt": "scene", "images_list": [f"https://img.test/{i}.jpg" for i in range(51)]},
            )
        with self.assertRaises(ValueError):
            build_request("happywan_text_to_video", {"prompt": "x", "duration": 46})
        endpoint, _ = build_request("happywan_text_to_video", {"prompt": "x", "duration": 45})
        self.assertEqual(endpoint, "happywan-text-to-video")

    def test_wan_text_to_video_maps_route_and_preserves_options(self):
        endpoint, payload = build_request(
            "wan3_text_to_video",
            {
                "prompt": "A paper boat on a stream",
                "resolution": "1080p",
                "duration": 8,
                "enable_audio": False,
            },
        )
        self.assertEqual(endpoint, "wan3.0-text-to-video")
        self.assertEqual(payload["resolution"], "1080p")
        self.assertEqual(payload["duration"], 8)
        self.assertFalse(payload["enable_audio"])

    def test_wan_image_to_video_requires_start_image(self):
        with self.assertRaises(ValueError):
            build_request("wan3_image_to_video", {"prompt": "Move"})
        endpoint, payload = build_request(
            "wan3_image_to_video",
            {"prompt": "Move forward", "image_url": "https://example.com/start.jpg"},
        )
        self.assertEqual(endpoint, "wan3.0-image-to-video")
        self.assertEqual(payload["image_url"], "https://example.com/start.jpg")

    def test_reference_limits(self):
        endpoint, _ = build_request(
            "wan3_reference_to_video",
            {
                "prompt": "Use these references",
                "images_list": ["https://example.com/ref.jpg"] * 10,
                "videos_list": ["https://example.com/ref.mp4"] * 5,
                "audios_list": ["https://example.com/ref.mp3"] * 5,
            },
        )
        self.assertEqual(endpoint, "wan3.0-reference-to-video")
        with self.assertRaises(ValueError):
            build_request(
                "wan3_reference_to_video",
                {"prompt": "x", "videos_list": ["https://example.com/v.mp4"] * 6},
            )

    def test_happyhorse_image_and_reference_inputs(self):
        endpoint, _ = build_request(
            "happyhorse_1_1_image_to_video",
            {"images_list": ["https://example.com/source.jpg"], "duration": 5},
        )
        self.assertEqual(endpoint, "happy-horse-1.1-image-to-video")
        with self.assertRaises(ValueError):
            build_request(
                "happyhorse_1_1_image_to_video",
                {"images_list": ["https://example.com/a.jpg", "https://example.com/b.jpg"]},
            )

        endpoint, _ = build_request(
            "happyhorse_1_1_reference_to_video",
            {
                "prompt": "Keep the subject consistent",
                "images_list": ["https://example.com/ref.jpg"] * 9,
            },
        )
        self.assertEqual(endpoint, "happy-horse-1.1-reference-to-video")

    def test_happyhorse_video_edit_maps_audio_and_reference_options(self):
        endpoint, payload = build_request(
            "happyhorse_1_1_video_edit",
            {
                "video_url": "https://example.com/source.mp4",
                "prompt": "Change the background to a snowy mountain",
                "audio_setting": "origin",
                "images_list": ["https://example.com/look.jpg"],
                "resolution": "1080p",
            },
        )
        self.assertEqual(endpoint, "happy-horse-1.1-video-edit")
        self.assertEqual(payload["audio_setting"], "origin")

    def test_rejects_invalid_options_and_unknown_arguments(self):
        with self.assertRaises(ValueError):
            build_request("wan3_text_to_video", {"prompt": "x", "resolution": "8k"})
        with self.assertRaises(ValueError):
            build_request("happyhorse_1_1_text_to_video", {"prompt": "x", "duration": 0})
        with self.assertRaises(ValueError):
            build_request("wan3_text_to_video", {"prompt": "x", "endpoint": "evil"})


if __name__ == "__main__":
    unittest.main()
