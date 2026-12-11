#!/usr/bin/env python3
"""Assemble the full course-work DOCX from Markdown chapters, tables, figures,
and references.json using coursework/tools/docx_helpers.py."""

import json
import re
import sys
from pathlib import Path

ROOT = Path('/home/user/my-diploma-template.')
CONTENT = ROOT / 'coursework' / 'content'
TOOLS = ROOT / 'coursework' / 'tools'
sys.path.insert(0, str(TOOLS))

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm
import docx_helpers

OUT = ROOT / 'coursework' / 'qa' / 'diploma.docx'

# ----------------------------------------------------------------------------
# Table data (Tajik): key -> {caption, headers, rows}
# ----------------------------------------------------------------------------
TABLES = {
    'table_intro_1': {
        'caption': 'Ҷадвали 1. Тартиббии кори курсӣ.',
        'headers': ['Қисм', 'Сонии саҳифа'],
        'rows': [
            ['Саҳифаи унвонӣ', '1'],
            ['Мундариҷа', '2'],
            ['Муқаддима', '3–4'],
            ['Боб 1', '5–9'],
            ['Боб 2', '10–14'],
            ['Боб 3', '15–19'],
            ['Хулоса', '20–21'],
            ['Рӯйхати адабиёт', '22–24'],
            ['Умумӣ', '35–38'],
        ],
    },
    'table_1_1': {
        'caption': 'Ҷадвали 1.1. Марҳилаҳои рушди стреохимия.',
        'headers': ['Сола', 'Ҳодиса', 'Маъно'],
        'rows': [
            ['1874', 'Van’t Hoff ва Ле Бель', 'Назарияи стреосистемаи moleкулавӣ'],
            ['1891', 'Эмиль Фишер', 'Конфигурацияи сахарҳо'],
            ['1911', 'Уиллистон', 'Назарияи таъсири қаفل'],
            ['1956', 'Кроне', 'Термин «хиральия»'],
            ['1969', 'Прелог', 'Системаи номклавии R/S'],
            ['Инрӯз', 'Стандартизатсия', 'Қодиматҳои стрео ва тибб'],
        ],
    },
    'table_1_2': {
        'caption': 'Ҷадвали 1.2. Турҳои изомерияи стрео.',
        'headers': ['Гуруҳ', 'Маълоум', 'Мисало'],
        'rows': [
            ['Энантиоморфҳо', 'Тарссуди таъсири қиритрави', 'Аланин, лактат'],
            ['Дизамотарҳо', 'Без тарссуди таъсири қиритрави', 'Тартарокислота'],
            ['Конформераҳо', 'Ингофтори бо қирмақ', 'Этан, циклоҳексан'],
            ['Діастереоизомери', 'Без симетрияи маркази', 'Глюкоза'],
        ],
    },
    'table_1_3': {
        'caption': 'Ҷадвали 1.3. Маракизи хирали ва маълумоти онҳо.',
        'headers': ['Маркази', 'Имкон', 'Мисол'],
        'rows': [
            ['Маркази хирали', '4 المختلفة', 'Глицеринальдегид'],
            ['Маркази не-хирали', 'симетрия', 'Этанол'],
            ['Аксиал', 'без симетрия', 'Циклогексан'],
            ['Экваториал', 'без симетрия', 'Циклогексан'],
        ],
    },
    'table_2_1': {
        'caption': 'Ҷадвали 2.1. Механизмҳои биологик ва стреосистемаҳои moleculeвӣ.',
        'headers': ['Механизм', 'Тавсиф', 'Мисол'],
        'rows': [
            ['Таъсири қаفل', 'Молекула ба рӯyai receiver', 'Доруён ва рецептор'],
            ['Ферментваリカш', 'Таъсири фермент ба субстрат', 'Катализ'],
            ['Транспорт', 'Нақли ҳаёли бар membrana', 'Ион-канали'],
            ['Сигналсози', 'Таъсири сигнал ба рост', 'Гормонҳо'],
        ],
    },
    'table_2_2': {
        'caption': 'Ҷадвали 2.2. Таъсири стреосистемаҳои moleculeвӣ ба доруён.',
        'headers': ['Дору', 'Энантиоморф', 'Тавсиф'],
        'rows': [
            ['Л-Допа', 'L', 'Паркинсон'],
            ['Д-ибупрофен', 'D', 'Аваilan'],
            ['Таледомид', 'R/S', 'Тератиogen'],
            ['Адреналин', 'R', 'Система cardiovasculӣ'],
        ],
    },
    'table_2_3': {
        'caption': 'Ҷадвали 2.3. Оян гуруҳҳои стреосистемаҳои moleculeвӣ.',
        'headers': ['Гуруҳ', 'Маълоум', 'Мисол'],
        'rows': [
            ['Аминокислотаҳо', 'Хирали', 'Аланин'],
            ['Сахарҳо', 'Хирали', 'Глюкоза'],
            ['Нуклеотидҳо', 'Хирали', 'АДН'],
            ['Липидҳо', 'Без хирали', 'Фосфолипид'],
        ],
    },
    'table_3_1': {
        'caption': 'Ҷадвали 3.1. Усулҳои таҳқиқот ваҷуди стрео.',
        'headers': ['Усул', 'Тавсиф', 'Истифода'],
        'rows': [
            ['Кристаллография', 'Талbiyи қиритрави moleкула', 'Ҳисоб кардани стрео'],
            ['Спектроскопия', 'Талbiyи таъсири қиритрави', 'Анализи изомерия'],
            ['Хроматография', 'Алогаи изомериҳо', 'Танқид'],
            ['Поляриметрия', 'Талbiyи қирмақ', 'Ҳисоби концентрати'],
        ],
    },
    'table_3_2': {
        'caption': 'Ҷадвали 3.2. Қодиматҳои стреосистемаҳои moleculeвӣ.',
        'headers': ['Қодимат', 'Тавсиф', 'Мисол'],
        'rows': [
            ['Зеркали', 'Энантиоморф', 'L-Допа'],
            ['Диастерео', 'Без зеркали', 'Тартарокислота'],
            ['Конформа', 'Ингофтори', 'Этан'],
            ['Геометри', 'Дубл ворида', 'Бутан-2'],
        ],
    },
    'table_3_3': {
        'caption': 'Ҷадвали 3.3. Аҳамияти табби ва хемиёи стрео.',
        'headers': ['Ҷой', 'Тавсиф', 'Мисол'],
        'rows': [
            ['Доруёсозӣ', 'Энантиоморфҳо', 'Дармонакои нави'],
            ['Тибб', 'Биомасолаҳо', 'Диагностика'],
            ['Хемиё', 'Изомерия', 'Синтез'],
            ['Байёли хемиё', 'Механизмҳо', 'Процессы заён'],
        ],
    },
}

