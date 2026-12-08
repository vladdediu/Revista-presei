# Rețeta unei ediții

O ediție înseamnă **10 știri din România și 10 din lume**, din ultimele 24 de ore, fiecare cu un rezumat în limba română scris **numai din ce spun sursele**. Ediția se scrie în baza de date a paginii, în documentul `press/latest`. Pagina o citește de acolo.

Cine rulează rețeta primește din prompt **slug-ul paginii**. Slug-ul nu stă în acest repo, pentru că repo-ul e public.

## 1. Descarcă feed-urile

```bash
rm -rf out && python3 -I tools/fetch.py out 24
```

Scriptul citește sursele din `tools/feeds.json` și refuză redirecționările spre alte domenii. Pentru fiecare sursă afișează `OK` sau `EȘEC`. Scrie două fișiere: `out/all.json` (articolele) și `out/sources.json` (starea surselor).

- Dacă au mers **mai puțin de 12 surse**, oprește-te. Nu scrie nimic în baza de date: ediția veche rămâne. Raportează ce a eșuat.
- Nu încerca să ocolești o sursă care refuză (403, 429, protecție anti-bot). Las-o deoparte.

## 2. Alege topul

```bash
python3 -I tools/list.py out/all.json ro   # România
python3 -I tools/list.py out/all.json w    # lumea
```

Grupează titlurile pe teme: aceeași întâmplare, relatată de mai multe redacții, e **o singură știre**. Ordonează după:

1. **Impactul asupra oamenilor**: bani, taxe, prețuri, sănătate, siguranță, drepturi, avertizări meteo severe.
2. **Greutatea politică sau geopolitică.**
3. **Câte redacții din listă au relatat-o.** E un semnal de importanță, nu o dovadă.
4. **Noutatea:** s-a întâmplat sau s-a anunțat în ultimele 24 de ore.

Nu intră în top:
- horoscop, rețete, ghiduri de cumpărături, reality show;
- advertoriale și conținut sponsorizat (de exemplu „5 știri by…”, prezentări de firme);
- opinii, editoriale, retrospective („Digistoria”);
- știri-serviciu fără eveniment („ce acte expiră”, „cum alegi…”).

**România:** știri despre România sau care o privesc direct. Știrile externe fără legătură cu România merg la secțiunea Lumea.

**Lumea:** cel mult 4 știri din aceeași regiune. Dacă au importanță reală, include știri din Africa, Asia și America Latină, nu doar din Europa și SUA.

## 3. Citește înainte să scrii

Pentru fiecare știre aleasă, citește 1–3 articole din grupul ei:

```bash
python3 -I tools/show.py out/all.json 12,57      # textul din feed
python3 -I tools/article.py out/all.json 12,57   # textul articolului, unde se poate citi
```

**Sursa principală** e articolul cel mai complet pe care l-ai putut citi. Articolele BBC, DW și NYT stau pe domenii pe care rețeaua nu le permite. Folosește-le doar prin descrierea din feed și pune ca sursă principală o redacție citită integral. Celelalte redacții care au scris despre aceeași temă intră în `alsoReportedBy`.

## 4. Scrie

- **Limba:** română corectă, cu diacritice cu virgulă (ș, ț), nu cu sedilă (ş, ţ).
- **Titlul** e al tău: informativ, cel mult 120 de caractere, fără clickbait și fără majuscule de efect.
- **Rezumatul** are 60–140 de cuvinte, în 1–3 paragrafe separate prin `\n`. Pagina îl citește și cu voce tare, deci scrie propoziții care sună bine rostite. Fără liste și fără paranteze lungi.
- **Doar fapte din textele citite.** Nu adăuga context, cifre sau nume din memorie. Dacă un detaliu nu apare în sursă, nu apare nici în rezumat.
- **Atribuie afirmațiile:** „spune X”, „potrivit Y”, „Z susține”.
- **Spune explicit** ce vine „din surse”, ce nu e confirmat oficial și ce cifre provin de la o parte implicată în conflict.
- **Dacă sursele se contrazic**, spune asta sau lasă detaliul deoparte. Nu alege tu varianta.
- **Citatele** traduse în română rămân fidele sensului, fără înfrumusețări.
- **Timpul:** folosește ziua săptămânii („marți”), nu „azi” sau „ieri”. Pagina afișează singură cât de veche e știrea.
- **Fără opinii și fără concluzii proprii.**

## 5. Formatul documentului `press/latest`

```json
{
  "updatedAt": "2026-12-08T21:55:00Z",
  "window": "24h",
  "sources": [{"name": "Digi24", "country": "RO", "ok": true}],
  "ro":    [ ȘTIRE × 10 ],
  "world": [ ȘTIRE × 10 ]
}
```

O ȘTIRE arată așa:

```json
{
  "id": "ro-2026-12-08-taxe-locale",
  "rank": 1,
  "category": "Economie",
  "title": "…",
  "summary": "Primul paragraf.\nAl doilea paragraf.",
  "source": "Libertatea",
  "country": "RO",
  "url": "https://…",
  "publishedAt": "2026-12-08T15:18:23Z",
  "alsoReportedBy": ["Digi24", "Adevărul"],
  "originalTitle": "…",
  "originalLang": "engleză"
}
```

- `id`: `ro-` sau `w-`, apoi data, apoi 2–4 cuvinte, fără diacritice. Trebuie să fie unic.
- `rank`: de la 1 la 10, în ordinea importanței.
- `category`: una dintre:
  - România: Politică, Economie, Social, Sănătate, Justiție, Externe, Securitate, Vreme, Sport, Cultură, Tehnologie, Mediu, Educație.
  - Lumea: Europa, SUA, Orientul Mijlociu, Asia, Africa, America Latină, Ucraina, Tehnologie, Sănătate, Economie, Mediu.
- `source`, `country`, `url`, `publishedAt`: copiate exact din `out/all.json`. **Nu construi niciodată un URL.** Linkurile de urmărire (`?utm_…`, `?traffic_source=…`) pot fi scoase.
- `originalTitle` și `originalLang` se completează numai când sursa principală nu e în română.
- `sources`: `name`, `country` și `ok` pentru fiecare sursă din `out/sources.json`.
- `updatedAt`: ora UTC de la finalul rulării.

## 6. Scrie în baza de date și verifică

Folosește unealta de bază de date a artifact-ului pe care o ai: `ArtifactData` (unealta integrată) sau `db_get` / `db_write` (conectorul claude-artifacts). Pașii sunt aceiași.

1. Citește documentul cu `db_get` (slug din prompt, path `press/latest`) și notează `version`.
2. Scrie cu `db_write`: o singură operație `set` pe `press/latest`, cu `ifVersion` = versiunea citită. Dacă documentul nu există, scrie fără `ifVersion`.
3. Citește din nou cu `db_get` și `asLevel: "view"`. Verifică că sunt 10 + 10 știri și că fiecare `url` începe cu `https://` și apare în `out/all.json`.

## 7. Ce nu faci

- Nu modifici pagina (`index.html`) și nu publici versiuni noi ale ei.
- Nu faci commit sau push în acest repo.
- Nu inventezi știri ca să completezi topul. Dacă într-o zi n-ai 10 știri serioase, pui mai puține (minimum 5).
- Nu ocolești blocajele site-urilor și nu schimbi setările de rețea.
