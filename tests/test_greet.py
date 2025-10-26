from coderag.cli import greet


def test_greet_with_name():
    assert greet("Alice") == "Hello, Alice!"


def test_greet_default():
    assert greet(None) == "Hello, world!"
