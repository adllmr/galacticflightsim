# Build the artifact test page from docs/index.html: the whole document kept (doctype, head, <body class="menu-open">), the service
# worker's registration removed.
# (v167.26: the artifact server now publishes the file as it is, with no page skeleton of its own. The old build stripped the head and
# added menu-open from a script placed before <body>: document.body was null there, so the class was never set and every panel showed
# over the start menu on loading: the user's report, 25 Nov.)
import sys, re
s = open(sys.argv[1]).read()
assert s.lstrip().lower().startswith('<!doctype html>') and '<body class="menu-open">' in s
s, n = re.subn(r"if \('serviceWorker' in navigator.*?\n\}\n", '', s, count=1, flags=re.S)
assert n == 1, 'the service worker registration was not found'
open(sys.argv[2], 'w').write(s)
