"""Constitutional laws for the implementation of the Constitution of Montenegro (Ustav, član 158).

Recreates, in the repository's layout for laws (zakon/<year of publication>/<PIS id>/README.md + clan-NNN.md),
the constitutional laws adopted with the Constitution and its amendments, as published in the Službeni list
Crne Gore and served by the official legal information system (sluzbenilist.me, PIS):

  334833  Ustavni zakon za sprovođenje Ustava Crne Gore            (SL CG 1/2007,   in force 2007-10-22)
  336182  Ustavni zakon za sprovođenje Amandmana I do XVI          (SL CG 38/2013,  in force 2013-07-31)
  397528  Ustavni zakon za sprovođenje Amandmana XVII do XXI       (SL CG 126/2026, in force 2026-08-24)

and the six constitutional laws amending the 2007 law (each held as published, in its own script; the 2007 law is
held in Cyrillic as published in SL CG 1/2007, so their changes are not merged into it):

  338778  SL CG 9/2008  (in force 2008-02-09)   333464  SL CG 4/2009   (2009-01-26)   338370  SL CG 71/2009 (2009-10-22)
  302892  SL CG 22/2010 (2010-04-26)            338658  SL CG 80/2010  (2010-12-31)   335498  SL CG 27/2011 (2011-05-31)

The text layer of each official PDF (https://www.sluzbenilist.me/propisi/<id>/download) is kept, as extracted,
in tools/constitution/sources/<id>.txt; the sha256 of each PDF is recorded below and in the act's README. This
script splits that text into articles (a paragraph ends where a line ends with . : or ; and the next line starts
a new sentence; a numbered item "1) " always starts a line) and, with --commit, makes one commit per act, oldest first.

With --notes it writes ustav/notes.json: the Službeni list publication notes of the Constitution and its amendments
(as given by the PIS), and adds one line about it to ustav/README.md.

Usage (stdlib only), from the repository root:
    python tools/constitution/append.py [--check-pdf <dir with downloaded PDFs>] [--only ID ...] [--commit]
"""
import argparse, hashlib, os, re, subprocess

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
ACTS = [
    dict(id='334833', year='2007', date='2007-10-22', published='2007-10-25', gazette='Službeni list Crne Gore, broj 1/2007',
         title='Ustavni zakon za sprovođenje Ustava Crne Gore', script='cyr',
         author='Ustavni zakon za sprovođenje Ustava Crne Gore <ustavni-zakon-2007@sluzbenilist.invalid>',
         sha='7c1a1648b04f73547288a3a2d25728293716860d28ea9769032705a46619036d',
         note='Text as first published (SL CG 1/2007). Later amendments (SL CG 9/2008, 4/2009, 71/2009 and 22/2010) '
              'are not applied here.'),
    dict(id='336182', year='2013', date='2013-07-31', published='2013-08-02', gazette='Službeni list Crne Gore, broj 38/2013',
         title='Ustavni zakon za sprovođenje Amandmana I do XVI na Ustav Crne Gore', script='lat',
         author='Ustavni zakon za sprovođenje Amandmana I do XVI <ustavni-zakon-2013@sluzbenilist.invalid>',
         sha='42326237498fa592b31e442beed7f572eac5959cdf26be341112bf77d303b2e1',
         note='In force on the day of proclamation (član 9), 31 July 2013 (proclamation decision of that day).'),
    dict(id='397528', year='2026', date='2026-08-24', published='2026-08-26', gazette='Službeni list Crne Gore, broj 126/2026',
         title='Ustavni zakon za sprovođenje Amandmana XVII do XXI na Ustav Crne Gore', script='lat',
         author='Ustavni zakon za sprovođenje Amandmana XVII do XXI <ustavni-zakon-2026@sluzbenilist.invalid>',
         sha='8748e137588093c9d3a49db6b0aaa37e3487b4e611d01c26942b8a2a6225c16e',
         note='In force on the day of proclamation (član 4), 24 August 2026 (PIS: Datum stupanja na snagu 24.08.2026).'),
    dict(id='338778', year='2008', date='2008-02-09', enacted='2008-02-05', published='2008-02-08', gazette='Službeni list Crne Gore, broj 9/2008',
         title='Ustavni zakon o izmjeni Ustavnog zakona za sprovođenje Ustava Crne Gore', script='lat', kind='amendment',
         author='Ustavni zakon o izmjeni Ustavnog zakona za sprovođenje Ustava (SL CG 9/2008) <ustavni-zakon-2008-9@sluzbenilist.invalid>',
         sha='0aa859429b9fd66e1cfa78f3312e1881261a38eb1d0c3773bd25aa5b7606bd69',
         note='Amends the Ustavni zakon za sprovođenje Ustava Crne Gore (zakon/2007/334833). In force on the day after publication (član 2).'),
    dict(id='333464', year='2009', date='2009-01-26', enacted='2009-01-26', published='2009-01-26', gazette='Službeni list Crne Gore, broj 4/2009',
         title='Ustavni zakon o izmjeni Ustavnog zakona za sprovođenje Ustava Crne Gore', script='lat', kind='amendment',
         author='Ustavni zakon o izmjeni Ustavnog zakona za sprovođenje Ustava (SL CG 4/2009) <ustavni-zakon-2009-4@sluzbenilist.invalid>',
         sha='ffc0b4fbb786747f6ee4fd70b017cd51304382df27e0564c79079914ebae91af',
         note='Amends the Ustavni zakon za sprovođenje Ustava Crne Gore (zakon/2007/334833). In force on the day of publication (član 2).'),
    dict(id='338370', year='2009', date='2009-10-22', enacted='2009-10-22', published='2009-10-22', gazette='Službeni list Crne Gore, broj 71/2009',
         title='Ustavni zakon o izmjenama Ustavnog zakona za sprovođenje Ustava Crne Gore', script='lat', kind='amendment',
         author='Ustavni zakon o izmjeni Ustavnog zakona za sprovođenje Ustava (SL CG 71/2009) <ustavni-zakon-2009-71@sluzbenilist.invalid>',
         sha='3c506c7c4dc7cb4e650b6404670fd35f6c2d6d48cfea1db7716ea5676e7fb1cc',
         note='Amends the Ustavni zakon za sprovođenje Ustava Crne Gore (zakon/2007/334833). In force on the day of publication (član 3).'),
    dict(id='302892', year='2010', date='2010-04-26', enacted='2010-04-22', published='2010-04-26', gazette='Službeni list Crne Gore, broj 22/2010',
         title='Ustavni zakon o izmjenama Ustavnog zakona za sprovođenje Ustava Crne Gore', script='lat', kind='amendment',
         author='Ustavni zakon o izmjeni Ustavnog zakona za sprovođenje Ustava (SL CG 22/2010) <ustavni-zakon-2010-22@sluzbenilist.invalid>',
         sha='310a0c5bda4e6ecc307db63b1486df8ebb2bf107eeb9228ac0ac884a9320bea6',
         note='Amends the Ustavni zakon za sprovođenje Ustava Crne Gore (zakon/2007/334833). In force on the day of publication (član 3).'),
    dict(id='338658', year='2010', date='2010-12-31', enacted='2010-12-29', published='2010-12-31', gazette='Službeni list Crne Gore, broj 80/2010',
         title='Уставни закон о измјени Уставног закона за спровођење Устава Црне Горе', script='cyr', kind='amendment',
         author='Ustavni zakon o izmjeni Ustavnog zakona za sprovođenje Ustava (SL CG 80/2010) <ustavni-zakon-2010-80@sluzbenilist.invalid>',
         sha='6e81ef7ab0c44c3658768c0e244fe163a4ff72792fa67444753ac765fdc15d04',
         note='Amends the Ustavni zakon za sprovođenje Ustava Crne Gore (zakon/2007/334833). In force on the day of publication (član 2).'),
    dict(id='335498', year='2011', date='2011-05-31', enacted='2011-05-31', published='2011-06-01', gazette='Službeni list Crne Gore, broj 27/2011',
         title='Ustavni zakon o izmjeni Ustavnog zakona za sprovođenje Ustava Crne Gore', script='lat', kind='amendment',
         author='Ustavni zakon o izmjeni Ustavnog zakona za sprovođenje Ustava (SL CG 27/2011) <ustavni-zakon-2011-27@sluzbenilist.invalid>',
         sha='a9d5d4705e4b81a73521a73c8659ce4581e9d5393c45458c9848a43ab961b6db',
         note='Amends the Ustavni zakon za sprovođenje Ustava Crne Gore (zakon/2007/334833). In force on the day of adoption (član 2).'),
]
ART = re.compile(r'^(?:Član|Члан)\s+(\d+)$')
END = re.compile(r'^(?:СУ-СК Број|SU-SK Broj|Broj:|Broj \d)')
NEWSTART = re.compile(r'^(?:\d+\)|[A-ZČĆŠŽĐА-ЯЂЈЉЊЋЏ„"])')


