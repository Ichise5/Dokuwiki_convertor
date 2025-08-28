import re

def sanitize_filename(text):
    """Sanitizes text to be a valid filename."""
    s = str(text).strip().replace(' ', '_')
    s = re.sub(r'(?u)[^\w.-]', '', s)
    return s
