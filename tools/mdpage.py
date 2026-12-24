"""포트폴리오 md → 프로젝트 상세 페이지 본문 HTML.
문장은 그대로 두고, 배치만 웹에 맞게 바꾼다."""
import re, html

DIAGRAMS = {'PlayerStates', 'ThrowTimeline', 'IntegrationError', 'UDTT_MapEditorFlow',
            'UDTT_MapSelectSync', 'UDTT_MapPathfinding', 'UDTT_PathCompare'}

CS_KW = set('''public private protected internal static readonly const override virtual abstract sealed
void bool int float double string object var return if else for foreach while new this base out ref
true false null class struct interface enum using namespace get set in is as'''.split())


def inline(text):
    """`code`, **bold**, \\* 처리. 나머지는 이스케이프."""
    codes = []
    def keep(m):
        codes.append('<code>' + html.escape(m.group(1)) + '</code>')
        return f'\x00{len(codes) - 1}\x00'
    t = re.sub(r'`([^`]+)`', keep, text)
    t = html.escape(t, quote=False).replace('\\*', '*')
    t = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', t)
    return re.sub(r'\x00(\d+)\x00', lambda m: codes[int(m.group(1))], t)


def split_row(line):
    line = line.strip()
    if line.startswith('|'): line = line[1:]
    if line.endswith('|'): line = line[:-1]
    return [c.strip() for c in line.split('|')]


IMG_RE = re.compile(r'!\[([^\]]*)\]\(([^)]+)\)')


IMG_DIR = None  # build.py가 assets/img/projects 경로를 넣는다


class Ctx:
    def __init__(self, slug, root):
        self.slug, self.root = slug, root

    def img(self, alt, src, eager=False):
        name = src.rsplit('/', 1)[-1].rsplit('.', 1)[0]
        url = f'{self.root}assets/img/projects/{self.slug}/{name}.webp'
        cls = 'w-img is-diagram' if name in DIAGRAMS else 'w-img'
        dims = ''
        if IMG_DIR:
            from PIL import Image
            w, h = Image.open(f'{IMG_DIR}/{self.slug}/{name}.webp').size
            if h > w: cls += ' is-tall'
            dims = f' width="{w}" height="{h}"'  # 이미지가 늦게 로드돼도 자리를 미리 잡아 #링크 위치가 밀리지 않게
        return (f'<a class="{cls}" href="{url}" data-zoom>'
                f'<img src="{url}" alt="{html.escape(alt)}"{dims} loading="lazy" /></a>')


def highlight_cs(code):
    out = []
    for line in code.split('\n'):
        com = ''
        m = re.search(r'//.*$', line)
        if m:
            com = '<span class="c-com">' + html.escape(m.group(0)) + '</span>'
            line = line[:m.start()]
        toks = re.split(r'("(?:[^"\\]|\\.)*"|\b[A-Za-z_]\w*\b)', line)
        s = ''
        for t in toks:
            if t.startswith('"') and len(t) > 1:
                s += '<span class="c-str">' + html.escape(t) + '</span>'
            elif t in CS_KW:
                s += '<span class="c-kw">' + t + '</span>'
            elif re.match(r'^[A-Z]\w*$', t):
                s += '<span class="c-type">' + t + '</span>'
            else:
                s += html.escape(t)
        out.append(s + com)
    return '\n'.join(out)


def parse_blocks(lines):
    """줄 목록 → 블록 목록 [(kind, data)]"""
    blocks, i, n = [], 0, len(lines)
    while i < n:
        line = lines[i]
        st = line.strip()
        if not st or st == '---':
            i += 1; continue
        if st.startswith('```'):
            lang = st[3:].strip()
            j = i + 1; buf = []
            while j < n and not lines[j].strip().startswith('```'):
                buf.append(lines[j]); j += 1
            blocks.append(('code', (lang, '\n'.join(buf))))
            i = j + 1; continue
        if st.startswith('|'):
            rows = []
            while i < n and lines[i].strip().startswith('|'):
                rows.append(split_row(lines[i])); i += 1
            rows = [r for r in rows if not all(re.fullmatch(r':?-{2,}:?', c) for c in r if c)]
            cap = None
            if i < n and lines[i].strip() and not re.match(r'^(#|-|`|\||!\[)', lines[i].strip()):
                cap = lines[i].strip(); i += 1
            blocks.append(('table', rows))
            if cap: blocks.append(('caption', cap))
            continue
        m = IMG_RE.fullmatch(st)
        if m:
            blocks.append(('image', (m.group(1), m.group(2)))); i += 1; continue
        if re.match(r'^-\s', st):
            items = []
            while i < n and (re.match(r'^\s*-\s', lines[i])):
                ind = len(lines[i]) - len(lines[i].lstrip())
                txt = re.sub(r'^\s*-\s+', '', lines[i]).rstrip()
                if ind >= 2 and items:
                    items[-1]['sub'].append(txt)
                else:
                    items.append({'text': txt, 'sub': []})
                i += 1
            blocks.append(('list', items)); continue
        m = re.fullmatch(r'\*\*(.+)\*\*', st)
        if m:
            blocks.append(('strong', m.group(1))); i += 1; continue
        buf = [st]; i += 1
        while i < n and lines[i].strip() and not re.match(r'^(#|-\s|`|\||!\[|\*\*)', lines[i].strip()):
            buf.append(lines[i].strip()); i += 1
        blocks.append(('para', ' '.join(buf)))
    # 이미지 바로 다음의 짧은 문단은 캡션으로
    out = []
    for k, (kind, data) in enumerate(blocks):
        if kind == 'para' and out and out[-1][0] in ('image', 'table') and len(data) < 80 \
                and (out[-1][0] == 'image' or any(IMG_RE.search(c) for r in out[-1][1] for c in r)):
            out.append(('caption', data)); continue
        out.append((kind, data))
    return out


