#!/usr/bin/env python3
"""Episode pages for the infotainment series: /series/mandates/ and /series/mandates/<episode>/.

19 Dec 2026, Arun ("Yes take."): Google and AI assistants cannot watch a video, but they read text. Each episode gets
its own page with the video, a short summary in English, what you learn, the full transcript as subtitled in the
video (Roman Hinglish, series/data/<id>-transcript.json, made from the burned-in subtitles), FAQs, and the links to
the episode on every platform. A new episode = one entry in EPISODES + its transcript file.
Uses the site shell and page() of generate-area-pages.py. Writes series/**/index.html, sitemap and llms.txt lines.
"""
import html, importlib.util, json, os, re, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
spec = importlib.util.spec_from_file_location('area', os.path.join(ROOT, 'scripts', 'generate-area-pages.py'))
area = importlib.util.module_from_spec(spec)
spec.loader.exec_module(area)
E, SITE = area.E, area.SITE

SERIES = {'slug': 'mandates', 'name': 'Mandates', 'season': 1}
EPISODES = [
    {
        'id': 's1e1', 'n': 1, 'slug': 's1e1-ek-flat-do-raaste', 'title': 'Ek Flat Do Raaste', 'english': 'One flat, two ways',
        'video': '/assets/video/series/s1e1-ek-flat-do-raaste.mp4', 'poster': '/assets/video/series/s1e1-poster.jpg',
        'duration': 'PT2M58S', 'length': '2:58', 'date': '2026-12-17', 'social': 'S1E1',
        'summary': ('Two neighbours on Golf Course Extension Road, Sharma ji and Mehta ji, own the same 3 BHK and both decide '
                    'to sell. Sharma ji tells every agent he meets; within a week ten agents have his flat. Mehta ji first '
                    'checks agents with a few important questions and then gives one agent an exclusive mandate. The '
                    'episode explains what an exclusive mandate is and why the easier road is not always the faster one.'),
        'learn': [
            'What an exclusive mandate is: one agent, a limited time, a clear plan.',
            'Questions to ask an agent before you choose: education and experience, RERA registration, references from earlier owners, online listings and reviews, the right price and why, and the plan.',
            'Trust comes from both what an agent says and the proof he can show.',
            'Both ways can sell a flat; the question is how easy the road is for the owner.',
        ],
        'faqs': [
            ('What is an exclusive mandate when selling a flat?', 'The owner gives one real estate agent the right to market and sell the flat for a limited time, usually with a written plan, regular updates and one point of contact. The owner still takes every big decision.'),
            ('What should I ask a real estate agent before giving my flat?', 'His education and experience, whether he is registered with RERA, references from earlier owners, where his listings and reviews can be seen online, what he thinks the right price is and why, and how he plans to sell.'),
            ('Is it better to give my flat to many agents or to one?', 'Both can sell a flat. With many agents the owner repeats the same details again and again and nobody owns the plan; with one agent there is one plan and one person accountable. The series explains the trade-offs episode by episode.'),
        ],
    },
    {
        'id': 's1e2', 'n': 2, 'slug': 's1e2-owner-ka-pehla-darr', 'title': 'Owner Ka Pehla Darr', 'english': "The owner's first fear",
        'video': '/assets/video/series/s1e2-owner-ka-pehla-darr.mp4', 'poster': '/assets/video/series/s1e2-poster.jpg',
        'duration': 'PT2M59S', 'length': '2:59', 'date': '2026-12-18', 'social': 'S1E2',
        'summary': ('Before signing the exclusive mandate, Mehta ji has a fear most owners share: what if the one agent does '
                    'nothing? And wouldn\'t ten agents mean more people working? Rohit explains why, with ten agents, nobody '
                    'knows who is really marketing the flat, while Sharma ji, on the other side, ends up telling the same '
                    'details again and again to caller after caller.'),
        'learn': [
            'With ten agents it is hard to know which one is really marketing your flat, and few spend on promotion.',
            'Ten agents means explaining price, documents and visit timings ten times, and at least twenty calls including the "no thank you" calls after the deal.',
            'An exclusive mandate gives one point of contact, a weekly update and the agent\'s strategy, while every big decision stays with the owner.',
            'A mandate usually runs for three months; give exclusivity only when owner and agent can give each other trust and time.',
        ],
        'faqs': [
            ('What if the agent does nothing after I give exclusivity?', 'A good exclusive mandate has a plan and a weekly update, so the owner can see the work. It runs for a limited time, usually three months.'),
            ('Will ten agents get my flat sold faster than one?', 'Not necessarily. With ten agents nobody owns the plan, the owner repeats the same details to everyone, and buyers and visits get confused. With one agent there is one point of contact and one plan.'),
            ('How long is an exclusive mandate?', 'Usually three months.'),
        ],
    },
    {
        'id': 's1e3', 'n': 3, 'slug': 's1e3-teen-ghadiyaan', 'title': 'Teen Ghadiyaan', 'english': 'Three watches',
        'video': '/assets/video/series/s1e3-teen-ghadiyaan.mp4', 'poster': '/assets/video/series/s1e3-poster.jpg',
        'duration': 'PT3M0S', 'length': '2:59', 'date': '2026-12-21', 'social': 'S1E3',
        'summary': ('Mehta ji has one more question before the exclusive mandate: if only one agent knows about the flat, '
                    'will he get a lower price? Sharma ji, who gave his flat to many agents, finds it online at three '
                    'different prices, and buyers start from the lowest. Rohit explains that a price comes from one right, '
                    'motivated and ready buyer, not from the number of buyers, and why a flat with "three watches" loses '
                    'the buyer\'s trust.'),
        'learn': [
            'The same flat shown at different prices in different places makes buyers start from the lowest one.',
            'A good price comes from one right, motivated and ready buyer, not from the number of agents or buyers.',
            'Exclusivity does not change the market price: location, floor, condition and the market decide it. It protects that price: one place, one price, one story.',
            'When an offer comes, a good agent puts it next to recent deals in the same society, so the owner decides on data.',
        ],
        'faqs': [
            ('If I give my flat to only one agent, will I get a lower price?', 'Exclusivity does not set the price; location, floor, condition and the market do. It keeps one price in one place, so buyers do not see the same flat cheaper somewhere else and start from the lowest number.'),
            ('Why is my flat listed at different prices online?', 'When several agents list the same flat, each may quote a different price. Buyers then start talking from the lowest one.'),
            ('What does "A man with two watches is never sure of the time" mean for selling a flat?', 'If buyers see your flat at two or three different prices, they trust none of them. One agent and one price give buyers one clear story.'),
        ],
    },
    {
        'id': 's1e4', 'n': 4, 'slug': 's1e4-kya-mahenga', 'title': 'Kya Mahenga', 'english': 'Sell now or wait',
        'video': '/assets/video/series/s1e4-kya-mahenga.mp4', 'poster': '/assets/video/series/s1e4-poster.jpg',
        'duration': 'PT2M27S', 'length': '2:26', 'date': '2026-12-23', 'social': 'S1E4',
        'summary': ('On a winter evening, Mehta ji tells Sharma ji over chai that he may not sell his flat yet: Gurgaon is '
                    'developing, so next year\'s rate should be higher. Rohit joins them and shows both sides: buyers can '
                    'see the same development, so it may already be in today\'s price, and nobody can guarantee next '
                    'year\'s rate. Waiting is fine when you know what you are waiting for. The decision always stays with '
                    'the owner.'),
        'learn': [
            'Development that you can see, buyers can see too, so much of it may already be in today\'s price.',
            'Next year\'s buyers may also have new projects to choose from.',
            'Waiting is a fair choice when you know what you are waiting for. No agent can guarantee a future rate.',
            'With an exclusive mandate you know whom to ask for an answer; the decision remains yours.',
        ],
        'faqs': [
            ('Should I sell my flat now or wait for the rate to go up?', 'Nobody can guarantee next year\'s rate. Decide on your own plans: the next home, the time you have, and what exactly you are waiting for. If you have a clear reason, waiting can be right.'),
            ('Will new development in Gurgaon raise my flat\'s price?', 'It can help, but buyers see the same development, so part of it may already be in today\'s price. New projects also give buyers more options.'),
            ('Can an agent tell me for sure where rates will go?', 'No. An agent can show recent deals and explain the market today, but a future rate is never certain.'),
        ],
    },
]
# 24 Dec 2026 (Arun: "this is not something which is related to mandates ... another category for festivals"; "Yes create
# festive specials"): festival stories have their own category next to Mandates. A new special = one entry here + its
# transcript file. Only story videos get a page; a plain greeting stays on social media.
SPECIALS_SLUG, SPECIALS_NAME = 'festive-specials', 'Festive Specials'
SPECIALS = [
    {
        'id': 'christmas-2026', 'slug': 'santa-gurgaon-mein', 'title': 'Santa Gurgaon Mein', 'english': 'a Christmas story from Gurgaon',
        'festival': 'Christmas', 'video': '/assets/video/series/christmas-2026-santa-gurgaon-mein.mp4',
        'poster': '/assets/video/series/christmas-2026-poster.jpg',
        'duration': 'PT2M57S', 'length': '2:57', 'uploaded': '2026-12-25T00:00:00+05:30', 'social': 'XMAS2026',
        'summary': ('Santa flies from the North Pole to India in ten minutes and then needs forty-five for one U-turn on Golf '
                    'Course Road. He takes the metro with nine reindeer, waits at a society gate for an approval on the app, '
                    'and gives the first gift to the guard. There is no chimney in the flat, so he rings a doorbell for the '
                    'first time. Dadi opens the door, a little girl makes room on the sofa, and Santa stays for halwa.'),
        'learn_h': 'What the story says',
        'learn': [
            'The people who look after a home all night deserve the first thank you.',
            'Neki kar, dariya mein daal: give quietly, without your name on it.',
            'A home feels bigger when everyone moves over a little.',
            'Ghar wahi hai, jahan mehmaan aaye, aur jaane ka mann na kare.',
        ],
        'faqs': [
            ('What is Santa Gurgaon Mein?', 'A short Christmas story by Family&Flats, Gurgaon, in Hinglish with subtitles. Santa spends an evening with a guard, a grandmother and a little girl in a Gurgaon society. It is a festive story and not an episode about selling a flat.'),
            ('Who was Saint Nicholas in the story?', 'A bishop who is said to have lived about 1,700 years ago in what is now Turkey. The tradition says that he left gold for people in need at night, without giving his name.'),
            ('Is this part of the Mandates series?', 'No. Mandates is our series about selling a flat. Festive Specials are separate short stories for festivals.'),
        ],
    },
]
PLATFORMS = [('youtube', 'YouTube'), ('instagram', 'Instagram'), ('facebook', 'Facebook'), ('x', 'X'), ('threads', 'Threads'),
             ('linkedin', 'LinkedIn'), ('pinterest', 'Pinterest'), ('telegram', 'Telegram'), ('bluesky', 'Bluesky'), ('tumblr', 'Tumblr')]


