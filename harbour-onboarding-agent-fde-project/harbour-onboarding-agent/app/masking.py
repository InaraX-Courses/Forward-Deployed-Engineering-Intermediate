"""B2a - Mask personal data before text reaches the model, and restore it afterwards."""
import re

PASSPORT = re.compile(r"\b[A-Z]{2}\d{7}\b")
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
PHONE = re.compile(r"\+\d{8,15}")
NAME_BEFORE_PASSPORT = re.compile(r"([A-Z][a-z]+ [A-Z][a-z]+) \(Passport")
NAME_LINE = re.compile(r"^Name: ([A-Z][a-z]+ [A-Z][a-z]+)$", re.M)


def find_person_names(texts):
    """Return the unique person names found in the documents, in order of first appearance.

    Names appear as 'First Last (Passport ...)' on certificates and as 'Name: First Last' on passport copies.
    """
    # TODO B2: collect names from both patterns, unique, ordered
    raise NotImplementedError


class Masker:
    """Replaces personal data with placeholders like [PERSON_1], [PASSPORT_1], [EMAIL_1], [PHONE_1].

    The same original value must always get the same placeholder. `mapping` holds placeholder -> original
    and must never leave the bank's own process.
    """

    def __init__(self, names=()):
        self.names = sorted(names, key=len, reverse=True)
        self.mapping = {}
        # TODO B2: keep any extra state you need
        raise NotImplementedError

    def _ph(self, kind, value):
        # TODO B2: stable placeholder per distinct value
        raise NotImplementedError

    def mask(self, text):
        """Return text with emails, passport numbers, phone numbers and known names replaced."""
        # TODO B2: emails first, then passports, phones, then names (longest first)
        raise NotImplementedError

    def unmask(self, value):
        """Restore originals in a string, or recursively in lists/dicts. Other types are returned unchanged."""
        # TODO B2: recurse through str/list/dict
        raise NotImplementedError
