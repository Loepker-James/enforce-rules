from typing import Annotated, Any, Callable, Literal, TypeVar, TypedDict, TypeAlias
from collections.abc import Iterable, Sequence, Container
import re
from datetime import datetime
from chess import Piece
from pydantic import Field, validate_call
from itertools import pairwise
import string

Number: TypeAlias = int | float
LengthType: TypeAlias = int

_PIECE_NAMES = ("pawn", "knight", "bishop", "rook", "queen", "king")

# -----------------------------
# VALIDATOR FUNCTIONS (DEFINED FIRST)
# -----------------------------

@validate_call
def _validate_length(value: Sequence, expected: LengthType) -> None:
    if len(value) != expected:
        raise ValueError(f"Expected length {expected}, got {len(value)}")

@validate_call
def _validate_min_length(value: Sequence, expected: LengthType) -> None:
    if len(value) < expected:
        raise ValueError(f"Expected min length {expected}, got {len(value)}")

@validate_call
def _validate_max_length(value: Sequence, expected: LengthType) -> None:
    if len(value) > expected:
        raise ValueError(f"Expected max length {expected}, got {len(value)}")


def _validate_min(value: Number, expected: Number) -> None:
    if value < expected:
        raise ValueError(f"Expected value >= {expected}, got {value}")


def _validate_max(value: Number, expected: Number) -> None:
    if value > expected:
        raise ValueError(f"Expected value <= {expected}, got {value}")


def _validate_allowed_values(value: object, allowed: Iterable) -> None:
    if value not in allowed:
        raise ValueError(f"Value {value} not in allowed values {allowed}")


def _validate_invariant(value: object, expected: bool) -> None:
    if expected and not value:
        raise ValueError("Invariant rule failed: value must be truthy")


def _validate_all_same(value: Sequence, expected: bool) -> None:
    if expected and len(set(value)) != 1:
        raise ValueError("All elements must be the same")


def _validate_all_unique(value: Sequence, expected: bool) -> None:
    if expected and len(set(value)) != len(value):
        raise ValueError("All elements must be unique")


def _validate_non_empty(value: Sequence, expected: bool) -> None:
    if expected and len(value) == 0:
        raise ValueError("Collection must not be empty")


def _validate_no_nulls(value: Iterable, expected: bool) -> None:
    if expected and any(v is None for v in value):
        raise ValueError("Collection must not contain None")


def _validate_sorted(value: Sequence, expected: bool) -> None:
    if expected:
        items = list(value)
        if items != sorted(items) and items != sorted(items, reverse=True):
            raise ValueError("List must be sorted increasing or decreasing")


def _validate_increasing(value: Sequence, expected: bool) -> None:
    if expected:
        for a, b in pairwise(value):
            if not (b > a):
                raise ValueError("List must be strictly increasing")


def _validate_decreasing(value: Sequence, expected: bool) -> None:
    if expected:
        for a, b in pairwise(value):
            if not (b < a):
                raise ValueError("List must be strictly decreasing")


def _validate_sum_min(value: Iterable[Number], expected: Number) -> None:
    total = sum(value)
    if total < expected:
        raise ValueError(f"Sum must be >= {expected}, got {total}")


def _validate_sum_max(value: Iterable[Number], expected: Number) -> None:
    total = sum(value)
    if total > expected:
        raise ValueError(f"Sum must be <= {expected}, got {total}")


def _validate_element_min(value: Iterable[Number], expected: Number) -> None:
    if min(value) < expected:
        raise ValueError(f"Elements must be >= {expected}")


def _validate_element_max(value: Iterable[Number], expected: Number) -> None:
    if max(value) > expected:
        raise ValueError(f"Elements must be <= {expected}")


def _validate_regex(value: str, pattern: str, flags: object) -> None:
    compiled: re.Pattern = re.compile(pattern, flags or 0)
    if not compiled.search(value):
        raise ValueError(f"Value '{value}' does not match regex '{pattern}'")

T = TypeVar("T")

def _validate_must_be_true(value: T, func: Callable[[T], bool]) -> None:
    if not func(value):
        raise ValueError("must_be_true rule failed")

def _validate_before_date(value: datetime, reference: datetime, inclusive: bool = False) -> None:
    if inclusive and value == reference:
        return
    if not value < reference:
        relation = "on or before" if inclusive else "before"
        raise ValueError(f"{value} must be {relation} {reference}.")

def _validate_after_date(value: datetime, reference: datetime, inclusive: bool = False) -> None:
    if inclusive and value == reference:
        return
    if not value > reference:
        relation = "on or after" if inclusive else "after"
        raise ValueError(f"{value} must be {relation} {reference}.")

def _validate_piece_color(value: Piece, color: bool) -> None:
    if value.color is not color:
        raise ValueError(
            f"{value}'s color is {'white' if value.color else 'black'} "
            f"instead of {'white' if color else 'black'}."
        )

def _validate_piece_type(value: Piece, piece_type: Literal[1, 2, 3, 4, 5, 6]) -> None:
    if value.piece_type != piece_type:
        raise ValueError(f"Value is not a {_PIECE_NAMES[piece_type - 1]}")

def _validate_chess_symbol(
    value: Piece,
    symbol: Literal["p", "n", "b", "r", "q", "k", "P", "N", "B", "R", "Q", "K"],
) -> None:
    if value.symbol() != symbol:
        raise ValueError(f"Value's symbol is not {symbol}")

