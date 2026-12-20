"""日本語ページから英語ページ(en/)を作る。

使い方:
    python tools/build_en.py            en/ を作り直す。訳が無い文があれば一覧を出して失敗する
    python tools/build_en.py --missing  訳が無い文だけを tools/en_missing.json に書き出す

訳は tools/en.json に「日本語の文(中のタグを含む) → 英語」で持つ。
日本語ページを直すと、その文は訳が無い扱いになるので、直し忘れに気づける。
"""
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'en'
TABLE = ROOT / 'tools' / 'en.json'
SITE = 'https://mtkstudio.buildlog-site.workers.dev/'
JA = re.compile(r'[ぁ-んァ-ヶ一-龥々〇○◯「」『』（）。、]')
ATTR = re.compile(r'\b(alt|aria-label|content|title|placeholder|data-[\w-]+)="([^"]*)"')
SKIP = {'script', 'style'}  # svg は図の中の <text> も訳すので飛ばさない
VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'source', 'track', 'wbr'}


class Node:
    def __init__(self, tag, attrs, start):
        self.tag, self.attrs, self.start = tag, attrs, start
        self.end = start
        self.children, self.texts = [], []


class Tree(HTMLParser):
    def __init__(self, source):
        super().__init__(convert_charrefs=False)
        self.source = source
        self.lines = [0]
        for m in re.finditer('\n', source):
            self.lines.append(m.end())
        self.root = Node('#root', {}, 0)
        self.stack = [self.root]
        self.feed(source)
        self.close()

    def position(self):
        line, column = self.getpos()
        return self.lines[line - 1] + column

    def handle_starttag(self, tag, attrs):
        start = self.position() + len(self.get_starttag_text())
        node = Node(tag, dict(attrs), start)
        self.stack[-1].children.append(node)
        if tag not in VOID:
            self.stack.append(node)

    def handle_startendtag(self, tag, attrs):
        self.stack[-1].children.append(Node(tag, dict(attrs), self.position()))

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, 0, -1):
            if self.stack[i].tag == tag:
                self.stack[i].end = self.position()
                del self.stack[i:]
                return

    def handle_data(self, data):
        self.stack[-1].texts.append(data)


def units(node, source, found):
    """訳す単位: 自分の直下に日本語の文字がある要素の中身まるごと。"""
    if node.tag in SKIP:
        return
    if node.tag != '#root' and any(JA.search(t) for t in node.texts):
        inner = source[node.start:node.end]
        found.append((node.start + len(inner) - len(inner.lstrip()), node.start + len(inner.rstrip())))
        return
    for child in node.children:
        units(child, source, found)


def normalize(text):
    return re.sub(r'\s*\n\s*', '\n', text.strip())


def translate(source, table, missing):
    def attr(m):
        value = m.group(2)
        if not JA.search(value):
            return m.group(0)
        if value not in table:
            missing[value] = ''
            return m.group(0)
        return f'{m.group(1)}="{table[value]}"'

    # 属性を先に訳す。文の中のタグの属性も、訳した状態で文の見出しになる。
    parts = re.split(r'(<(?:script|style)\b[\s\S]*?</(?:script|style)>|<!--[\s\S]*?-->)', source)
    source = ''.join(p if i % 2 else ATTR.sub(attr, p) for i, p in enumerate(parts))

    found = []
    units(Tree(source).root, source, found)
    for start, end in found:
        key = normalize(source[start:end])
        if key not in table:
            missing[key] = ''
    # 後ろから置き換えると、前の位置がずれない
    for start, end in reversed(found):
        key = normalize(source[start:end])
        if key in table:
            source = source[:start] + table[key] + source[end:]
    return source


def english_page(name, source):
    """訳し終えた中身を、en/ に置けるように直す。"""
    slug = '' if name == 'index.html' else name[:-5]
    s = source.replace('<html lang="ja">', '<html lang="en">', 1)
    # 画像・CSS・JS は1つ上の階層にある
    s = re.sub(r'\b(src|href)="(docs/|assets/|styles\.|script\.)', r'\1="../\2', s)
    s = re.sub(r"url\((['\"]?)(docs/|assets/)", r'url(\1../\2', s)
    # サイトの先頭を指すリンクは英語の先頭へ
    s = re.sub(r'href="/(#[^"]*)?"', lambda m: f'href="/en/{m.group(1) or ""}"', s)
    s = s.replace(f'<link rel="canonical" href="{SITE}{slug}">', f'<link rel="canonical" href="{SITE}en/{slug}">')
    s = s.replace(f'<meta property="og:url" content="{SITE}{slug}">', f'<meta property="og:url" content="{SITE}en/{slug}">')
    # 切り替えボタンを日本語行きにする
    s, count = re.subn(r'<a class="lang-switch"[^>]*>[^<]*</a>',
                       f'<a class="lang-switch" href="../{name}" hreflang="ja" lang="ja">日本語</a>', s)
    if count != 1:
        raise SystemExit(f'{name}: 切り替えボタンが {count} 個あります')
    return s


def main():
    table = json.loads(TABLE.read_text(encoding='utf-8')) if TABLE.exists() else {}
    missing, pages = {}, {}
    for path in sorted(ROOT.glob('*.html')):
        source = path.read_text(encoding='utf-8')
        pages[path.name] = translate(source, table, missing)
    if '--missing' in sys.argv:
        (ROOT / 'tools' / 'en_missing.json').write_text(
            json.dumps(list(missing), ensure_ascii=False, indent=0), encoding='utf-8')
        print('missing', len(missing))
        return
    if missing:
        for key in list(missing)[:20]:
            print('訳がありません:', key[:80])
        raise SystemExit(f'訳が無い文が {len(missing)} 件あります')
    OUT.mkdir(exist_ok=True)
    for name, body in pages.items():
        (OUT / name).write_text(english_page(name, body), encoding='utf-8', newline='\n')
    print('built', len(pages), 'pages')


if __name__ == '__main__':
    main()