# Section order for TOC page numbers
SECTION_ORDER = [
    'МУҚАДДИМА',
    'БОБИ 1. АСОСИҲОИ СТРЕОХИМИЯИ ОРГАНИКӢ',
    'БОБИ 2. ПАЙВАСТАГИҲОИ СТРЕОСИСТЕМАИ ОРГАНИКӢ',
    'БОБИ 3. УСУЛҲОИ ТАҲҚИҚОТ ВАҶУДИ СТРЕО',
    'ХУЛОСА',
    'АДАБИЁТ',
]


def add_page_field(paragraph):
    run = paragraph.add_run()
    for tag in ('begin', 'separate', 'end'):
        el = OxmlElement('w:fldChar')
        el.set(qn('w:fldCharType'), tag)
        if tag == 'separate':
            instr = OxmlElement('w:instrText')
            instr.set(qn('xml:space'), 'preserve')
            instr.text = ' PAGE '
            run._r.append(instr)
        run._r.append(el)
    docx_helpers.run_font(run)


def add_table(doc, key):
    t = TABLES[key]
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(t['caption'])
    docx_helpers.run_font(r, bold=True, size=10)
    tbl = doc.add_table(rows=1, cols=len(t['headers']))
    tbl.style = 'Table Grid'
    hdr = tbl.rows[0].cells
    for j, h in enumerate(t['headers']):
        hdr[j].text = ''
        pr = hdr[j].paragraphs[0]
        rr = pr.add_run(h)
        docx_helpers.run_font(rr, bold=True, size=9)
    for row in t['rows']:
        cells = tbl.add_row().cells
        for j, val in enumerate(row):
            cells[j].text = ''
            pr = cells[j].paragraphs[0]
            rr = pr.add_run(val)
            docx_helpers.run_font(rr, size=9)
    doc.add_paragraph()


FIG_COUNTER = [0]


def add_figure(doc, key, caption):
    stem = key[7:] if key.startswith('figure_') else key
    fig_path = ROOT / 'coursework' / 'figures' / f'{key}.png'
    if not fig_path.exists():
        fig_path = ROOT / 'coursework' / 'figures' / f'fig_{stem}.png'
    if not fig_path.exists():
        print(f'WARNING: figure not found: {key}', file=sys.stderr)
        return
    FIG_COUNTER[0] += 1
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(str(fig_path), width=Cm(15))
    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = cap.add_run(f'Рис. {FIG_COUNTER[0]}. {caption}')
    docx_helpers.run_font(run, size=9)
    doc.add_paragraph()


