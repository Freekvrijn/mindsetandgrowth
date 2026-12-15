"""Werk periode 2 bij vanuit de DOCX-bestanden in de bronmap."""
from pathlib import Path
from hashlib import sha256
import json
import re
import shutil
import sys
import unicodedata
from docx_reader import read_document

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SOURCE = Path('/Users/freekvanrijn/Documents/School/Jaar 4/Minor - AI Marketing en Salesadviseur/Periode 2/Mindset & Growth')

KNOWN = {
 '01 Reflectie gastcollege Rens Drost.docx': {
  'id': 'rens-drost', 'title': 'Reflectie gastcollege Rens Drost', 'week': 11,
  'status': 'Uitgewerkt', 'summary': 'De link tussen mijn ICT-achtergrond, Magento en AI.',
  'sources': [('AI Mindset & Growth week 11.pdf', 3)],
 },
 '02 Individuele opdrachten les 2.docx': {
  'id': 'vacatures', 'title': 'Vacatures en individuele reflecties', 'week': 12,
  'status': 'Uitgewerkt', 'summary': 'Vijf vacatures, twee analyses en mijn reflecties.',
  'note': 'Met Thijmen heb ik MailBlue en Social Deal gekozen. Het gezamenlijke whiteboard en de conclusie staan apart.',
  'sources': [('AI Mindset & Growth week 12.pdf', 15), ('AI Mindset & Growth week 12.pdf', 17)],
 },
 '02 Week 12 Vacatures clusteren - Freek en Thijmen.docx': {
  'id': 'week-12-vacatures-clusteren', 'title': 'Vacatures clusteren met Thijmen', 'week': 12,
  'status': 'Uitgewerkt', 'summary': 'Duo-whiteboard met vier clusters en een conclusie over tien vacatures.',
  'sources': [('AI Mindset & Growth week 12.pdf', 16)],
 },
 '03 Huiswerk AI in de praktijk.docx': {
  'id': 'ai-in-de-praktijk', 'title': 'AI in de praktijk bij Carrefour', 'week': 12,
  'status': 'Uitgewerkt', 'summary': 'Een praktijkvoorbeeld over AI en productinformatie voor webshops.',
  'sources': [('AI Mindset & Growth week 12.pdf', 19)],
 },
 '04 Week 14 Reflectie en aangescherpt advies Perspective Mix.docx': {
  'id': 'feedback-alexandra', 'title': 'Perspective Mix. Reflectie en aangescherpt advies', 'week': 14,
  'status': 'Uitgewerkt', 'summary': 'De groepspitch, feedback van Alexandra en een aangescherpte proef met adverteerders.',
  'note': 'De acht dia’s staan in de Word-download. De originele groepspitch is ook als PowerPoint beschikbaar.',
  'attachments': ['04 Week 14 Groepspitch TikTok Perspective Mix.pptx'],
  'sources': [('AI Mindset & Growth week 14.pdf', 3), ('AI Mindset & Growth week 14.pdf', 5)],
 },
 '05 Week 13 Mijn toegevoegde waarde concept.docx': {
  'id': 'week-13-profiel', 'title': 'Mijn toegevoegde waarde', 'week': 13,
  'status': 'Uitgewerkt', 'summary': 'Een profieltekst met LeadFocus als concreet voorbeeld.',
  'note': 'De profieltekst is aangescherpt op basis van de feedback van Sjoerd de Bruijn.',
  'sources': [('AI Mindset & Growth week 13.pdf', 10)],
 },
 '06 Week 13 LinkedIn profiel en post concept.docx': {
  'id': 'week-13-linkedin', 'title': 'LinkedIn profiel en post', 'week': 13,
  'status': 'Uitgewerkt', 'summary': 'Kopregel, Info, projectomschrijving en een post over de minor.',
  'note': 'Afgerond als concept, met een vergelijking van de kopregels en reflectie op de keuzes.',
  'sources': [('AI Mindset & Growth week 13.pdf', 11)],
 },
 '07 Week 13 CV Freek van Rijn.docx': {
  'id': 'week-13-cv', 'title': 'Mijn CV', 'week': 13,
  'status': 'Uitgewerkt', 'summary': 'Een CV gericht op ICT, e-commerce en AI.',
  'sources': [('AI Mindset & Growth week 13.pdf', 12)],
 },
 '08 Week 13 CV verantwoording en reflectie.docx': {
  'id': 'week-13-cv-reflectie', 'title': 'Verantwoording en reflectie op mijn CV', 'week': 13,
  'status': 'Uitgewerkt', 'summary': 'Mijn keuzes in het CV en het gebruik van AI.',
  'sources': [('AI Mindset & Growth week 13.pdf', 12)],
 },
 '09 Week 13 Motivatiebrief MailBlue concept.docx': {
  'id': 'week-13-motivatiebrief', 'title': 'Motivatiebrief voor MailBlue', 'week': 13,
  'status': 'Uitgewerkt', 'summary': 'Oefenbrief en reflectie bij de gekozen vacature uit week 12.',
  'note': 'Dit is een motivatiebrief voor de schoolopdracht. Er is geen sollicitatie verstuurd.',
  'sources': [('AI Mindset & Growth week 13.pdf', 13)],
 },
 'p2, week 5 - opdracht 1 (Intake en samenvatting Kippenhuis Hok-Studio).docx': {
  'id': 'week-15-intake-hok-studio',
  'title': 'Intake en samenvatting Kippenhuis Hok-Studio',
  'week': 15,
  'status': 'Concept',
  'summary': 'Groepsintake voor de eigen case: van klantvraag tot conceptofferte.',
  'note': 'Dit is groepswerk en nog een concept. Aannames en punten om te onderzoeken staan erbij en zijn nog niet gecontroleerd. De praatplaat staat als pdf in mijn gebundelde portfolio.',
  'sources': [('AI Mindset & Growth week 15_.pdf', 7)],
 },
 'p2, week 5 - opdracht 2 (Mijn leerdoelen Hok-Studio).docx': {
  'id': 'week-15-leerdoelen-hok-studio',
  'title': 'Mijn leerdoelen voor Hok-Studio',
  'week': 15,
  'status': 'Uitgewerkt',
  'summary': 'Twee UNESCO-leerdoelen over prijzen en de controle van offertes.',
  'sources': [('AI Mindset & Growth week 15_.pdf', 5), ('AI Mindset & Growth week 15_.pdf', 9)],
 },
 'p2, week 5 - opdracht 3 (Feedback op mijn ontwikkeling).docx': {
  'id': 'week-15-feedback-ontwikkeling',
  'title': 'Feedback op mijn ontwikkeling',
  'week': 15,
  'status': 'Uitgewerkt',
  'summary': 'Reflectie op de feedback van Jorn en een aangescherpte oefenactie voor Hok-Studio.',
  'note': 'De gedigitaliseerde notities staan onder de reflectie. De oorspronkelijke foto staat in de Word-download.',
  'sources': [('AI Mindset & Growth week 15_.pdf', 10), ('AI Mindset & Growth week 15_.pdf', 12)],
 },
 'p2, week 15 - Bewijsstukken Hok-Studio - Freek van Rijn.docx': {
  'id': 'week-15-bewijsstukken-hok-studio',
  'title': 'Bewijsstukken Hok-Studio',
  'week': 15,
  'status': 'Uitgewerkt',
  'summary': 'Drie 3D-prototypes, de keuze voor Jorns versie, Gemini, prijstests en offertecontrole.',
  'note': 'De schermafbeeldingen staan in de Word-download. De test met een groepsgenoot staat nog open.',
  'sources': [('AI Mindset & Growth week 15_.pdf', 7), ('AI Mindset & Growth week 15_.pdf', 13)],
 },
 'p2, week 5 - huiswerk (Bewijs bij mijn leerdoelen).docx': {
  'id': 'week-15-bewijs-leerdoelen',
  'title': 'Bewijs bij mijn leerdoelen',
  'week': 15,
  'status': 'Uitgewerkt',
  'summary': 'Bewijs en conclusie per leerdoel, met één concrete ontwikkelactie.',
  'note': 'Prijsregels behaald in de demo. Offertecontrole deels behaald. De screenshots staan in de Word-download.',
  'sources': [('AI Mindset & Growth week 15_.pdf', 13)],
 },
}