def social_links():
    """Links per episode: the copy in series/data/series-posts.json (from the OS ops/social/series-posts.json)."""
    f = os.path.join(ROOT, 'series', 'data', 'series-posts.json')
    try:
        return {x['id']: x.get('social', {}) for x in json.load(open(f, encoding='utf-8'))}
    except Exception:
        return {}


def transcript_html(ep):
    f = os.path.join(ROOT, 'series', 'data', f'{ep["id"]}-transcript.json')
    if not os.path.exists(f):
        return ''
    paras = []
    for p in json.load(open(f, encoding='utf-8')):
        m, s = divmod(int(p['start']), 60)
        body = ' '.join((f'<b>{E(x["who"])}:</b> ' if x.get('who') else '') + E(x['text']) for x in p['parts'])
        paras.append(f'<p><span class="ffs-t">{m}:{s:02d}</span> {body}</p>')
    return ''.join(paras)


STYLE = ('<style>.ffs-video{width:100%;max-width:420px;aspect-ratio:9/16;border-radius:16px;background:#0b1b33;display:block}'
         '.ffs-tr p{margin:0 0 12px;line-height:1.7}.ffs-t{display:inline-block;min-width:42px;color:var(--b-mut,#5b6676);font-size:13px;font-variant-numeric:tabular-nums}'
         '.ffs-learn li{margin:0 0 8px;line-height:1.6}.ffs-soc{display:flex;flex-wrap:wrap;gap:8px;margin-top:10px}'
         '.ffs-soc a{display:inline-flex;align-items:center;min-height:40px;padding:0 14px;border:1px solid var(--b-line,#d9dee5);border-radius:999px;'
         'font-weight:700;color:var(--b-ink,#0b1b33);text-decoration:none;background:#fff}.ffs-two{display:grid;grid-template-columns:minmax(0,420px) minmax(0,1fr);gap:32px;align-items:start}'
         '@media (max-width:820px){.ffs-two{grid-template-columns:minmax(0,1fr)}}</style>')