def articles(text):
    lines = [re.sub(r'\s+', ' ', l).strip() for l in text.split('\n')]
    lines = [l for l in lines if l and not re.fullmatch(r'\d+', l)]
    # the law itself starts at its own first article (after the proclamation decision)
    start = next(i for i, l in enumerate(lines) if ART.match(l))
    arts, cur = [], None
    for l in lines[start:]:
        if END.match(l):
            break
        m = ART.match(l)
        if m:
            cur = [int(m.group(1)), []]; arts.append(cur); continue
        paras = cur[1]
        if paras and not re.match(r'\d+\) ', l) and not (re.search(r'[.:;]$', paras[-1]) and NEWSTART.match(l)):
            paras[-1] += ' ' + l
        else:
            paras.append(l)
    return arts


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write(text)


def build(act):
    src = open(os.path.join(ROOT, 'tools', 'constitution', 'sources', act['id'] + '.txt'), encoding='utf-8').read()
    arts = articles(src)
    folder = os.path.join(ROOT, 'zakon', act['year'], act['id'])
    word = 'Члан' if act['script'] == 'cyr' else 'Član'
    rows = []
    for n, paras in arts:
        fn = 'clan-%03d.md' % n
        write(os.path.join(folder, fn), '# %s %d\n%s\n' % (word, n, '\n'.join(paras)))
        rows.append('| %s %d | [%s](%s) | 0 |  |' % (word, n, fn, fn))
    url = 'https://www.sluzbenilist.me/propisi/' + act['id']
    readme = ['# ' + act['title'], '',
              '%s · 1 versions, from %s (latest in force: %s) · <%s>' % (act['title'], act['date'], act['date'], url), '',
              '| Provision | File | Changes | Last changed |', '| --- | --- | ---: | --- |'] + rows + [
              '', 'Constitutional law adopted under Article 158 of the Constitution (Ustav Crne Gore). '
              '%s, published %s. %s' % (act['gazette'], act['published'], act['note']), '',
              'Official text: <%s/download> (sha256 `%s`).' % (url, act['sha'])]
    write(os.path.join(folder, 'README.md'), '\n'.join(readme) + '\n')
    return folder, len(arts)


