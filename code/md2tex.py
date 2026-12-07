import re, sys, pathlib
src = pathlib.Path(sys.argv[1]).read_text().splitlines()
def esc(t):
    out=[]; parts=re.split(r'(`[^`]*`)', t)
    for p in parts:
        if p.startswith('`') and p.endswith('`') and len(p)>1:
            q=p[1:-1]
            for a,b in [('\\','\\textbackslash{}'),('_','\\_'),('$','\\$'),('%','\\%'),('&','\\&'),('#','\\#'),('{','\\{'),('}','\\}'),('^','\\^{}'),('~','\\~{}')]: q=q.replace(a,b)
            out.append('\\texttt{'+q+'}'); continue
        for a,b in [('\\','\\textbackslash{}'),('&','\\&'),('%','\\%'),('$','\\$'),('#','\\#'),('_','\\_'),('{','\\{'),('}','\\}'),('~','\\~{}'),('^','\\^{}')]: p=p.replace(a,b)
        p=re.sub(r'\*\*(.+?)\*\*', r'\\textbf{\1}', p)
        p=re.sub(r'(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])', r'\\emph{\1}', p)
        p=re.sub(r'"(.+?)"', r"``\1''", p)
        out.append(p)
    return ''.join(out)
L=[r'\documentclass[11pt]{article}', r'\usepackage[margin=1in]{geometry}', r'\usepackage{graphicx,booktabs,tabularx,fontspec,enumitem,xcolor}',
   r'\setlength{\parskip}{0.5em}\setlength{\parindent}{0pt}', r'\begin{document}']
i=0; inlist=0; incode=False; inquote=False
def close_lists(level=0):
    global inlist
    while inlist>level: L.append(r'\end{itemize}'); inlist-=1
while i < len(src):
    s=src[i]
    if s.startswith('```'):
        close_lists()
        if not incode: L.append(r'\begin{verbatim}'); incode=True
        else: L.append(r'\end{verbatim}'); incode=False
        i+=1; continue
    if incode: L.append(s); i+=1; continue
    if s.startswith('>'):
        if not inquote: L.append(r'\begin{quote}\small'); inquote=True
        t=s[1:].strip()
        if t.startswith('- '): L.append(r'\textbullet\ '+esc(t[2:])+r'\\')
        elif t: L.append(esc(t)+r'\\')
        i+=1; continue
    elif inquote: L.append(r'\end{quote}'); inquote=False
    if s.startswith('# '): L.append(r'\title{'+esc(s[2:])+r'}\author{Brandon Yee}\date{December 2026}\maketitle'); i+=1; continue
    if s.startswith('## '): close_lists(); L.append(r'\section*{'+esc(s[3:])+'}'); i+=1; continue
    m=re.match(r'!\[(.*?)\]\((.*?)\)', s)
    if m: close_lists(); L.append(r'\begin{figure}[h]\centering\includegraphics[width=0.9\linewidth]{../'+m.group(2)+r'}\caption*{'+esc(m.group(1))+r'}\end{figure}'); i+=1; continue
    if s.startswith('|'):
        close_lists(); rows=[]
        while i<len(src) and src[i].startswith('|'):
            if not re.match(r'^\|[-| :]+\|$', src[i]): rows.append([c.strip() for c in src[i].strip('|').split('|')])
            i+=1
        n=len(rows[0]); L.append(r'\begin{center}\small\begin{tabularx}{\linewidth}{X'+'r'*(n-1)+r'}\toprule')
        L.append(' & '.join(r'\textbf{'+esc(c)+'}' for c in rows[0])+r'\\\midrule')
        for r in rows[1:]: L.append(' & '.join(esc(c) for c in r)+r'\\')
        L.append(r'\bottomrule\end{tabularx}\end{center}'); continue
    m=re.match(r'^( *)- (.*)', s)
    if m:
        lvl=len(m.group(1))//2+1
        while inlist<lvl: L.append(r'\begin{itemize}[nosep]'); inlist+=1
        close_lists(lvl); L.append(r'\item '+esc(m.group(2))); i+=1; continue
    if s.strip()=='' : 
        if inlist and i+1<len(src) and re.match(r'^ *- |^  \S', src[i+1]): i+=1; continue
        close_lists(); L.append(''); i+=1; continue
    if inlist and s.startswith('  '): L.append(esc(s.strip())); i+=1; continue
    close_lists(); L.append(esc(s)); i+=1
close_lists()
if inquote: L.append(r'\end{quote}')
L.append(r'\end{document}')
pathlib.Path(sys.argv[2]).write_text('\n'.join(L)+'\n')