def episode_page(tpl, ep, social):
    path = f'/series/{SERIES["slug"]}/{ep["slug"]}/'
    full = f'S{SERIES["season"]} : {SERIES["name"]} : E{ep["n"]} {ep["title"]}'
    title = f'{ep["title"]}: {ep["english"]} | Mandates E{ep["n"]}'   # 19 Dec: topic first, shorter
    desc = (f'Episode {ep["n"]} of Mandates, our Hinglish series on selling a flat in Gurgaon: {ep["english"].lower()}. '
            f'Watch the {ep["length"]} video and read the full transcript.')[:160]
    soc = ''.join(f'<a href="{E(social[k])}" target="_blank" rel="noopener">{label}</a>' for k, label in PLATFORMS if social.get(k))
    others = [e for e in EPISODES if e is not ep]
    nav = ' '.join(f'<a class="ffloc-btn ghost" href="/series/{SERIES["slug"]}/{e["slug"]}/">Episode {e["n"]}: {E(e["title"])}</a>' for e in others)
    sections = f'''    <section class="ffloc-sec" aria-labelledby="ffs-watch">{STYLE}
      <div class="ffs-two">
        <div><video class="ffs-video" controls preload="none" playsinline poster="{E(ep["poster"])}"><source src="{E(ep["video"])}" type="video/mp4"></video></div>
        <div>
          <h2 id="ffs-watch">What happens in this episode</h2>
          <p>{E(ep["summary"])}</p>
          <h2>What you learn</h2>
          <ul class="ffs-learn">{"".join(f"<li>{E(x)}</li>" for x in ep["learn"])}</ul>
          {f'<h2>Watch on</h2><p class="ffs-soc">{soc}</p>' if soc else ''}
        </div>
      </div>
    </section>
    <section class="ffloc-sec ffs-tr" aria-labelledby="ffs-tr">
      <h2 id="ffs-tr">Full transcript</h2>
      <p class="ffloc-note">As subtitled in the video, in Roman Hinglish. Times are minutes:seconds.</p>
      {transcript_html(ep)}
      <p class="ffloc-browse"><a class="ffloc-btn ghost" href="/series/{SERIES["slug"]}/">All episodes</a> {nav}</p>
    </section>
'''
    crumbs = [('Home', '/'), ('Series: Mandates', f'/series/{SERIES["slug"]}/'), (f'Episode {ep["n"]}', path)]
    n = area.page(tpl, path, title, desc, crumbs, full, f'Infotainment series · Season {SERIES["season"]} · Episode {ep["n"]}',
                  f'{ep["english"].capitalize()}. A {ep["length"]} Hinglish episode by Family&Flats, Gurgaon, with subtitles.',
                  [(ep['length'], 'minutes'), (f'E{ep["n"]}', 'of Season 1')], sections, ep['faqs'],
                  f'Hi Family&Flats, I watched Mandates episode {ep["n"]}. I want to talk about my flat: ', ep['poster'])
    # VideoObject for Google (video results) next to the page's own structured data
    f = os.path.join(ROOT, path.strip('/'), 'index.html')
    raw = open(f, encoding='utf-8').read()
    vo = {'@context': 'https://schema.org', '@type': 'VideoObject', 'name': full, 'description': ep['summary'],
          'thumbnailUrl': SITE + ep['poster'], 'uploadDate': ep['date'] + 'T19:00:00+05:30', 'duration': ep['duration'],
          'contentUrl': SITE + ep['video'], 'inLanguage': 'hi-Latn', 'publisher': {'@type': 'Organization', 'name': 'Family&Flats', 'url': SITE + '/'}}
    tag = '<script type="application/ld+json" id="ffs-video-ld">' + json.dumps(vo, ensure_ascii=False).replace('</', '<\\/') + '</script>'
    nxt = re.sub(r'<script type="application/ld\+json" id="ffs-video-ld">.*?</script>', lambda m: tag, raw, flags=re.S) if 'id="ffs-video-ld"' in raw else raw.replace('</head>', tag + '\n</head>', 1)
    if nxt != raw:
        open(f, 'w', encoding='utf-8', newline='\n').write(nxt)
        n = 1
    return n, path