def _validate_is_password(value: str, rule: bool) -> None:
    if not rule:
        return

    if len(value) < 8:
        raise ValueError("Password must be at least 8 characters.")

    if not isinstance(value, str):
        raise ValueError("Password must be a string.")

    if not any(char.isdigit() for char in value):
        raise ValueError("Password must have at least one digit.")

    if not any(char.isupper() for char in value):
        raise ValueError("Password must have at least one uppercase letter.")

    if not any(char.islower() for char in value):
        raise ValueError("Password must have at least one lowercase letter.")

    if not any(char in string.punctuation for char in value):
        raise ValueError("Password must have at least one symbol.")
# -----------------------------
# VALIDATE() — DEFINED LAST
# -----------------------------

class ValidateDict(TypedDict, total=False):
    length: int
    min_length: int
    max_length: int
    min: Number
    max: Number
    allowed_values: Iterable
    invariant: bool
    all_same: bool
    all_unique: bool
    non_empty: bool
    no_nulls: bool
    sorted: bool
    increasing: bool
    decreasing: bool
    sum_min: Number
    sum_max: Number
    element_min: Number
    element_max: Number
    regex: str
    regex_flags: object
    must_be_true: Callable[[T], bool]
    before_date: datetime
    before_date_inclusive: bool
    after_date: datetime
    after_date_inclusive: bool
    piece_color: bool
    piece_type: Literal[1, 2, 3, 4, 5, 6]
    chess_symbol: Literal["p", "n", "b", "r", "q", "k", "P", "N", "B", "R", "Q", "K"]
    is_password: bool

def validate(value: T, rules: ValidateDict) -> T:
    # Do not mutate value
    """
    Validate a value against a dictionary of rules.
    Returns the original value if valid, otherwise raises ValueError.
    """
    for key, rule in rules.items():
        match key:
            case "length":
                _validate_length(value, int(rule))
            case "min_length":
                _validate_min_length(value, int(rule))
            case "max_length":
                _validate_max_length(value, int(rule))
            case "min":
                _validate_min(value, rule)
            case "max":
                _validate_max(value, rule)
            case "allowed_values":
                _validate_allowed_values(value, rule)
            case "invariant":
                _validate_invariant(value, bool(rule))
            case "all_same":
                _validate_all_same(value, bool(rule))
            case "all_unique":
                _validate_all_unique(value, bool(rule))
            case "non_empty":
                _validate_non_empty(value, bool(rule))
            case "no_nulls":
                _validate_no_nulls(value, bool(rule))
            case "sorted":
                _validate_sorted(value, bool(rule))
            case "increasing":
                _validate_increasing(value, bool(rule))
            case "decreasing":
                _validate_decreasing(value, bool(rule))
            case "sum_min":
                _validate_sum_min(value, rule)
            case "sum_max":
                _validate_sum_max(value, rule)
            case "element_min":
                _validate_element_min(value, rule)
            case "element_max":
                _validate_element_max(value, rule)
            case "regex":
                _validate_regex(value, str(rule), rules.get("regex_flags"))
            case "must_be_true":
                _validate_must_be_true(value, rule)
            case "before_date":
                _validate_before_date(value, rule, rules.get("before_date_inclusive", False))
            case "after_date":
                _validate_after_date(value, rule, rules.get("after_date_inclusive", False))
            case "piece_color":
                _validate_piece_color(value, bool(rule))
            case "piece_type":
                _validate_piece_type(value, int(rule))
            case "chess_symbol":
                _validate_chess_symbol(value, str(rule))
            case "is_password":
                _validate_is_password(value, rule)
            case "before_date_inclusive" | "after_date_inclusive":
                if not isinstance(rule, bool):
                    raise ValueError(f"{key} must be a boolean.")
                if key.removesuffix("_inclusive") not in rules:
                    raise ValueError(f"{key} requires {key.removesuffix('_inclusive')}.")
            case "regex_flags":
                # intentionally ignored; handled by regex case
                pass
            case _:
                raise ValueError(f"Unknown rule: {key}")

    return value

def is_valid(value: T, rules: ValidateDict) -> bool:
    """Return True if value passes every rule, otherwise False.

    Any exception raised while checking counts as a failure, including
    wrong-type values and misspelled rule names. Use validate() to see why.
    """
    try:
        validate(value, rules)
        return True
    except Exception:
        return False

_KNOWN_RULES: frozenset[str] = frozenset({
    "length", "min_length", "max_length", "min", "max", "allowed_values",
    "invariant", "all_same", "all_unique", "non_empty", "no_nulls", "sorted",
    "increasing", "decreasing", "sum_min", "sum_max", "element_min",
    "element_max", "regex", "regex_flags", "must_be_true", "before_date",
    "before_date_inclusive", "after_date", "after_date_inclusive",
    "piece_color", "piece_type", "chess_symbol", "is_password",
})


def compile_rules(rules: ValidateDict) -> Callable[[T], T]:
    frozen = dict(rules)
    problems = []
    for key in frozen:
        if key not in _KNOWN_RULES:
            problems.append(f"unknown rule {key!r}")
    if "regex" in frozen:
        try:
            re.compile(str(frozen["regex"]), frozen.get("regex_flags") or 0)
        except re.error as error:
            problems.append(f"invalid regex: {error}")
    if problems:
        raise ValueError("Invalid rules: " + "; ".join(problems))

    def check(value: T) -> T:
        return validate(value, frozen)

    return check
