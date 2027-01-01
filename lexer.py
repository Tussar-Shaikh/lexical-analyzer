"""Lexical analyzer for a small C-like language.

Usage:  python lexer.py <source.txt> [--skip-comments]

The scanner is a hand-written DFA. The state numbers (S0-S13) are the same
as the ones in the transition diagram. No regular expressions are used.
"""
import sys

KEYWORDS = {"int", "float", "if", "else", "while", "return"}
LETTERS = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ")
DIGITS = set("0123456789")
ID_CHARS = LETTERS | DIGITS | {"_"}
WHITESPACE = set(" \t\r\n")
SIMPLE_OPERATORS = set("+-*")
DELIMITERS = set("()[]{},;:")


def tokenize(source):
    """Yield (token_type, lexeme, line, column) for each token or error."""
    pos, line, line_start = 0, 1, 0
    state, start = 0, 0

    while True:
        ch = source[pos] if pos < len(source) else ""   # "" means end of file
        token = None            # set when an accepting state is reached

        if state == 0:                          # S0: start state
            start = pos
            if ch == "":
                return
            pos += 1
            if ch in WHITESPACE:
                if ch == "\n":
                    line += 1
                    line_start = pos
            elif ch in LETTERS:
                state = 1
            elif ch in DIGITS:
                state = 3
            elif ch == '"':
                state = 7
            elif ch == "/":
                state = 9
            elif ch in "=<>":
                state = 12
            elif ch == "!":
                state = 13
            elif ch in SIMPLE_OPERATORS:
                token = "OPERATOR"
            elif ch in DELIMITERS:
                token = "DELIMITER"
            else:
                token = "ERROR"

        elif state == 1:                        # S1: identifier or keyword
            if ch in ID_CHARS:
                pos += 1
            else:                               # S2: accept
                word = source[start:pos]
                token = "KEYWORD" if word in KEYWORDS else "IDENTIFIER"

        elif state == 3:                        # S3: integer part
            if ch in DIGITS:
                pos += 1
            elif ch == ".":
                pos += 1
                state = 4
            else:                               # S6: accept
                token = "NUMBER"

        elif state == 4:                        # S4: just after the '.'
            if ch in DIGITS:
                pos += 1
                state = 5
            else:                               # give back the '.', accept
                pos -= 1
                token = "NUMBER"

        elif state == 5:                        # S5: fraction part
            if ch in DIGITS:
                pos += 1
            else:                               # S6: accept
                token = "NUMBER"

        elif state == 7:                        # S7: inside a string
            if ch == '"':                       # S8: accept
                pos += 1
                token = "STRING"
            elif ch in ("", "\n"):
                token = "UNTERMINATED"
            else:
                pos += 1

        elif state == 9:                        # S9: seen '/'
            if ch == "/":
                pos += 1
                state = 10
            else:
                token = "OPERATOR"

        elif state == 10:                       # S10: inside a comment
            if ch in ("", "\n"):                # S11: accept
                token = "COMMENT"
            else:
                pos += 1

        elif state == 12:                       # S12: seen '=', '<' or '>'
            if ch == "=":
                pos += 1
            token = "OPERATOR"

        elif state == 13:                       # S13: seen '!'
            if ch == "=":
                pos += 1
                token = "OPERATOR"
            else:
                token = "ERROR"

        if token:
            yield token, source[start:pos].rstrip("\r"), line, start - line_start + 1
            state = 0


def main():
    args = sys.argv[1:]
    skip_comments = "--skip-comments" in args
    files = [a for a in args if a != "--skip-comments"]
    if len(files) != 1:
        print("Usage: python lexer.py <source.txt> [--skip-comments]")
        sys.exit(1)

    try:
        with open(files[0], encoding="utf-8-sig", errors="replace") as f:
            source = f.read()
    except OSError as e:
        print(f"Could not open file: {e}")
        sys.exit(1)

    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    errors = 0
    for kind, lexeme, line, column in tokenize(source):
        where = f"at line {line}, column {column}"
        if kind == "ERROR":
            errors += 1
            print(f"ERROR: unrecognized character '{lexeme}' {where}")
        elif kind == "UNTERMINATED":
            errors += 1
            print(f"ERROR: unterminated string {lexeme} {where}")
        elif not (kind == "COMMENT" and skip_comments):
            print(f"<{kind}, {lexeme}>")

    print(f"\nScanning finished with {errors} error(s).")


if __name__ == "__main__":
    main()
