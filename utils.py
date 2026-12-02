def clean_text(text):
    """
    Remove unnecessary spaces and blank lines
    while preserving paragraph structure.
    """

    if not isinstance(text, str) or not text.strip():
        return ""

    lines = text.splitlines()
    clean_lines = []

    for line in lines:
        line = line.strip()

        if line:
            clean_lines.append(line)

    return "\n".join(clean_lines)


def normalize_text(text):
    """
    Convert text into lowercase and remove
    unnecessary leading and trailing spaces.
    """

    if not isinstance(text, str):
        return ""

    return text.lower().strip()


def remove_duplicates(items):
    """
    Remove duplicate items while preserving
    their original order.
    """

    if items is None:
        return []

    if not isinstance(items, (list, tuple, set)):
        return []

    unique_items = []

    for item in items:
        if item not in unique_items:
            unique_items.append(item)

    return unique_items