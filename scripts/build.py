#!/usr/bin/env python3
"""Build a dependency-free academic homepage from data/profile.json."""
import json
import re
from hashlib import sha256
from pathlib import Path
from html import escape as e

ROOT = Path(__file__).resolve().parents[1]
data = json.loads((ROOT / 'data/profile.json').read_text())
css_version = sha256((ROOT / 'assets/style.css').read_bytes()).hexdigest()[:12]
cv_version = sha256((ROOT / 'assets/docs/CV-Seungwan-Jin.pdf').read_bytes()).hexdigest()[:12]
pubs = data['publications']
by_id = {p['id']: p for p in pubs}
by_id['fashion-fine']['links']['code'] = 'https://github.com/seun9wanjin/Fashion-FINE'
by_id['triple-aaai']['links']['project'] = 'https://yestaehyung.github.io/aaai26-triple/'

def link(url, text, cls=''):
    return f'<a href="{e(url, quote=True)}"' + (f' class="{cls}"' if cls else '') + f'>{text}</a>'

def topic(p):
    if p['area'] in ['Longitudinal personalization', 'Mental health & well-being']:
        return 'personal'
    if p['area'] == 'Multimodal & interpretable AI':
        return 'multimodal'
    return 'interaction'

def venue_label(abbreviation, year, *, journal=False, title=None, track=None):
    full_name = title or data['venues'][abbreviation]
    name = e(full_name) if journal else f'<abbr title="{e(full_name, quote=True)}">{e(abbreviation)}</abbr>'
    track_label = f' <span class="venue-track">({e(track)})</span>' if track else ''
    year_label = f' {e(str(year))}' if year is not None else ''
    return f'<span class="venue-year">{name}{year_label}{track_label}</span>'

def acceptance_news(paper_id, name, subject, *, preposition='by'):
    paper = by_id[paper_id]
    links = paper['links']
    url = links.get('doi') or links.get('paper') or f'#paper-{paper_id}'
    venue = venue_label(paper['venue'], paper['year'], journal=paper['type'] == 'journal')
    return f'Our paper {link(url, e(name))} on {e(subject)} was accepted {preposition} {venue}.'

def publication(p):
    authors = []
    for idx, author in enumerate(p['authors']):
        rendered = f'<strong>{e(author)}</strong>' if author == 'Seungwan Jin' else e(author)
        if p['role'] == 'co-first' and idx < 2:
            rendered += '<sup>*</sup>'
        if author in p.get('corresponding_authors', []):
            rendered += '<sup>†</sup>'
        authors.append(rendered)
    resources = p['links']
    paper_url = resources.get('doi') or resources.get('paper')
    links = [link(paper_url, 'Paper')] if paper_url else []
    for key, label in [('code', 'Code'), ('poster', 'Poster'), ('project', 'Project')]:
        if resources.get(key):
            links.append(link(resources[key], label))
    note = p.get('note', '')
    if note.startswith('Equal contribution'):
        note = ''  # A single legend explains all asterisks.
    if p['id'] == 'icev2':
        note = 'Online publication: November 2024'
    note_class = 'pub-note'
    if 'Award' in note:
        note_class += ' award'
    elif note == 'Oral presentation':
        note_class += ' oral'
    conference = p.get('conference')
    journal = p['type'] == 'journal' and not conference
    venue = venue_label(conference or p['venue'], p['year'], journal=journal, track=p.get('track'))
    venue_class = 'pub-venue journal' if journal else 'pub-venue'
    note_html = f'<span class="{note_class}">{e(note)}</span>' if note else ''
    accepted = ' <span class="status">To appear</span>' if p['status'] == 'accepted' else ''
    details = ''
    if links or note_html:
        details = f'\n      <div class="pub-bottom"><div class="pub-links">{" ".join(links)}</div>{note_html}</div>'
    return f'''<li class="publication" id="paper-{p['id']}">
      <h3>{e(p['title'])}</h3><p class="authors">{', '.join(authors)}</p>
      <p class="{venue_class}">{venue}{accepted}</p>{details}
    </li>'''

# Sort accepted papers by acceptance year until the publisher assigns a publication year.
def publication_sort_year(p):
    return p['year'] or int(p['accepted_on'][:4])

