"""Helper utilities for the student grade management system"""
from datetime import datetime



# Grade thresholds: numeric average -  letter grade.
# Anything below GRADE_D_THRESHOLD is considered an F.

"""
I placed constant values in the beginning because it is variables that never change and due to Python convention 
it is correct to put this here 
"""

GRADE_A_THRESHOLD = 90
GRADE_B_THRESHOLD = 80
GRADE_C_THRESHOLD = 70
GRADE_D_THRESHOLD = 60

MIN_PHONE_DIGITS = 10
MAX_PHONE_DIGITS = 15

SPRING_LAST_MONTH = 5
SUMMER_LAST_MONTH = 8

# I want to begin with "Extract Function" logic

def _split_name(name):

    """
    Split a full name into first, middle, last

    Handles any number of name parts:

    "Madonna" -> ("Madonna", "", "")
    "Alice Johnson" -> ("Alice", "", "Johnson")
    "Mary Jane Watson" -> ("Mary", "Jane", "Watson")
    "Jose Maria Garcia Lopez" -> ("Jose", "Maria Garcia", "Lopez")

    """

    parts = name.split()

    if not parts:
        return "", "", ""
    if len(parts) == 1:
        return parts[0], "", ""

    first = parts[0]
    last = parts[-1]
    middle = " ".join(parts[1:-1])
    return first, middle, last


def format_name(name):

    """
    Format a name as Last, First [Middle] for display

    """

    first, middle, last = _split_name(name)

    if not last:
        return name
    if middle:
        return f"{last}, {first} {middle}"
    return f"{last}, {first}"

def format_name_for_report(name):

    """
    Format a name as 'LAST, First [Middle]' (last name uppercased)

    """

    first, middle, last = _split_name(name)

    if not last:
        return name
    if middle:
        return f"{last.upper()}, {first} {middle}"
    return f"{last.upper()}, {first}"


def format_name_for_email(name):

    """
    Format a name as First L. (first name + last initial

    """

    first, _, last = _split_name(name)

    if not last:
        return name
    return f"{first} {last[0]}."


def validate_email(email):

    """
    Return True if the email looks structurally valid.

    Requires non-empty parts on both sides of '@', and at least one dot.
    Not a full RFC 5322 check — just a basic sanity guard.

    """

    if email is None or "@" not in email or "." not in email:
        return False
    local, _, domain = email.partition("@")
    return bool(local) and bool(domain) and "@" not in domain


def validate_phone(phone):

    """
    Return True if the phone string contains 10..15 digits.

    """
    if phone is None:
        return False
    digits = "".join(ch for ch in phone if ch.isdigit())
    return MIN_PHONE_DIGITS <= len(digits) <= MAX_PHONE_DIGITS


def get_letter_grade(avg):

    """
    Convert a numeric average to a letter grade (A/B/C/D/F).

    """

    if avg >= GRADE_A_THRESHOLD:
        return "A"
    if avg >= GRADE_B_THRESHOLD:
        return "B"
    if avg >= GRADE_C_THRESHOLD:
        return "C"
    if avg >= GRADE_D_THRESHOLD:
        return "D"
    return "F"


def get_current_semester():

    """
    Return the name of the current academic semester.

    """

    month = datetime.now().month

    if month <= SPRING_LAST_MONTH:
        return "Spring"
    if month <= SUMMER_LAST_MONTH:
        return "Summer"
    return "Fall"


def log_action(action, details):

    """
    Print a timestamped log message to stdout.

    """

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    print(f"[{timestamp}] {action}: {details}")