def slug(text):
 ascii_text = unicodedata.normalize('NFKD', text).encode('ascii', 'ignore').decode()
 return re.sub(r'[^a-z0-9]+', '-', ascii_text.lower()).strip('-')

def sync(source):
 source = source.resolve()
 documents = sorted((source / 'Uitwerkingen').glob('*.docx'))
 if not documents:
  raise SystemExit(f'Geen Word-bestanden gevonden in {source / "Uitwerkingen"}')
 destination = ROOT / 'portfolio' / 'periode-2'
 downloads = destination / 'opdrachten'
 lessons = destination / 'presentaties'
 downloads.mkdir(parents=True, exist_ok=True)
 lessons.mkdir(parents=True, exist_ok=True)
 entries = []
 used_ids = set()
 for document in documents:
  if document.name.startswith('~$'):
   continue
  html = read_document(document)
  entry = dict(KNOWN.get(document.name, {}))
  if not entry:
   title_match = re.search(r'<h2>(.*?)</h2>', html, re.S)
   title = re.sub('<[^>]+>', '', title_match[1]) if title_match else document.stem
   week_match = re.search(r'\bweek\s+(\d+)\b', html[:1000], re.I)
   entry = {'id': slug(document.stem), 'title': title,
            'week': int(week_match[1]) if week_match else None,
            'status': 'Nog invullen' if 'invul' in document.stem.lower() else 'Concept' if 'concept' in document.stem.lower() else 'Uitgewerkt',
            'summary': '', 'sources': []}
  if entry['id'] in used_ids:
   raise SystemExit(f'Dubbele opdracht-id: {entry["id"]}')
  used_ids.add(entry['id'])
  shutil.copy2(document, downloads / document.name)
  for attachment in entry.pop('attachments', []):
   shutil.copy2(document.with_name(attachment), downloads / attachment)
  entry.update({'name': document.name, 'url': f'portfolio/periode-2/opdrachten/{document.name}',
                'html': html, 'sha256': sha256(document.read_bytes()).hexdigest()})
  entry['sources'] = [{'name': name, 'url': f'portfolio/periode-2/presentaties/{name}', 'page': page}
                      for name, page in entry['sources']]
  entries.append(entry)
 # Binnen een week komt het huiswerk na de opdrachten.
 first_seen = {}
 for index, entry in enumerate(entries):
  first_seen.setdefault(entry['week'], index)
 entries.sort(key=lambda entry: (first_seen[entry['week']], 'huiswerk' in entry['name'].lower()))
 for presentation in sorted(source.glob('AI Mindset & Growth*.pdf')):
  shutil.copy2(presentation, lessons / presentation.name)
 for entry in entries:
  for ref in entry['sources']:
   if not (ROOT / ref['url']).is_file():
    raise SystemExit(f'Lesmateriaal ontbreekt: {ref["name"]}')
 payload = {'entries': entries}
 serialized = json.dumps(payload, ensure_ascii=False, indent=2)
 (ROOT / 'data' / 'periode2.json').write_text(serialized + '\n')
 (ROOT / 'data' / 'periode2.js').write_text('window.PERIODE2_DATA = ' + serialized + ';\n')
 index_file = ROOT / 'index.html'
 index = index_file.read_text()
 for relative in ['data/periode2.js', 'data/content.js', 'app.js', 'portfolio.css']:
  version = sha256((ROOT / relative).read_bytes()).hexdigest()[:12]
  index = re.sub(r'((?:src|href)="' + re.escape(relative) + r')(?:\?v=[^"\s]*)?"',
                 lambda m: m[1] + '?v=' + version + '"', index)
 index_file.write_text(index)
 print(f'Periode 2 bijgewerkt: {len(entries)} Word-bestanden en {len(list(source.glob("AI Mindset & Growth*.pdf")))} lespresentaties gesynchroniseerd.')

if __name__ == '__main__':
 sync(Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_SOURCE)
