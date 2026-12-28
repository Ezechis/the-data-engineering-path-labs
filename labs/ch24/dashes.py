"""Four short lines, and what they are."""

import unicodedata

for mark in "-", "\u2212", "\u2013", "\u2014":
    print(f"{mark}   {ord(mark):>5}   {unicodedata.name(mark)}")