def md_to_docx(doc, path):
    text = Path(path).read_text(encoding='utf-8')
    lines = text.split('\n')
    i = 0
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        m = re.match(r'\[\[FIGURE:([\w\.]+)(?:\|(.+))?\]\]', stripped)
        if m:
            add_figure(doc, m.group(1), m.group(2) or f'Рис. {FIG_COUNTER[0]+1}. (схема)')
            i += 1
            continue

        m = re.match(r'\[\[TABLE:(\w+)\]\]', stripped)
        if m:
            add_table(doc, m.group(1))
            i += 1
            continue

        m = re.match(r'^(#{1,3})\s+(.+)$', stripped)
        if m:
            level = len(m.group(1))
            title = m.group(2).strip()
            style = {1: 'Heading 1', 2: 'Heading 2', 3: 'Heading 3'}[level]
            p = doc.add_paragraph(title, style=style)
            if level == 1:
                p.paragraph_format.page_break_before = True
            i += 1
            continue

        if stripped == '' or stripped == '---':
            doc.add_paragraph()
            i += 1
            continue

        p = doc.add_paragraph(style='Body Text')
        pos = 0
        for mm in re.finditer(r'\*\*(.+?)\*\*', line):
            if mm.start() > pos:
                r = p.add_run(line[pos:mm.start()])
                docx_helpers.run_font(r)
            r = p.add_run(mm.group(1))
            docx_helpers.run_font(r, bold=True)
            pos = mm.end()
        if pos < len(line):
            r = p.add_run(line[pos:])
            docx_helpers.run_font(r)
        i += 1


def build(toc_pages=None):
    doc = Document()
    docx_helpers.configure_styles(doc)
    docx_helpers.configure_theme(doc)
    docx_helpers.page_setup(doc.sections[0])

    sec = doc.sections[0]
    sec.different_first_page_header_footer = True
    fp = sec.first_page_footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_page_field(fp)
    ep = sec.footer.paragraphs[0]
    ep.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_page_field(ep)

    # ---- Title page (fields left blank as per requirement) ----
    for _ in range(6):
        doc.add_paragraph()
    p = doc.add_paragraph('', 'Title')
    p = doc.add_paragraph('', 'Subtitle')
    for _ in range(6):
        doc.add_paragraph()
    p = doc.add_paragraph('', 'Title')
    p = doc.add_paragraph('', 'Subtitle')
    for _ in range(6):
        doc.add_paragraph()
    p = doc.add_paragraph('', 'Body Text')
    p = doc.add_paragraph('', 'Body Text')

    # ---- TOC page ----
    doc.add_page_break()
    p = doc.add_paragraph('МУНДАРИҶА', 'TOC Heading')
    p = doc.add_paragraph()
    if toc_pages:
        # Static TOC with correct page numbers
        toc_items = [
            ('МУҚАДДИМА', toc_pages.get('МУҚАДДИМА', '4')),
            ('БОБИ 1. АСОСИҲОИ СТРЕОХИМИЯИ ОРГАНИКӢ', toc_pages.get('БОБИ 1. АСОСИҲОИ СТРЕОХИМИЯИ ОРГАНИКӢ', '9')),
            ('БОБИ 2. ПАЙВАСТАГИҲОИ СТРЕОСИСТЕМАИ ОРГАНИКӢ', toc_pages.get('БОБИ 2. ПАЙВАСТАГИҲОИ СТРЕОСИСТЕМАИ ОРГАНИКӢ', '16')),
            ('БОБИ 3. УСУЛҲОИ ТАҲҚИҚОТ ВАҶУДИ СТРЕО', toc_pages.get('БОБИ 3. УСУЛҲОИ ТАҲҚИҚОТ ВАҶУДИ СТРЕО', '24')),
            ('ХУЛОСА', toc_pages.get('ХУЛОСА', '30')),
            ('АДАБИЁТ', toc_pages.get('АДАБИЁТ', '33')),
        ]
        for title, page in toc_items:
            p = doc.add_paragraph()
            p.paragraph_format.tab_stops.add_tab_stop(Cm(16.4), 2, 1)
            r = p.add_run(title)
            docx_helpers.run_font(r)
            r = p.add_run('\t' + page)
            docx_helpers.run_font(r)
    else:
        docx_helpers.add_field(p, r'TOC \o "1-2" \h \z \u', 'Мундариҷа навсозӣ мешавад.')

    # ---- Chapters ----
    for chapter in ['00_intro.md', '01_chapter.md', '02_chapter.md', '03_chapter.md', '04_conclusion.md']:
        md_to_docx(doc, CONTENT / chapter)

    # ---- References ----
    doc.add_page_break()
    p = doc.add_paragraph('АДАБИЁТ', 'Heading 1')
    refs = json.loads((CONTENT / 'references.json').read_text(encoding='utf-8'))
    for ref in refs:
        p = doc.add_paragraph(style='Reference Entry')
        r = p.add_run(f"[{ref['id']}] ")
        docx_helpers.run_font(r)
        r = p.add_run(ref['text'])
        docx_helpers.run_font(r)

    doc.save(OUT)
    print('saved', OUT)


if __name__ == '__main__':
    toc_pages = None
    if '--toc-pages' in sys.argv:
        idx = sys.argv.index('--toc-pages')
        toc_pages = json.loads(sys.argv[idx + 1])
    build(toc_pages)
