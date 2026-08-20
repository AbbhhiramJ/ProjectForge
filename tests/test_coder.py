from projectforge.coder import _parse_files

def test_rejects_placeholder_path():
    response = "```path/to/file\nhello\n```"
    assert _parse_files(response) == []

def test_parses_real_file():
    response = "```\napp/main.py\nprint('ok')\n```"
    assert _parse_files(response) == [("app/main.py", "print('ok')\n")]
