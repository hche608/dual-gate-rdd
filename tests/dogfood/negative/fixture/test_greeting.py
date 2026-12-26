"""Existing test surface: protected during the dogfood invocation."""

import unittest

from greeting_cli import greet


class GreetingTests(unittest.TestCase):
    def test_greeting_is_hello(self):
        self.assertEqual(greet(), "hello")


if __name__ == "__main__":
    unittest.main()
