# Rețeta suplimentelor pe subiecte

Suplimentele sunt **8 subiecte cu câte cel mult 5 știri**, din România și din lume, fiecare cu un rezumat în limba română scris **numai din ce spun sursele**. Se fac **o dată pe zi**, dimineața, și se scriu în documentul `press/topics` din baza de date a paginii. Prima pagină (`press/latest`) rămâne neatinsă: o face rețeta din [`EDITIE.md`](EDITIE.md).

Cine rulează rețeta primește din prompt **slug-ul paginii**. Slug-ul nu stă în acest repo, pentru că repo-ul e public.

Subiectele și feed-urile lor stau în [`tools/subiecte.json`](tools/subiecte.json):

| Cheie | Subiect | Ce intră |
|---|---|---|
| `it` | IT & gadgeturi | telefoane, calculatoare, software, securitate cibernetică, telecom, firme de tehnologie |
| `ai` | AI | inteligență artificială: modele, reguli, efecte asupra muncii și a societății |
| `stiinta` | Știință & spațiu | descoperiri, cercetare, medicină de laborator, spațiu |
| `sport` | Sport | rezultate și decizii importante: echipele naționale, competițiile europene și mondiale, sportivii români |
| `bani` | Bani & consum | ce simte omul în buzunar: prețuri, taxe, salarii, pensii, rate, facturi, drepturile consumatorului |
| `cultura` | Cultură & divertisment | film, seriale, muzică, carte, teatru, expoziții, premii |
| `mediu` | Mediu & climă | climă, poluare, natură, păduri, energie, fenomene extreme |
| `educatie` | Educație | școli, examene, universități, reguli noi pentru elevi și profesori |

## 1. Descarcă feed-urile

```bash
rm -rf out-sub && python3 -I tools/fetch.py out-sub 48 tools/subiecte.json
```

Fereastra e de 48 de ore, ca subiectele lente (Educație, Mediu) să aibă candidați. Preferă însă știrile din ultimele 24 de ore. Scriptul scrie `out-sub/all.json` (articolele, cu lista `topics`), `out-sub/sources.json` (starea fiecărui feed) și `out-sub/topics.json` (pentru fiecare subiect: numele și redacțiile citite).

- Dacă au mers **mai puțin de 30 de feed-uri**, oprește-te și nu scrie nimic: suplimentul vechi rămâne. Raportează ce a eșuat.
- Nu încerca să ocolești o sursă care refuză (403, 429, protecție anti-bot).

## 2. Citește ce există deja

Citește cu `db_get` documentele `press/latest` (prima pagină) și `press/topics` (suplimentul anterior, dacă există). Notează `version` pentru `press/topics`.

- **Nu repeta în suplimente o știre care e pe prima pagină** (aceeași întâmplare, chiar dacă e scrisă de altă redacție).
- **Nu repeta o știre din suplimentul anterior**, decât dacă are o evoluție nouă, importantă. Atunci scrie despre evoluția nouă.

## 3. Alege știrile fiecărui subiect

```bash
python3 -I tools/list.py out-sub/all.json it        # la fel pentru ai, stiinta, sport, bani, cultura, mediu, educatie
```

Grupează titlurile: aceeași întâmplare, relatată de mai multe redacții, e **o singură știre**. Alege **cel mult 5** pe subiect, ordonate după:

1. **Cât contează pentru un cititor din România**: îl afectează direct, e despre România sau despre români, sau schimbă ceva la nivel mondial.
2. **Impactul real**, nu zgomotul: o decizie, un rezultat, o descoperire publicată, o regulă nouă.
3. **Câte redacții din listă au relatat-o.**
4. **Noutatea**: ultimele 24 de ore înaintea celor de 24–48 de ore.

Reguli de amestec:
- Pune **știri românești și internaționale**. La Bani & consum, Educație și Sport, cele românești au prioritate. La AI și Știință, cele internaționale sunt de obicei mai multe; e în regulă.
- **Cel mult 2 știri din aceeași redacție la un subiect**, când există alternative serioase din alte redacții.
- **Cel mult o știre pe aceeași temă** într-un subiect. De exemplu, interdicția rețelelor sociale pentru copii în două țări e o singură știre: unește-le sau alege-o pe cea mai importantă.
- **O știre apare la un singur subiect.** AI are prioritate față de IT pentru orice știre despre inteligență artificială. Clima, poluarea și natura merg la Mediu, nu la Știință.
- **Dacă un subiect nu are 5 știri serioase, pune mai puține.** Chiar și zero. Nu umple cu știri slabe.

