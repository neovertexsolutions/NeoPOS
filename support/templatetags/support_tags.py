import re
from django import template
from django.utils.html import escape
from django.utils.safestring import mark_safe

from support.sanitizer import sanitize_rich_html

register = template.Library()

_HTML_TAG_RE = re.compile(r"<[a-zA-Z][^>]*>")


@register.filter(name="render_rich_doc")
def render_rich_doc(value):
    """Render sanitized rich HTML from the MS Word editor, or preserve newlines for legacy plain text."""
    if not value:
        return ""
    text = str(value)
    if _HTML_TAG_RE.search(text):
        return mark_safe(sanitize_rich_html(text))
    return mark_safe(escape(text).replace("\n", "<br>"))
