# Revista presei – reguli pentru automatizări

Rețeta ediției și a suplimentelor stă pe branch-ul `claude/revista-automata` (`EDITIE.md`, `SUPLIMENTE.md`).
Pagina citește edițiile din baza de date a artifact-ului: `press/latest` (prima pagină) și `press/topics` (suplimente).

## Lecția din 11–12 decembrie 2026 (ediții ratate)

Ce s-a întâmplat: rularea de seară și cea de dimineață n-au scris nimic. Sistemul de permisiuni (auto mode) a refuzat
lansarea subagentului, cu motivul „Destructive or Unwanted Actions”. Pagina a rămas cu ediția de la prânz și nimeni n-a aflat.

De ce: programarea trimitea comanda într-o **sesiune persistentă**. Acolo comanda ajunge ca **notificare**, nu ca mesaj
al utilizatorului, iar sistemul de permisiuni nu tratează o notificare ca aprobare pentru acțiuni cu efect (un agent care
scrie în baza de date). Aceeași acțiune a trecut la prânz și a picat seara: decizia nu e garantată. După primul refuz, sesiunea
a lăsat o întrebare fără răspuns, iar rulările următoare s-au blocat la fel.

## Reguli

1. Programările revistei pornesc **o sesiune nouă la fiecare rulare** (`create_new_session_on_fire: true`). Nu le trimite
   în sesiuni persistente.
2. Rulările programate lucrează **direct, fără subagenți**.
3. Promptul programării e complet și de sine stătător: rețeta, slug-ul, ce are voie și ce nu.
4. După orice schimbare de programare: rulează un test (`fire_trigger`) și verifică `version` și `updatedAt` din
   `press/latest` **înainte** să oprești programarea veche.
5. Un eșec nu trebuie să treacă neobservat: dacă `press/latest.updatedAt` e mai vechi de ~26 de ore, e o problemă de investigat.
6. Nu ocoli niciodată un refuz al sistemului de permisiuni. Raportează-l și schimbă modul în care e construită sarcina.
