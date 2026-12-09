# Revista presei

O revistă a presei în limba română: top 10 știri din România și top 10 din lume, din ultimele 24 de ore. Fiecare știre are sursa în colț, un rezumat în română scris numai din ce spun sursele, un buton de rezumat audio și linkul la articolul original.

## Cum funcționează

1. Un Claude programat rulează de 3 ori pe zi și urmează [`EDITIE.md`](EDITIE.md).
2. `tools/fetch.py` descarcă feed-urile RSS din [`tools/feeds.json`](tools/feeds.json) și păstrează articolele din ultimele 24 de ore.
3. Claude alege știrile, citește articolele și scrie rezumatele.
4. Ediția se salvează în baza de date a paginii.
5. [`index.html`](index.html) o afișează: o primă pagină de ziar, cu România sus și Lumea pe o bandă întunecată. Fiecare știre arată sursa, câte redacții au relatat-o și marcajul „Nou” pentru ce a apărut de la ultima vizită. La click pe o știre se deschide rezumatul, cu redare audio în română. Orele edițiilor afișate în pagină sunt în constanta `SCHED` din `index.html`: dacă schimbi programarea, schimb-o și acolo.

## Fișiere

| Fișier | Ce face |
|---|---|
| `index.html` | Pagina revistei (artifact Claude: citește ediția din baza de date și redă audio) |
| `EDITIE.md` | Rețeta unei ediții: cum se aleg știrile, regulile de scriere, formatul datelor |
| `tools/feeds.json` | Lista surselor: nume, țară, secțiune, adresa feed-ului |
| `tools/fetch.py` | Descarcă feed-urile și păstrează articolele din ultimele N ore |
| `tools/list.py` | Listează titlurile unei secțiuni |
| `tools/show.py` | Arată textul din feed pentru câteva articole |
| `tools/article.py` | Extrage textul articolelor de pe site-uri, unde se poate |

## Schimbi sursele?

Editezi `tools/feeds.json`. Domeniul fiecărei surse trebuie să fie permis și în setările de rețea ale mediului cloud în care rulează actualizarea.