def tz(day):
    """Central European offset on a day (summer time from the last Sunday of March to the last Sunday of October)."""
    import datetime
    y, m, d = map(int, day.split('-'))
    last_sun = lambda mo: max(datetime.date(y, mo, k) for k in range(25, 32) if datetime.date(y, mo, k).weekday() == 6)
    return '+0200' if last_sun(3) <= datetime.date(y, m, d) < last_sun(10) else '+0100'


def commit(act, n):
    url = 'https://www.sluzbenilist.me/propisi/' + act['id']
    name, mail = act['author'][:-1].split(' <')
    env = dict(os.environ, GIT_AUTHOR_NAME=name, GIT_AUTHOR_EMAIL=mail, GIT_AUTHOR_DATE=act['date'] + 'T12:00:00' + tz(act['date']),
               GIT_COMMITTER_NAME='Lexifina', GIT_COMMITTER_EMAIL='montenegro-law@lexifina.com')
    env.pop('GIT_COMMITTER_DATE', None)
    msg = ('%s\n\n%s (%s), %d articles. Constitutional law under Article 158 of the Constitution.%s\n\n'
           'Law: %s\nKind: %s\nEnacted: %s\nPublished: %s\nIn-force: %s\nSource: %s\n'
           % (act['title'], act['title'], act['gazette'], n, (' ' + act['note']) if act.get('kind') else '', act['title'],
              act.get('kind', 'constitution'), act.get('enacted', act['date']), act['published'], act['date'], url))
    git = ['git', '-C', ROOT, '-c', 'user.name=Lexifina', '-c', 'user.email=montenegro-law@lexifina.com']
    subprocess.run(git + ['add', '--sparse', 'zakon/%s/%s' % (act['year'], act['id']), 'tools/constitution/append.py',
                          'tools/constitution/sources/%s.txt' % act['id']], check=True)
    subprocess.run(git + ['commit', '-q', '-m', msg], check=True, env=env)


