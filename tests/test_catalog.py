import unittest

from server_core import TOOLS, build_request


class HappyWanCatalogTests(unittest.TestCase):
    def test_catalog_has_both_model_families_and_result_tool(self):
        names = {tool["name"] for tool in TOOLS}
        self.assertEqual(
            names,
            {
                *{
                    f"happywan_{tier}{mode}"
                    for tier in ("", "prime_", "spicy_", "prime_spicy_")
                    for mode in ("text_to_video", "image_to_video", "reference_to_video", "video_edit", "extend")
                },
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

    def test_happywan_routes_for_both_tiers(self):
        for tier, slug in (("", "happywan"), ("prime_", "happywan-prime"), ("spicy_", "happywan-spicy"), ("prime_spicy_", "happywan-prime-spicy")):
            for mode, suffix, args in (
                ("text_to_video", "text-to-video", {"prompt": "x"}),
                ("image_to_video", "image-to-video", {"image_url": "https://a.test/i.jpg"}),
                ("reference_to_video", "reference-to-video", {"prompt": "x", "images_list": ["https://a.test/i.jpg"]}),
                ("video_edit", "video-edit", {"prompt": "x", "video_url": "https://a.test/v.mp4"}),
                ("extend", "extend", {"video_url": "https://a.test/v.mp4"}),
            ):
                endpoint, payload = build_request(f"happywan_{tier}{mode}", args)
                self.assertEqual(endpoint, f"{slug}-{suffix}")
                self.assertEqual(payload, args)

    def test_happywan_duration_and_resolution(self):
        endpoint, payload = build_request(
            "happywan_text_to_video", {"prompt": "x", "duration": 45, "resolution": "480p", "audio": False}
        )
        self.assertEqual(endpoint, "happywan-text-to-video")
        self.assertFalse(payload["audio"])
        build_request("happywan_text_to_video", {"prompt": "x", "duration": -1})
        build_request("happywan_extend", {"video_url": "https://a.test/v.mp4", "duration": -1})
        for bad in (46, 1, 0, -2):
            with self.assertRaises(ValueError):
                build_request("happywan_text_to_video", {"prompt": "x", "duration": bad})
        with self.assertRaises(ValueError):
            build_request("happywan_text_to_video", {"prompt": "x", "aspect_ratio": "5:4"})
        build_request("happywan_text_to_video", {"prompt": "x", "aspect_ratio": "21:9"})

    def test_happywan_image_to_video_uses_image_url_not_images_list(self):
        _, payload = build_request(
            "happywan_image_to_video",
            {"image_url": "https://a.test/f.jpg", "last_image": "https://a.test/l.jpg"},
        )
        self.assertEqual(payload["last_image"], "https://a.test/l.jpg")
        with self.assertRaises(ValueError):
            build_request("happywan_image_to_video", {"images_list": ["https://a.test/f.jpg"]})
        with self.assertRaises(ValueError):
            build_request("happywan_image_to_video", {"image_url": "https://a.test/f.jpg", "aspect_ratio": "bad"})

    def test_happywan_reference_limits(self):
        endpoint, _ = build_request(
            "happywan_reference_to_video",
            {
                "prompt": "Image1 meets Video1 with Audio1",
                "images_list": ["https://a.test/i.jpg"] * 10,
                "videos_list": ["https://a.test/v.mp4"] * 5,
                "audios_list": ["https://a.test/a.mp3"] * 5,
            },
        )
        self.assertEqual(endpoint, "happywan-reference-to-video")
        for key, n in (("images_list", 11), ("videos_list", 6), ("audios_list", 6)):
            with self.assertRaises(ValueError):
                build_request("happywan_reference_to_video", {"prompt": "x", key: ["https://a.test/m"] * n})
        with self.assertRaises(ValueError):
            build_request("happywan_reference_to_video", {"prompt": "x"})

    def test_happywan_edit_and_extend_inputs(self):
        with self.assertRaises(ValueError):
            build_request("happywan_video_edit", {"prompt": "x"})
        with self.assertRaises(ValueError):
            build_request("happywan_video_edit", {"prompt": "x", "video_url": "https://a.test/v.mp4", "duration": 5})
        with self.assertRaises(ValueError):
            build_request("happywan_prime_extend", {"prompt": "x"})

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
