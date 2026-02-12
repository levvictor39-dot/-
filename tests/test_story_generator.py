import unittest

from story_generator import DurationError, StoryRequest, generate_story


class StoryGeneratorTests(unittest.TestCase):
    def test_generates_for_valid_duration(self):
        req = StoryRequest(
            description="Молодой журналист раскрывает коррупцию в родном городе", duration_minutes=20
        )
        res = generate_story(req)
        self.assertIn("журналист", res.script.lower())
        self.assertGreaterEqual(res.actual_words, res.target_words)

    def test_rejects_invalid_duration(self):
        req = StoryRequest(description="Тест", duration_minutes=10)
        with self.assertRaises(DurationError):
            generate_story(req)

    def test_rejects_empty_description(self):
        req = StoryRequest(description="   ", duration_minutes=30)
        with self.assertRaises(ValueError):
            generate_story(req)


if __name__ == "__main__":
    unittest.main()