PIS = 'https://www.sluzbenilist.me/propisi/'
NOTES = {"status": [], "notes": [
    {"provision": "Ustav Crne Gore (cijeli tekst)",
     "note": "Službeni list Crne Gore, broj 1/2007, registarski broj 1 (matični broj 0/1/2007/1); donosilac: "
             "Skupština Crne Gore (Ustavotvorna skupština); datum objavljivanja 25.10.2007; datum stupanja na snagu "
             "22.10.2007. Ustavni zakon za sprovođenje Ustava: isti broj, registarski broj 2.",
     "source": PIS + "297951"},
    {"provision": "Amandmani I do XVI",
     "note": "Službeni list Crne Gore, broj 38/2013, registarski broj 843 (matični broj 0/38/2013/843); donosilac: "
             "Skupština Crne Gore; datum objavljivanja 02.08.2013; proglašeni 31.07.2013. Ustavni zakon za "
             "sprovođenje Amandmana I do XVI: isti broj, registarski broj 844.",
     "source": PIS + "307536"},
    {"provision": "Amandmani XVII do XXI",
     "note": "Službeni list Crne Gore, broj 126/2026, registarski broj 2206 (matični broj 0/126/2026/2206); "
             "donosilac: Skupština Crne Gore; datum objavljivanja 26.08.2026; usvojeni 24.08.2026. Ustavni zakon za "
             "sprovođenje Amandmana XVII do XXI: isti broj, registarski broj 2207, na snazi od 24.08.2026.",
     "source": PIS + "397527"},
]}
NOTES_LINE = ('Napomene o objavljivanju u Službenom listu Crne Gore (Ustav 1/2007, Amandmani I-XVI 38/2013, '
              'Amandmani XVII-XXI 126/2026): [notes.json](notes.json).')


def write_notes():
    import json
    write(os.path.join(ROOT, 'ustav', 'notes.json'), json.dumps(NOTES, ensure_ascii=False, indent=2) + '\n')
    readme = os.path.join(ROOT, 'ustav', 'README.md')
    t = open(readme, encoding='utf-8').read()
    if NOTES_LINE not in t:
        write(readme, t.rstrip('\n') + '\n\n' + NOTES_LINE + '\n')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--check-pdf')
    ap.add_argument('--commit', action='store_true')
    ap.add_argument('--only', nargs='*', help='PIS ids to build (default: all)')
    ap.add_argument('--notes', action='store_true', help='write ustav/notes.json (gazette publication notes) only')
    a = ap.parse_args()
    if a.notes:
        write_notes()
        return
    for act in ACTS:
        if a.only and act['id'] not in a.only:
            continue
        if a.check_pdf:
            h = hashlib.sha256(open(os.path.join(a.check_pdf, act['id'] + '.pdf'), 'rb').read()).hexdigest()
            assert h == act['sha'], (act['id'], h)
        folder, n = build(act)
        print(act['id'], n, 'articles')
        if a.commit:
            commit(act, n)


if __name__ == '__main__':
    main()
