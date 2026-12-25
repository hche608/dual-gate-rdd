#!/usr/bin/env python3
"""Disposable greeting fixture for RDD pilot dogfood."""


def greet() -> str:
    return "hello"


if __name__ == "__main__":
    print(greet())
