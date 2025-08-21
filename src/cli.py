from enum import Enum, auto
from click import command, prompt, echo

from database import Database


class Command(Enum):
    SET = auto()
    GET = auto()
    UNSET = auto()
    COUNTS = auto()
    FIND = auto()
    BEGIN = auto()
    ROLLBACK = auto()
    COMMIT = auto()
    END = auto()


def parse_command(line):
    parts = line.strip().split()
    if not parts:
        return None, []

    try:
        cmd = Command[parts[0].upper()]
        args = parts[1:]
    except KeyError:
        return None, []

    return cmd, args


@command()
def cli():
    db = Database()

    while True:
        try:
            line = prompt(">", prompt_suffix=" ", show_default=False)
        except EOFError:
            break

        cmd, args = parse_command(line)

        if cmd is None:
            echo("Unknown command")
            continue

        if cmd == Command.END:
            break
        elif cmd == Command.SET and len(args) == 2:
            db.set(args[0], args[1])
        elif cmd == Command.GET and len(args) == 1:
            result = db.get(args[0])
            echo("NULL" if result is None else result)
        elif cmd == Command.UNSET and len(args) == 1:
            db.unset(args[0])
        elif cmd == Command.COUNTS and len(args) == 1:
            echo(db.counts(args[0]))
        elif cmd == Command.FIND and len(args) == 1:
            result = db.find(args[0])
            echo(" ".join(result) if result else "NULL")
        elif cmd == Command.BEGIN:
            db.begin()
        elif cmd == Command.ROLLBACK:
            db.rollback()
        elif cmd == Command.COMMIT:
            db.commit()
        else:
            echo("Invalid command or arguments")
