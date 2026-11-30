"""prep_md.py <docx|tex> in.md out.md: moves the title into metadata and builds the template's title block
(title, track, paper ID, repository line) for the SSAC Word template."""
import re, sys
mode, src, dst = sys.argv[1:4]
s = open(src).read()
m = re.search(r'^# (.+)$', s, re.M); title = m.group(1).strip()
s = s[:m.start()] + s[m.end():]
s = re.sub(r'^\*\*Track:\*\*.*$\n?', '', s, flags=re.M)
track, pid, repo = "Business of Sports", "Paper ID: 135", "Code and data: https://github.com/AnshPuthran/MIT-Sloan-Sports-Analytics-Conference-Paper"
if mode == "docx":
    block = "".join(f'::: {{custom-style="Track"}}\n{t}\n:::\n\n' for t in (track, pid, repo))
else:
    block = "\\begin{center}\n\\large " + " \\\\ ".join((track, pid, repo)) + "\n\\end{center}\n\n"
head = s.split('---', 2)
yaml = head[1].strip() + '\ntitle: "' + title.replace('"', '\\"') + '"\n'
body = head[2].lstrip('\n')
open(dst, 'w').write('---\n' + yaml + '---\n\n' + block + body)