def hub_page(tpl):
    path = f'/series/{SERIES["slug"]}/'
    items = ''.join(
        f'<a class="ffloc-flat" href="/series/{SERIES["slug"]}/{e["slug"]}/"><img src="{E(e["poster"])}" alt="Mandates episode {e["n"]}: {E(e["title"])}" loading="lazy" width="320" height="568" style="aspect-ratio:9/16;object-fit:cover">'
        f'<span class="ffloc-tag">Episode {e["n"]} · {E(e["length"])}</span><b>{E(e["title"])}</b><span>{E(e["english"].capitalize())}</span></a>'
        for e in sorted(EPISODES, key=lambda e: -e['n']))
    sections = f'''    <section class="ffloc-sec" aria-labelledby="ffs-eps">
      <h2 id="ffs-eps">All episodes</h2>
      <div class="ffloc-flats">{items}</div>
    </section>
'''
    faqs = [('What is the Mandates series?', 'A short Hinglish infotainment series by Family&Flats, Gurgaon, about selling a flat: what an exclusive mandate is, the fears owners have, and how owners and agents can work together. Each episode is about 3 minutes.'),
            ('How often do new episodes come?', 'New episodes are added regularly; each one answers one common owner question.')]
    return area.page(tpl, path, 'Mandates: Hinglish series on selling your flat | Family&Flats', 'Mandates, a Hinglish infotainment series by Family&Flats Gurgaon on selling a flat: exclusive mandates and the common fears of owners.',
                     [('Home', '/'), ('Series: Mandates', path)], 'Mandates: a series on selling your flat', 'Infotainment series · Season 1',
                     'Short Hinglish episodes about selling a flat in Gurgaon, with subtitles and full transcripts.',
                     [(str(len(EPISODES)), 'episodes'), ('~3 min', 'each')], sections, faqs,
                     'Hi Family&Flats, I watched the Mandates series. I want to talk about my flat: ', EPISODES[-1]['poster']), path


