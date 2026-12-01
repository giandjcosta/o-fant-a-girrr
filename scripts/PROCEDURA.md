# Come entra una nuova giornata (lo fa Claude, dal Chrome di Gianluca già loggato su Leghe)

1. **Giornata calcolata?** Su Leghe (campionato, competition 762521) il calendario mostra i punteggi della giornata
   (non più le icone di partita da giocare). Se non ci sono, la giornata non è ancora calcolata: si riprova dopo.
2. **Lettura.** `scripts/leghe_estrai.js` in una scheda di Leghe (campionato `.../762521/round/N`), poi si legge
   `window.__leghe` a pezzi da 900 caratteri. Stesso per la Coppa (`.../833624/round/M`) con `window.__soloIntestazioni=true`.
3. **Importazione.** Si compone `LETTURA.json` (`sa`, `n_lega`, `n_coppa`, `lega`, `coppa`, e `calcolata` = ora in cui la giornata
   risulta calcolata, UTC) e `python3 -I scripts/leghe_importa.py LETTURA.json`. Si blocca se i totali non tornano
   (somma fantavoti di chi ha giocato + modificatore difesa = totale Leghe) o se un giocatore non è in rosa.
4. **Uscite.** `calcTs[sa]` (calcolata su Leghe) e `votiTs[sa]` (voti completi, scritto dall'Action) fissano l'ora base: la più tarda.
   Venti minuti dopo escono Giornale, post della Lega, tabellone e classifiche; la Coppa 5 minuti dopo; poi commenti e bot a catena
   (girrr/pub.js nasconde la giornata fino a quell'ora, curva-banca.js usa la stessa ora per i post).
5. **Giornale.** Si scrive `testi.json` (titolone, tabellini, pagelle, Coro, Bufala, panchina/Rimpianti), poi
   `python3 -I scripts/pdf_giornale.py testi.json`, `python3 -I scripts/archivio_giornale.py`,
   `python3 -I scripts/tabellone.py lega|coppa riepiloghi/tabellone-lega-NN.png` (e coppa), commit e push su gh-pages.

**Controllo impaginazione (automatico).** `pdf_giornale.py` misura ogni pagina: se il contenuto supera il piede lo compatta a gradini
(titolo, campo, testi, spazi, poi scala minima 0,84) e stampa l'esito di ogni pagina. Se una pagina non ci sta nemmeno così il PDF non
è valido: si accorciano i testi in `testi.json` e si rigenera. Prima di pubblicare si guardano le 4 pagine rasterizzate.

**Controllo finale (sempre, prima di dire che la giornata è a posto).** `python3 -I scripts/controllo_giornata.py [N]` dalla radice di `gh-pages`:
sola lettura, elenca nello stesso ordine ogni passo fatto o mancante (giornata calcolata e voti, file del Giornale e del tabellone, archivio,
dati delle pagine, regole di `testi.json`, PDF di 4 pagine con piè «O Giornale del Girrr · O Fant A Girrr» e «Pag. X di 4»). Esce con 1 se c'è un ERRORE:
in quel caso la giornata non è finita. Gli AVVISO (per esempio «Fantapunti» nei testi) vanno guardati a mano.
