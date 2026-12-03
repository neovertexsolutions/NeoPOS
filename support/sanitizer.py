from html import escape
from html.parser import HTMLParser
import re

ALLOWED_TAGS = {
    "p", "br", "div", "span",
    "b", "strong", "i", "em", "u", "s", "strike", "del", "sub", "sup",
    "h1", "h2", "h3", "h4",
    "ul", "ol", "li", "blockquote", "hr",
    "table", "thead", "tbody", "tr", "th", "td",
    "a", "font",
}

VOID_TAGS = {"br", "hr"}

ALLOWED_STYLE_PROPS = {
    "color", "background-color", "font-family", "font-size", "text-align",
    "font-weight", "font-style", "text-decoration",
    "border", "border-collapse", "padding", "width",
}

SAFE_STYLE_VAL_RE = re.compile(r"^[a-zA-Z0-9#(),.\s'\"%\-]+$")


def _clean_style(style_val: str) -> str:
    kept = []
    for decl in style_val.split(";"):
        if ":" not in decl:
            continue
        prop, val = decl.split(":", 1)
        prop = prop.strip().lower()
        val = val.strip()
        if prop in ALLOWED_STYLE_PROPS and val and SAFE_STYLE_VAL_RE.match(val):
            if "expression" not in val.lower() and "url(" not in val.lower():
                kept.append(f"{prop}: {val}")
    return "; ".join(kept)


def _clean_href(href: str) -> str:
    val = href.strip()
    lower = val.lower()
    if lower.startswith(("http://", "https://", "mailto:", "/")):
        return val
    return ""


class _SafeHTMLParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.out = []
        self._skip_depth = 0

    def handle_starttag(self, tag, attrs):
        tag = tag.lower()
        if tag in ("script", "style", "iframe", "object", "embed"):
            self._skip_depth += 1
            return
        if self._skip_depth or tag not in ALLOWED_TAGS:
            return

        cleaned_attrs = []
        for k, v in attrs:
            if not k or v is None:
                continue
            k = k.lower()
            if k == "style":
                s = _clean_style(v)
                if s:
                    cleaned_attrs.append(f'style="{escape(s, quote=True)}"')
            elif k == "href" and tag == "a":
                h = _clean_href(v)
                if h:
                    cleaned_attrs.append(f'href="{escape(h, quote=True)}"')
                    cleaned_attrs.append('target="_blank" rel="noopener noreferrer"')
            elif k == "align" and tag in ("p", "div", "h1", "h2", "h3", "h4"):
                if v.lower() in ("left", "center", "right", "justify"):
                    cleaned_attrs.append(f'align="{v.lower()}"')
            elif k in ("color", "face", "size") and tag == "font":
                if SAFE_STYLE_VAL_RE.match(v):
                    cleaned_attrs.append(f'{k}="{escape(v, quote=True)}"')

        attr_str = (" " + " ".join(cleaned_attrs)) if cleaned_attrs else ""
        self.out.append(f"<{tag}{attr_str}>")

    def handle_endtag(self, tag):
        tag = tag.lower()
        if tag in ("script", "style", "iframe", "object", "embed"):
            if self._skip_depth > 0:
                self._skip_depth -= 1
            return
        if self._skip_depth or tag not in ALLOWED_TAGS or tag in VOID_TAGS:
            return
        self.out.append(f"</{tag}>")

    def handle_data(self, data):
        if not self._skip_depth:
            self.out.append(escape(data))

    def handle_entityref(self, name):
        if not self._skip_depth:
            self.out.append(f"&{name};")

    def handle_charref(self, name):
        if not self._skip_depth:
            self.out.append(f"&#{name};")


def sanitize_rich_html(raw_html: str) -> str:
    """Sanitize rich-text HTML from the MS Word editor while preserving safe formatting."""
    if not raw_html:
        return ""
    parser = _SafeHTMLParser()
    parser.feed(raw_html)
    parser.close()
    return "".join(parser.out).strip()


def strip_rich_text(raw_html: str) -> str:
    """Extract plain text content for required-field checks."""
    text = re.sub(r"<[^>]+>", " ", raw_html or "")
    text = text.replace("&nbsp;", " ")
    return " ".join(text.split())