main_pubs = sorted((p for p in pubs if p['type'] in ['conference', 'journal']), key=publication_sort_year, reverse=True)
companion_pubs = sorted((p for p in pubs if p['type'] in ['companion', 'workshop']), key=publication_sort_year, reverse=True)
publications = '\n'.join(publication(p) for p in main_pubs)
companion_publications = '\n'.join(publication(p) for p in companion_pubs)
books_reports = '\n'.join(f'<li><h3>{link(b["links"]["report"], e(b["title"]))}</h3><p>{e(b["publisher"])}, {b["year"]}.</p><p class="book-credit">{e(b["type"])} (in {e(b["language"])}). {e(b["user_role"])}.</p></li>' for b in data.get('books_reports', []))
grants = '\n'.join(f'<li><h3>{e(g["program"])}</h3><p class="grant-title">{e(g["title"])}</p><p><strong>{e(g["role"])}</strong> · {e(g["funder"])}</p><p class="grant-details">{e(g["dates"])} · {e(g["funding"])}</p></li>' for g in data['grants'])
# Preserve the source order for venues with the same latest service year.
organizers = '\n'.join(
    '<li>' + link(v['url'], venue_label(v['venue'], f"({v['year']})")) + ' — <span class="service-role">' + e(v['role']) + '</span></li>'
    for v in sorted(data['service']['organizing'], key=lambda v: -v['year'])
)
reviewers = sorted(data['service']['reviewer'], key=lambda v: max(map(int, re.findall(r'\d{4}', v['years']))), reverse=True)
reviewer_groups = []
for category, label in [('ai', 'Artificial Intelligence (AI)'), ('hci', 'Human-Computer Interaction (HCI)')]:
    items = []
    for v in reviewers:
        if v['category'] == category:
            venue = venue_label(v['venue'], f"({v['years']})", title=v.get('venue_title'), track=v.get('track'))
            items.append(f'<li>{venue}</li>')
    items = '\n'.join(items)
    reviewer_groups.append(f'<div class="service-group"><h3 class="service-group-title">Reviewer · {e(label)}</h3>\n<ul class="service-list">{items}</ul></div>')
reviewer_groups = '\n'.join(reviewer_groups)
volunteers = '\n'.join('<li>' + venue_label(v['venue'], f"({v['year']})") + '</li>' for v in data['service']['volunteer'])
def award_item(award):
    year = f"({award['year']})"
    issuer = venue_label(award['venue'], year) if 'venue' in award else f'{e(award["institution"])} {year}'
    return f'<li>{e(award["name"])}, {issuer}</li>'

awards = '\n'.join(award_item(a) for a in sorted(data['awards'], key=lambda a: -a['year']))

