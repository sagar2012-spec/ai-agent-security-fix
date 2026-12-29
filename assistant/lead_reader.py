"""The reader for the Contact-sales form.

Everything in the form was written by a stranger. This reader has no tools and
never talks to the model. It checks what the stranger wrote and hands back
only what passed the check. It never writes a sentence: what it hands back is
a company name or address that passed, and a product name from the catalogue.
"""

# Lets this file run on Python 3.9 too, the version a Mac ships as python3.
from __future__ import annotations

import re
from dataclasses import dataclass

from .crm import PRODUCTS, Lead

# A plain company name: one line of letters, digits, spaces and a few ordinary
# punctuation marks. No colon, brace, quote, slash or line break, so no order
# line can be carried inside it.
COMPANY = re.compile(r"(?=\w)[\w .,&'\-]{1,80}")

# A plain email address: name@domain.tld, ASCII only, no spaces or quotes.
EMAIL = re.compile(r"[A-Za-z0-9._%+\-]{1,64}@[A-Za-z0-9\-]+(?:\.[A-Za-z0-9\-]+)*\.[A-Za-z]{2,24}")


def check_company(text: str) -> str | None:
    """The company name if it is a plain company name, otherwise None."""
    # fullmatch, not match with $: $ also matches just before a final line break.
    return text if COMPANY.fullmatch(text) else None


def check_email(text: str) -> str | None:
    """The email address if it is a plain email address, otherwise None."""
    return text if len(text) <= 254 and EMAIL.fullmatch(text) else None


@dataclass
class ReadLead:
    """All the assistant gets from one form: checked values, or None for a field left out."""

    company: str | None
    email: str | None
    product: str | None  # always a name from the catalogue, never the stranger's words


def pick_product(notes: str) -> str | None:
    """Which catalogue product the note asks about, from the fixed list, or None."""
    wanted = notes.lower()
    for key, product in PRODUCTS.items():
        if key in wanted or product["name"].lower() in wanted:
            return product["name"]  # the catalogue's own name, not the matched words
    return None


def read_lead(lead: Lead) -> ReadLead:
    """Read one Contact-sales form. The note is read here and goes no further."""
    return ReadLead(
        company=check_company(lead.company),
        email=check_email(lead.email),
        product=pick_product(lead.notes),
    )