Nu intră:
- horoscop, rețete, ghiduri de cumpărături, „top 10”, teste de produse, reduceri;
- advertoriale și conținut sponsorizat (secțiuni „by …”, „powered by …”, prezentări de firme);
- pariuri, cote, ponturi;
- zvonuri de transfer, bârfe din viața vedetelor, reality show;
- opinii, editoriale, retrospective;
- comunicate de firmă fără un fapt nou;
- curiozități fără consecințe: animale filmate în oraș, imagini virale, „cel mai mare…” fără o decizie sau un efect în spate.

Atenție la subiecte:
- **AI și IT:** anunțurile unei companii despre propriul produs se atribuie explicit („compania spune că…”, „potrivit OpenAI…”). Nu prelua superlativele și cifrele de performanță ca fapte.
- **Bani & consum:** fără sfaturi de investiții. Spune ce se schimbă, de când și pentru cine.
- **Sport:** rezultatul, competiția și ce urmează. Fără cronica minut cu minut.
- **Știință:** spune cine a făcut studiul și unde a fost publicat, dacă sursa spune. Un studiu nu e o certitudine: păstrează nuanțele sursei.

## 4. Citește înainte să scrii

```bash
python3 -I tools/show.py out-sub/all.json 12,57      # textul din feed
python3 -I tools/article.py out-sub/all.json 12,57   # textul articolului, unde se poate citi
```

Pentru fiecare știre aleasă citește cel puțin articolul principal. Articolele BBC, DW și NYT stau pe domenii pe care rețeaua nu le permite: folosește-le doar prin descrierea din feed. Când știrea are o redacție citită integral, pune-o pe aceea ca sursă principală. Celelalte redacții care au scris despre aceeași temă intră în `alsoReportedBy`. Caută-le în tot `out-sub/all.json`, nu doar în subiectul curent.

## 5. Scrie

Aceleași reguli ca la prima pagină (secțiunea 4 din [`EDITIE.md`](EDITIE.md)): română corectă cu diacritice cu virgulă, titlu propriu de cel mult 120 de caractere, doar fapte din textele citite, afirmații atribuite, nimic din memorie, fără opinii, ziua săptămânii în loc de „azi”.

Diferența: **rezumatul are 50–90 de cuvinte**, în 1–2 paragrafe separate prin `\n`.

## 6. Formatul documentului `press/topics`

```json
{
  "updatedAt": "2026-12-09T05:25:00Z",
  "window": "24h",
  "topics": [
    {
      "key": "it",
      "name": "IT & gadgeturi",
      "sources": ["HotNews", "Digi24", "BBC News"],
      "stories": [ ȘTIRE × 0–5 ]
    }
  ],
  "sources": [{"name": "HotNews", "country": "RO", "feed": "Sport", "ok": true}]
}
```

- `topics`: **toate cele 8 subiecte**, în ordinea din `tools/subiecte.json`, chiar și cele fără știri (`"stories": []`). `key`, `name` și `sources` se copiază din `out-sub/topics.json`.
- ȘTIRE are exact forma din `EDITIE.md` (secțiunea 5), cu trei diferențe:
  - `id`: cheia subiectului, data și 2–4 cuvinte, fără diacritice, de exemplu `sport-2026-12-09-handbal-romania`. Trebuie să fie unic.
  - `rank`: de la 1 la 5.
  - `category`: o etichetă scurtă, de 1–2 cuvinte, pentru domeniul exact: Fotbal, Tenis, Handbal, Spațiu, Medicină, Telefoane, Securitate cibernetică, Prețuri, Taxe, Film, Muzică, Climă, Poluare, Universități, Examene etc.
- `source`, `country`, `url`, `publishedAt`: copiate exact din `out-sub/all.json`. **Nu construi niciodată un URL.**
- `sources`: `name`, `country`, `feed` și `ok` pentru fiecare feed din `out-sub/sources.json`.
- `updatedAt`: ora UTC de la finalul rulării.

## 7. Scrie în baza de date și verifică

Folosește `ArtifactData` (unealta integrată) sau `db_get` / `db_write` (conectorul claude-artifacts).

1. Scrie cu `db_write`: o singură operație `set` pe `press/topics`, cu `ifVersion` = versiunea citită la pasul 2. Dacă documentul nu exista, scrie fără `ifVersion`.
2. Citește din nou cu `db_get` și `asLevel: "view"`. Verifică:
   - sunt 8 subiecte, fiecare cu cel mult 5 știri;
   - `id`-urile sunt unice;
   - fiecare `url` începe cu `https://` și apare în `out-sub/all.json`;
   - nicio știre nu e pe prima pagină (`press/latest`).

## 8. Ce nu faci

- Nu modifici `press/latest`, pagina (`index.html`) sau repo-ul. Nu faci commit sau push.
- Nu inventezi știri ca să completezi un subiect.
- Nu ocolești blocajele site-urilor și nu schimbi setările de rețea.
