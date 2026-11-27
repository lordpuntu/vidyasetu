"""
VidyaSetu – General helper utilities.
"""
from __future__ import annotations

from flask import request, flash


def get_client_ip() -> str:
    """Return the real client IP, handling reverse-proxy headers."""
    if request.headers.get("X-Forwarded-For"):
        return request.headers["X-Forwarded-For"].split(",")[0].strip()
    if request.headers.get("X-Real-IP"):
        return request.headers["X-Real-IP"]
    return request.remote_addr or "unknown"


def get_user_agent() -> str:
    """Return a truncated user-agent string."""
    ua = request.headers.get("User-Agent", "unknown")
    return ua[:500]  # Limit to column size


def flash_form_errors(form) -> None:
    """Flash all WTForms validation errors as danger alerts."""
    for field, errors in form.errors.items():
        for error in errors:
            flash(f"{error}", "danger")


def format_file_size(size_bytes: int) -> str:
    """Human-readable file size."""
    if size_bytes < 1024:
        return f"{size_bytes} B"
    elif size_bytes < 1_048_576:
        return f"{size_bytes / 1024:.1f} KB"
    elif size_bytes < 1_073_741_824:
        return f"{size_bytes / 1_048_576:.1f} MB"
    else:
        return f"{size_bytes / 1_073_741_824:.1f} GB"


def validate_file_extension(filename: str, allowed_extensions: set[str]) -> bool:
    """Check if a filename has an allowed extension."""
    if "." not in filename:
        return False
    ext = filename.rsplit(".", 1)[1].lower()
    return ext in allowed_extensions