html = '''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Seungwan Jin | Human-Centered AI · KAIST</title>
  <meta name="description" content="Seungwan Jin is a postdoctoral researcher and Jang Young Sil Fellow at KAIST. His research spans longitudinal personalization, digital health, multimodal AI, and human–AI interaction.">
  <meta name="theme-color" content="#155e63">
  <link rel="canonical" href="https://seun9wanjin.github.io/">
  <meta property="og:type" content="profile">
  <meta property="og:title" content="Seungwan Jin | Human-Centered AI">
  <meta property="og:description" content="Postdoctoral Researcher and Jang Young Sil Fellow at KAIST. Longitudinal personalization, digital health, and human–AI interaction.">
  <meta property="og:url" content="https://seun9wanjin.github.io/">
  <meta property="og:image" content="https://seun9wanjin.github.io/assets/images/seungwan-jin-formal.png">
  <meta name="twitter:card" content="summary">
  <link rel="icon" href="assets/favicon.svg" type="image/svg+xml">
  <link rel="stylesheet" href="assets/style.css?v=__CSS_VERSION__">
  <script type="application/ld+json">{"@context":"https://schema.org","@type":"Person","name":"Seungwan Jin","url":"https://seun9wanjin.github.io/","image":"https://seun9wanjin.github.io/assets/images/seungwan-jin-formal.png","jobTitle":"Postdoctoral Researcher","affiliation":{"@type":"Organization","name":"KAIST"},"email":"seungwan@kaist.ac.kr","sameAs":["https://scholar.google.com/citations?user=OYYoqS0AAAAJ","https://github.com/seun9wanjin","https://www.linkedin.com/in/seungwanjin/"]}</script>
</head>
<body>
<a class="skip-link" href="#main">Skip to content</a>
<main id="main" class="wrap page-layout">
<aside class="profile-sidebar" aria-label="Profile">
  <img class="profile-photo" src="assets/images/seungwan-jin-formal.png" width="893" height="1200" alt="Seungwan Jin" fetchpriority="high">
  <div class="profile-icons" aria-label="Contact and profiles">
    <a href="assets/docs/CV-Seungwan-Jin.pdf?v=__CV_VERSION__" aria-label="Curriculum vitae" title="Curriculum vitae"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M14 2H5a1 1 0 0 0-1 1v18a1 1 0 0 0 1 1h14a1 1 0 0 0 1-1V8zM14 2v6h6" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/><text x="12" y="17" font-size="7.5" font-family="Arial,sans-serif" font-weight="700" text-anchor="middle" fill="currentColor">CV</text></svg></a>
    <a href="https://www.linkedin.com/in/seungwanjin/" aria-label="LinkedIn" title="LinkedIn"><svg viewBox="0 0 24 24" aria-hidden="true" fill="currentColor"><path d="M20.45 2H3.55C2.69 2 2 2.68 2 3.52v16.96C2 21.32 2.69 22 3.55 22h16.9c.86 0 1.55-.68 1.55-1.52V3.52C22 2.68 21.31 2 20.45 2ZM7.93 18.75H4.98V9.2h2.95v9.55ZM6.45 7.9a1.71 1.71 0 1 1 0-3.42 1.71 1.71 0 0 1 0 3.42Zm12.3 10.85H15.8V14.1c0-1.11-.02-2.54-1.55-2.54-1.55 0-1.79 1.21-1.79 2.46v4.73H9.52V9.2h2.82v1.31h.04c.39-.74 1.35-1.52 2.79-1.52 2.98 0 3.53 1.96 3.53 4.51v5.25Z"/></svg></a>
    <a href="https://scholar.google.com/citations?user=OYYoqS0AAAAJ" aria-label="Google Scholar" title="Google Scholar"><svg viewBox="0 0 24 24" aria-hidden="true" fill="currentColor"><path d="M12 2 0 9l4.7 2.75A7.3 7.3 0 0 1 12 6.7a7.3 7.3 0 0 1 7.3 5.05L24 9 12 2Z"/><circle cx="12" cy="14.3" r="7.3"/><path d="M8.3 14.3h7.4M12 10.6v7.4" stroke="white" stroke-width="0"/></svg></a>
    <a href="https://github.com/seun9wanjin" aria-label="GitHub" title="GitHub"><svg viewBox="0 0 24 24" aria-hidden="true" fill="currentColor"><path d="M12 .8a11.4 11.4 0 0 0-3.6 22.2c.57.1.78-.25.78-.55v-2.12c-3.18.69-3.85-1.35-3.85-1.35-.52-1.32-1.27-1.67-1.27-1.67-1.04-.71.08-.7.08-.7 1.15.08 1.76 1.18 1.76 1.18 1.02 1.75 2.67 1.25 3.32.96.1-.74.4-1.25.73-1.54-2.54-.29-5.21-1.27-5.21-5.66 0-1.25.45-2.27 1.18-3.07-.12-.29-.51-1.45.11-3.03 0 0 .96-.31 3.14 1.17A10.9 10.9 0 0 1 12 6.24c.97 0 1.95.13 2.86.38 2.18-1.48 3.14-1.17 3.14-1.17.62 1.58.23 2.74.11 3.03.73.8 1.18 1.82 1.18 3.07 0 4.4-2.68 5.37-5.23 5.65.41.36.78 1.05.78 2.12v3.13c0 .31.2.66.79.55A11.4 11.4 0 0 0 12 .8Z"/></svg></a>
  </div>
  <div class="profile-info"><h1>Seungwan Jin</h1><p class="profile-email">seungwan [at] kaist.ac.kr</p><p>Postdoctoral Researcher<br>Jang Young Sil Fellow<br><a href="https://www.kaist.ac.kr/en/">KAIST</a></p></div>
</aside>
<div class="main-content">
<section id="about" class="about" aria-labelledby="about-heading">
  <h2 id="about-heading">About Me</h2>
  <p>I am a postdoctoral researcher and Jang Young Sil Fellow (Excellence Track) at <a href="https://www.kaist.ac.kr/en/">KAIST</a>, working with <a href="https://ic.kaist.ac.kr/">Uichin Lee</a> in the <a href="https://ic.kaist.ac.kr/">Interactive Computing Lab</a>.</p>
  <p>My goal is to advance human–computer interaction and build <strong>human-centered AI that understands people and that people can understand</strong>. I combine multimodal learning, models of human behavior, and human-centered evaluation to study AI across mental health, everyday behavior, and online social interaction.</p>
  <p>My current research focuses on two complementary directions.</p>
  <p><strong>(1) Longitudinal personalization.</strong> I develop AI agents that learn from longitudinal behavioral data, maintain and revise personal memory, and adapt to changes in individuals over time. My recent work explores dynamic context modeling, multi-agent clinical reasoning, and agent harness optimization for personalized health monitoring.</p>
  <p><strong>(2) User simulation and agent evaluation.</strong> I develop user digital twins grounded in real-world behavioral and sensing data to evaluate and train AI agents. I am particularly interested in simulation fidelity, long-term agent behavior, and the safety of personalized interactions.</p>
  <p>I received my Ph.D. in Artificial Intelligence from Hanyang University, advised by <a href="https://hcc.hanyang.ac.kr/">Kyungsik Han</a>. From August 2019 to February 2020, I was a visiting scholar in the <a href="https://pike.psu.edu/">PIKE Lab</a> at Pennsylvania State University, working with <a href="https://pike.psu.edu/dongwon/">Dongwon Lee</a>.</p>
</section>

<section class="news" aria-labelledby="news-heading"><h2 id="news-heading">Recent News</h2><ul>
  <li><time datetime="2026-12-21">Dec 2026</time><p>''' + acceptance_news('jarvis', 'JARVIS', 'refining AI-generated news images for politically diverse audiences') + '''</p></li>
  <li><time datetime="2026-12">Dec 2026</time><p>''' + acceptance_news('choral', 'CHORAL', 'multi-agent clinical reasoning', preposition='to') + '''</p></li>
  <li><time datetime="2026-12">Dec 2026</time><p>My <strong>Jang Young Sil Fellowship (Excellence Track)</strong> was renewed for a second year through 2027.</p></li>
  <li><time datetime="2026-12">Dec 2026</time><p>I presented ''' + link(by_id['dycon']['links']['paper'], 'DyCon') + ''', our work on longitudinal mental health monitoring, at <a href="https://neurips.cc/virtual/2026/loc/sydney/poster/151758">''' + venue_label('NeurIPS', 2026) + '''</a> in Sydney, Australia.</p></li>
  <li><time datetime="2026-10">Oct 2026</time><p><a href="https://ic.kaist.ac.kr/publications/papers/yoo2026sonju.pdf">Sonju</a> received the <a class="news-award" href="https://www.ubicomp.org/ubicomp-iswc-2026/awards-all/">People’s Choice Student Challenge Award</a> at ''' + venue_label('UbiComp/ISWC', 2026) + '''.</p></li>
  <li><time datetime="2026-09">Sep 2026</time><p>Selected for the <strong>NRF Basic Research Program B (Inclusive Track)</strong> as Principal Investigator.</p></li>
  <li><time datetime="2026-04">Apr 2026</time><p>Joined KAIST as a <strong>Jang Young Sil Fellow (Excellence Track)</strong>.</p></li>
</ul></section>

<section id="publications" class="section" aria-labelledby="publications-heading">
  <div class="section-heading"><h2 id="publications-heading">Publications</h2></div>
  <p class="publication-caption"><span><sup>*</sup> Equal Contribution</span> <span><sup>†</sup> Corresponding author</span></p>
  <h3 class="publication-group">Conference &amp; Journal Papers</h3>
  <ol id="publication-list" class="publication-list" reversed start="''' + str(len(main_pubs)) + '''">''' + publications + '''</ol>
  <h3 class="publication-group">Workshop, Demo &amp; Other Conference Papers</h3>
  <ol id="companion-list" class="publication-list" reversed start="''' + str(len(companion_pubs)) + '''">''' + companion_publications + '''</ol>
</section>

<section id="books" class="section books" aria-labelledby="books-heading">
  <div class="section-heading"><h2 id="books-heading">Books &amp; Reports</h2></div>
  <ol class="book-list" reversed>''' + books_reports + '''</ol>
</section>

<section id="grants" class="section grants" aria-labelledby="grants-heading">
  <div class="section-heading"><h2 id="grants-heading">Research Grants</h2></div>
  <ul class="grant-list">''' + grants + '''</ul>
</section>

<section id="awards" class="section awards" aria-labelledby="awards-heading"><h2 id="awards-heading">Awards</h2>
  <ul class="service-list">''' + awards + '''</ul>
</section>

<section id="service" class="section service" aria-labelledby="service-heading"><h2 id="service-heading">Academic Services</h2>
  <div class="service-group"><h3 class="service-group-title">Organizing Committee</h3>
  <ul class="service-list">''' + organizers + '''</ul></div>
  ''' + reviewer_groups + '''
  <div class="service-group"><h3 class="service-group-title">Student Volunteer</h3>
  <ul class="service-list">''' + volunteers + '''</ul></div>
</section>
<section id="teaching" class="section teaching" aria-labelledby="teaching-heading"><h2 id="teaching-heading">Teaching</h2>
  <ul class="service-list"><li>Teaching Fellow, Human-Computer Interaction (Fall 2025)</li><li>Co-lecturer, Creative Software Design (Fall 2021, 2022, 2023)</li><li>Co-lecturer, Introduction to Software Design (Spring 2022, 2023)</li></ul>
</section>
</div>
</main>
<footer class="site-footer wrap"><p>© 2026 Seungwan Jin</p><p>Updated December 2026 <span aria-hidden="true">·</span> <a href="https://github.com/seun9wanjin/seun9wanjin.github.io">Source</a></p></footer>
</body>
</html>
'''
(ROOT / 'index.html').write_text(html.replace('__CSS_VERSION__', css_version).replace('__CV_VERSION__', cv_version))
print(f'Built index.html with {len(pubs)} publications.')
