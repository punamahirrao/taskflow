"""Backward-compatible imports for document selectors and authorization helpers."""

from documents.selectors import can_manage, folder_in_location, scoped_items

__all__ = ["can_manage", "folder_in_location", "scoped_items"]