def special_page(tpl, sp, social):
    path = f'/series/{SPECIALS_SLUG}/{sp["slug"]}/'
    full = f'{sp["festival"]} Special : {sp["title"]}'
    soc = ''.join(f'<a href="{E(social[k])}" target="_blank" rel="noopener">{label}</a>' for k, label in PLATFORMS if social.get(k))
    sections = f'''    <section class="ffloc-sec" aria-labelledby="ffs-watch">{STYLE}
      <div class="ffs-two">
        <div><video class="ffs-video" controls preload="none" playsinline poster="{E(sp["poster"])}"><source src="{E(sp["video"])}" type="video/mp4"></video></div>
        <div>
          <h2 id="ffs-watch">The story</h2>
          <p>{E(sp["summary"])}</p>
          <h2>{E(sp["learn_h"])}</h2>
          <ul class="ffs-learn">{"".join(f"<li>{E(x)}</li>" for x in sp["learn"])}</ul>
          {f'<h2>Watch on</h2><p class="ffs-soc">{soc}</p>' if soc else ''}
        </div>
      </div>
    </section>
    <section class="ffloc-sec ffs-tr" aria-labelledby="ffs-tr">
      <h2 id="ffs-tr">Full transcript</h2>
      <p class="ffloc-note">As subtitled in the video, in Roman Hinglish. Times are minutes:seconds.</p>
      {transcript_html(sp)}
      <p class="ffloc-browse"><a class="ffloc-btn ghost" href="/series/{SPECIALS_SLUG}/">All festive specials</a> <a class="ffloc-btn ghost" href="/series/{SERIES["slug"]}/">Our Mandates series</a></p>
    </section>
'''
    n = area.page(tpl, path, f'{sp["title"]}: {sp["english"]} | Family&Flats',
                  f'{sp["title"]}, a {sp["length"]} {sp["festival"]} story in Hinglish by Family&Flats, Gurgaon. Watch the video and read the full transcript.'[:160],
                  [('Home', '/'), (SPECIALS_NAME, f'/series/{SPECIALS_SLUG}/'), (sp['title'], path)], full,
                  f'{SPECIALS_NAME} · {sp["festival"]}', f'{sp["english"][0].upper()}{sp["english"][1:]}. {sp["length"]} minutes, in Hinglish, with subtitles.',
                  [(sp['length'], 'minutes'), (sp['uploaded'][8:10] + ' ' + ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'][int(sp['uploaded'][5:7]) - 1], sp['festival'])], sections, sp['faqs'],
                  f'Hi Family&Flats, I watched {sp["title"]}. ', sp['poster'])
    f = os.path.join(ROOT, path.strip('/'), 'index.html')
    raw = open(f, encoding='utf-8').read()
    vo = {'@context': 'https://schema.org', '@type': 'VideoObject', 'name': full, 'description': sp['summary'],
          'thumbnailUrl': SITE + sp['poster'], 'uploadDate': sp['uploaded'], 'duration': sp['duration'],
          'contentUrl': SITE + sp['video'], 'inLanguage': 'hi-Latn', 'publisher': {'@type': 'Organization', 'name': 'Family&Flats', 'url': SITE + '/'}}
    tag = '<script type="application/ld+json" id="ffs-video-ld">' + json.dumps(vo, ensure_ascii=False).replace('</', '<\\/') + '</script>'
    nxt = re.sub(r'<script type="application/ld\+json" id="ffs-video-ld">.*?</script>', lambda m: tag, raw, flags=re.S) if 'id="ffs-video-ld"' in raw else raw.replace('</head>', tag + '\n</head>', 1)
    if nxt != raw:
        open(f, 'w', encoding='utf-8', newline='\n').write(nxt)
        n = 1
    return n, path


def specials_hub(tpl):
    path = f'/series/{SPECIALS_SLUG}/'
    items = ''.join(
        f'<a class="ffloc-flat" href="/series/{SPECIALS_SLUG}/{e["slug"]}/"><img src="{E(e["poster"])}" alt="{E(e["festival"])} special: {E(e["title"])}" loading="lazy" width="320" height="568" style="aspect-ratio:9/16;object-fit:cover">'
        f'<span class="ffloc-tag">{E(e["festival"])} · {E(e["length"])}</span><b>{E(e["title"])}</b><span>{E(e["english"][0].upper() + e["english"][1:])}</span></a>'
        for e in reversed(SPECIALS))
    sections = f'''    <section class="ffloc-sec" aria-labelledby="ffs-eps">
      <h2 id="ffs-eps">Our festive stories</h2>
      <div class="ffloc-flats">{items}</div>
      <p class="ffloc-browse"><a class="ffloc-btn ghost" href="/series/{SERIES["slug"]}/">Our Mandates series: selling a flat</a></p>
    </section>
'''
    faqs = [('What are Festive Specials?', 'Short Hinglish stories by Family&Flats, Gurgaon, made for festivals. They are about home, family and neighbours, and not about selling a flat.')]
    return area.page(tpl, path, 'Festive Specials: short festival stories from Gurgaon | Family&Flats',
                     'Festive Specials by Family&Flats, Gurgaon: short Hinglish stories about home and family for festivals, with subtitles and full transcripts.',
                     [('Home', '/'), (SPECIALS_NAME, path)], 'Festive Specials', 'Short stories for festivals',
                     'Small stories about home and family, with subtitles and full transcripts.',
                     [(str(len(SPECIALS)), 'story' if len(SPECIALS) == 1 else 'stories'), ('~3 min', 'each')], sections, faqs,
                     'Hi Family&Flats, I watched your festive story. ', SPECIALS[-1]['poster']), path


def main():
    tpl = open(os.path.join(ROOT, 'locations/golf-course-extension-road-gurugram/index.html'), encoding='utf-8-sig').read()
    social = social_links()
    written, urls = 0, []
    n, u = hub_page(tpl); written += n; urls.append(u)
    for ep in EPISODES:
        n, u = episode_page(tpl, ep, social.get(ep['social'], {})); written += n; urls.append(u)
    n, u = specials_hub(tpl); written += n; urls.append(u)
    for sp in SPECIALS:
        n, u = special_page(tpl, sp, social.get(sp['social'], {})); written += n; urls.append(u)
    sm = os.path.join(ROOT, 'sitemap.xml')
    s = open(sm, encoding='utf-8').read()
    add = ''.join(f'  <url><loc>{SITE}{u}</loc><changefreq>weekly</changefreq><priority>0.7</priority></url>\n' for u in urls if f'<loc>{SITE}{u}</loc>' not in s)
    if add:
        open(sm, 'w', encoding='utf-8', newline='').write(s.replace('</urlset>', add + '</urlset>', 1))
    print(f'SERIES_PAGES_DONE pages={len(urls)} written={written} sitemap_added={add.count("<url>")}')


if __name__ == '__main__':
    main()