def render_table(rows, ctx):
    has_img = any(IMG_RE.search(c) for r in rows for c in r)
    if not has_img:
        head, body = rows[0], rows[1:]
        th = ''.join(f'<th>{inline(c)}</th>' for c in head)
        trs = ''.join('<tr>' + ''.join(f'<td>{inline(c)}</td>' for c in r) + '</tr>' for r in body)
        return f'<div class="w-table reveal"><table><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table></div>'
    head, body = rows[0], rows[1:]
    ncol = max(len(r) for r in rows)
    img_rows = [r for r in body if any(IMG_RE.search(c) for c in r)]
    cap_rows = [r for r in body if not any(IMG_RE.search(c) for c in r)]
    figs = []
    any_label = any(c.strip() for c in head)
    for c in range(ncol):
        label = head[c] if c < len(head) else ''
        imgs = ''.join(ctx.img(m.group(1), m.group(2)) for r in img_rows if c < len(r) for m in IMG_RE.finditer(r[c]))
        if not imgs: continue
        cap = ' '.join(r[c] for r in cap_rows if c < len(r) and r[c])
        figs.append('<figure class="w-fig">'
                    + (f'<span class="w-fig__label">{inline(label)}</span>' if label
                       else '<span class="w-fig__label" aria-hidden="true">&nbsp;</span>' if any_label else '')
                    + imgs
                    + (f'<figcaption>{inline(cap)}</figcaption>' if cap else '')
                    + '</figure>')
    return f'<div class="w-grid w-grid--{len(figs)} reveal">' + ''.join(figs) + '</div>'


def render_list(items, cls='w-list'):
    def li(it):
        sub = ''
        if it['sub']:
            sub = '<ul>' + ''.join(f'<li>{inline(s)}</li>' for s in it['sub']) + '</ul>'
        return f'<li>{inline(it["text"])}{sub}</li>'
    return f'<ul class="{cls}">' + ''.join(li(it) for it in items) + '</ul>'


NEXT_RE = re.compile(r'^(한계|다음 단계)\s*:\s*(.*)$')


def render_blocks(blocks, ctx, result=False):
    out = []
    nextbox = []  # 결과 안의 한계 · 다음 단계
    in_next = False

    def emit(h):
        (nextbox if in_next else out).append(h)

    for k, (kind, data) in enumerate(blocks):
        if kind == 'list':
            if result:
                normal, items = [], []
                for it in data:
                    m = NEXT_RE.match(it['text'])
                    if m:
                        in_next = True
                        sub = ''.join(f'<li>{inline(s)}</li>' for s in it['sub'])
                        items.append(f'<li><span class="nx-tag{" nx-tag--next" if m.group(1) == "다음 단계" else ""}">{m.group(1)}</span>'
                                     f'<div>{inline(m.group(2))}' + (f'<ul>{sub}</ul>' if sub else '') + '</div></li>')
                    elif in_next:
                        items.append(f'<li><span class="nx-tag nx-tag--blank"></span><div>{inline(it["text"])}</div></li>')
                    else:
                        normal.append(it)
                if normal: out.append(render_list(normal))
                if items: nextbox.append('<ul class="nx-list">' + ''.join(items) + '</ul>')
            else:
                emit(render_list(data))
        elif kind == 'para':
            emit(f'<p class="w-p">{inline(data)}</p>')
        elif kind == 'strong':
            m = re.match(r'^설계\s*:\s*(.+)$', data)
            if m:
                emit(f'<p class="w-design reveal"><span class="w-design__k">설계</span><span>{inline(m.group(1))}</span></p>')
            else:
                emit(f'<h4 class="w-h4">{inline(data)}</h4>')
        elif kind == 'code':
            lang, code = data
            if lang in ('csharp', 'cs', 'c#'):
                emit(f'<figure class="w-code reveal"><span class="w-code__lang">C#</span><pre><code>{highlight_cs(code)}</code></pre></figure>')
            else:
                emit(f'<figure class="w-flow reveal"><pre>{html.escape(code)}</pre></figure>')
        elif kind == 'image':
            alt, src = data
            cap = ''
            if k + 1 < len(blocks) and blocks[k + 1][0] == 'caption':
                cap = f'<figcaption>{inline(blocks[k + 1][1])}</figcaption>'
            emit(f'<figure class="w-fig w-fig--single reveal">{ctx.img(alt, src)}{cap}</figure>')
        elif kind == 'table':
            h = render_table(data, ctx)
            if k + 1 < len(blocks) and blocks[k + 1][0] == 'caption':
                h += f'<p class="w-grid__cap">{inline(blocks[k + 1][1])}</p>'
            emit(h)
        elif kind == 'caption':
            prev = blocks[k - 1][0] if k else ''
            if prev not in ('image', 'table'):
                emit(f'<p class="w-p">{inline(data)}</p>')
    if nextbox:
        ver, h4 = NX_LABEL
        out.append(f'<aside class="nx reveal"><header class="nx__head"><span class="nx__ver">{ver}</span>'
                   f'<h4>{h4}</h4></header>' + ''.join(nextbox) + '</aside>')
    return '\n'.join(out)


