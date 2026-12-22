# --------------------------------------------------------------------------- #
#                                 hooks.py                                    #
#                                                                             #
# The hooks of MkDocs for the web site of the manual. Before the Markdown of  #
# a page is converted, (i) each displayed formula between two lines $$ gets  #
# a blank line before and after, so that pymdownx.arithmatex takes it as a   #
# block and hands it to KaTeX untouched (Pandoc, which builds the PDF, also  #
# takes a display inside a paragraph, and the Markdown of MkDocs would read  #
# \{, * and _ in it), and (ii) the name of a file or folder of the           #
# repository written as code, e.g., `lemon/dijkstra.h`, becomes a link to it #
# on GitHub, as build/source-links.lua does in the PDF, and (iii) each      #
# figure of figures/ is set as two images, the .svg marked #only-light and  #
# the -dark.svg (written by svg-dark.py) marked #only-dark, which Material  #
# shows on the light and on the dark theme; its anchor goes on an empty     #
# span before them, which neither theme hides.                              #
# --------------------------------------------------------------------------- #

import os
import re

REPO = 'https://github.com/dmeoli/abLEMON'
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))
SPAN = re.compile(r'(?<![\[`])`([A-Za-z0-9_.][A-Za-z0-9_./-]*)`(?![`\]])')
FIG = re.compile(r'!\[((?:[^\[\]]|\[[^\[\]]*\])*)\]'
                 r'\(([^()\s]*figures/[^()\s]+)\.svg\)(\{[^}]*\})?')


def source_url(path):
    """the GitHub URL of a file or folder of the repository, or None"""
    if '/' not in path or '..' in path:
        return None
    full = os.path.join(ROOT, path)
    if os.path.isfile(full):
        return f'{REPO}/blob/master/{path}'
    if os.path.isdir(full):
        return f'{REPO}/tree/master/{path.rstrip("/")}'
    return None


def link_sources(line):
    def repl(m):
        url = source_url(m.group(1))
        return f'[`{m.group(1)}`]({url})' if url else m.group(0)
    return SPAN.sub(repl, line)


def double_figures(line):
    def repl(m):
        alt, src, attrs = m.group(1), m.group(2), m.group(3) or ''
        words = attrs.strip('{}').split()
        ids = [w[1:] for w in words if w.startswith('#')]
        rest = ' '.join(w for w in words if not w.startswith('#'))
        rest = f'{{{rest}}}' if rest else ''
        span = f'<span id="{ids[0]}"></span>' if ids else ''
        return (f'{span}![{alt}]({src}.svg#only-light){rest}'
                f'![{alt}]({src}-dark.svg#only-dark){rest}')
    return FIG.sub(repl, line)


def on_page_markdown(markdown, **kwargs):
    out, fence, disp = [], None, False
    for line in markdown.split('\n'):
        s = line.strip()
        m = re.match(r'(`{3,}|~{3,})', s)
        if fence:
            out.append(line)
            if m and s.startswith(fence):
                fence = None
            continue
        if m:
            fence = m.group(1)
            out.append(line)
            continue
        if not disp and len(s) > 4 and s.startswith('$$') and \
           s.endswith('$$'):
            ind = line[:len(line) - len(line.lstrip())]
            if out and out[-1].strip():
                out.append(ind)
            out += [line, ind]
            continue
        if s == '$$':
            ind = line[:len(line) - len(line.lstrip())]
            if not disp:
                if out and out[-1].strip():
                    out.append(ind)
                out.append(line)
            else:
                out.append(line)
                out.append(ind)
            disp = not disp
            continue
        out.append(line if disp else double_figures(link_sources(line)))
    return '\n'.join(out)
