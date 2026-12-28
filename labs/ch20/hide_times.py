"""Copy a plan from the input to the output, without the times. They are different on each computer.

The small box "Summary" at the top holds nothing but a time, so it is left out.
"""

import re
import sys

sys.stdout.reconfigure(newline="\n")
in_summary = False
for line in sys.stdin:
    if line.startswith("╭─ Summary"):
        in_summary = True
    if not in_summary:
        print(re.sub(r" +[\d.]+(µs|ms|s) │$", lambda found: "(time) │".rjust(len(found[0])), line.rstrip("\n")))
    elif line.startswith("╰"):
        in_summary = False