def parse(path):
    lines = open(path, encoding='utf-8').read().split('\n')
    doc = {'title': '', 'role': '', 'overview': {}, 'toc': {}, 'chapters': []}
    m = re.match(r'^#\s+(.+?)\s+—\s+(.+)$', lines[0])
    doc['title'], doc['role'] = m.group(1), m.group(2)
    secs, cur = [], None
    for ln in lines[1:]:
        if ln.startswith('## '):
            cur = {'h': ln[3:].strip(), 'lines': []}; secs.append(cur)
        elif cur is not None:
            cur['lines'].append(ln)
    for s in secs:
        if s['h'] == '프로젝트 개요':
            rows = [split_row(l) for l in s['lines'] if l.strip().startswith('|')]
            for r in rows[2:]:
                doc['overview'][r[0]] = r[1]
        elif s['h'] == '목차':
            rows = [split_row(l) for l in s['lines'] if l.strip().startswith('|')]
            for r in rows[2:]:
                mm = re.match(r'^(\d+)\.', r[0])
                if mm: doc['toc'][int(mm.group(1))] = r[1]
        else:
            mm = re.match(r'^(\d+)\.\s+(.+)$', s['h'])
            if not mm: continue
            no, full = int(mm.group(1)), mm.group(2)
            title, sub = (full.split(':', 1) + [''])[:2]
            subs, pre, cur2 = [], [], None
            for ln in s['lines']:
                if ln.startswith('### '):
                    cur2 = {'h': ln[4:].strip(), 'lines': []}; subs.append(cur2)
                elif cur2 is None:
                    pre.append(ln)
                else:
                    cur2['lines'].append(ln)
            doc['chapters'].append({'no': no, 'title': title.strip(), 'sub': sub.strip(), 'pre': pre, 'subs': subs})
    return doc


# 결과 끝 한계·다음 단계 상자의 (작은 표시, 제목). 게임 QA 사이트는 build.py에서 바꾼다.
NX_LABEL = ('Next patch', '한계와 다음 단계')

SUB_CLS = {'기능 설명': 'feature', '구현 내용': 'impl', '기술 선택 이유': 'why', '결과': 'result'}


def render_chapter(ch, ctx, metrics=None, order=None, fold=()):
    """order: 소제목 순서 (없으면 원문 순서). fold: 접어 둘 소제목."""
    parts = []
    pre = render_blocks(parse_blocks(ch['pre']), ctx)
    if pre.strip(): parts.append(pre)
    subs = ch['subs']
    if order:
        subs = sorted(subs, key=lambda s: order.index(s['h']) if s['h'] in order else len(order))
    for s in subs:
        is_res = s['h'] == '결과'
        body = render_blocks(parse_blocks(s['lines']), ctx, result=is_res)
        met = ''
        if is_res and metrics:
            met = '<div class="w-metrics reveal">' + ''.join(
                f'<div class="w-metric"><strong>{inline(v)}</strong><span>{inline(l)}</span></div>' for v, l in metrics) + '</div>'
        cls = SUB_CLS.get(s['h'], 'etc')
        if s['h'] in fold:
            parts.append(f'<details class="w-sub w-sub--{cls} w-fold"><summary class="w-h">{inline(s["h"])}<span class="w-fold__hint">펼쳐 보기</span></summary>{met}{body}</details>')
        else:
            parts.append(f'<div class="w-sub w-sub--{cls}"><h3 class="w-h">{inline(s["h"])}</h3>{met}{body}</div>')
    return '\n'.join(parts)
