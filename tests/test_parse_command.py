from cli import parse_command, Command


def test_valid_commands():
    assert parse_command("SET a value") == (Command.SET, ["a", "value"])
    assert parse_command("GET a") == (Command.GET, ["a"])
    assert parse_command("UNSET a") == (Command.UNSET, ["a"])
    assert parse_command("COUNTS a") == (Command.COUNTS, ["a"])
    assert parse_command("BEGIN") == (Command.BEGIN, [])
    assert parse_command("COMMIT") == (Command.COMMIT, [])
    assert parse_command("ROLLBACK") == (Command.ROLLBACK, [])
    assert parse_command("FIND value") == (Command.FIND, ["value"])
    assert parse_command("END") == (Command.END, [])


def test_invalid_commands():
    assert parse_command("INVALID_COMMAND") == (None, [])
    assert parse_command("") == (None, [])
    assert parse_command("SET a") == (Command.SET, ["a"])
