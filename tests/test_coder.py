from projectforge.coder import _parse_files

def test_rejects_placeholder_path():
    response = "```path/to/file\nhello\n```"
    assert _parse_files(response) == []

def test_parses_real_markdown_file():
    response = "```\napp/main.py\nprint('ok')\n```"
    assert _parse_files(response) == [("app/main.py", "print('ok')\n")]

def test_parses_json_files():
    response = '{"files":[{"path":"app/main.py","content":"print(1)\\n"},{"path":"requirements.txt","content":"fastapi\\n"}]}'
    assert _parse_files(response) == [("app/main.py", "print(1)\n"), ("requirements.txt", "fastapi\n")]
