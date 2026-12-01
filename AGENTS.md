# Come si lavora su O Fant A Girrr (sito della lega)

Questo è il repository del **sito vero**. Le regole comuni a tutti gli assistenti e a Gianluca (contenuti, grafiche Lega e Stadio, «Vai», numeri di versione, commit, rami, Pull Request, prove) stanno **in un solo posto**: il repository `giandjcosta/o-girrr-registro`. Parti da `INDICE.md`, poi `AGENTS.md`, `STANDARD.md`, `REGOLE-LAVORO.md` e `STATO.md` di quel repository. Qui sotto c'è solo ciò che riguarda questo repository.

## Come è fatto
- Ramo `gh-pages`: le pagine pubblicate su https://giandjcosta.github.io/o-fant-a-girrr/ (Lega in `girrr/`, Stadio in `stadio/girrr/`). Quello che arriva su `gh-pages` va online in un minuto.
- Ramo `main`: workflow (`.github/workflows/`) e calcoli (`calcoli/`). Non è pubblicato su Pages.
- Database: Supabase, progetto `qmjqfgmvimsuxvghetgi` (Curva, sfide, Derby, Totogirrr, conferenze).
- Le sorgenti delle pagine stanno nel registro (`ufficiale/src/sito/`). Se cambi una pagina su `gh-pages`, fai la stessa modifica anche lì, altrimenti il prossimo rilascio la cancella.

## Regole di questo repository
- I workflow scrivono su `main` e `gh-pages` da soli (Curva ogni 5-30 minuti, voti e calcoli dopo le giornate). Prima di ogni push: `git pull --rebase` sul ramo giusto. Mai push forzati.
- Non modificare a mano i file che scrivono i workflow: `data.json`, `formazioni.json`, `toto-quote.json`, `riepiloghi/`, `calcoli/*.json` (salvo `calcoli/moviola-manuale.json`, che è a mano), `calcoli/pubblicati.json`, `girrr/dati/`. Eccezione: i dati della Redazione (`girrr/dati/redazione.json`, `girrr/dati/tifosi-settimane.json`) li scrive il giro della Redazione dopo ogni giornata, dal registro.
- Rilasci: prima `gh-pages`, poi controlla il sito vero (pagina aperta, console senza errori nuovi), solo dopo `main`. Tieni nota degli hash dei commit e di come tornare indietro (`git revert`).
- A ogni rilascio la versione va aggiunta a `versioni.json` nella radice di `gh-pages` (messaggio per il gruppo e changelog) con `rilascio/versioni/aggiungi.py` del registro; poi si lancia il workflow `Claude - Release automatiche` (Actions › Run workflow) che crea il tag e la release su GitHub. La versione online si legge in `registro-stato.json` del registro, non qui.
- Le pagine Lega e Stadio sono due copie con grafica diversa: una modifica di solito va fatta in entrambe, attenzione ai percorsi relativi (da `stadio/girrr/` i dati della Lega sono in `../../girrr/`).

## I punti fermi, in breve (il testo completo è nel registro)
- **Serve il «Vai» di Gianluca** per tutto ciò che va online (unica eccezione: micro correzioni di testo, con avviso dopo), per ogni modifica al database Supabase e per cancellare file, rami, Pull Request o dati.
- **Mai** `git push --force`; mai cancellare i rami degli altri; nessuna chiave, token o password nel codice (le chiavi «publishable» di Supabase già presenti sono pubbliche per scelta).
- **Autore:** ramo `claude/…`, `chatgpt/…`, `grok/…` e così via; commit e titolo della PR cominciano con `Claude:`, `ChatGPT:`… seguiti da due punti. Commit in italiano.
- **Tre livelli di scrittura:** sportivo (Home, risultati, classifica), tecnico (Regole, Statistiche, Campo), editoriale (Giornale, Radio, Curva: niente Fantapunti, tranne le eccezioni, e mai scommesse nei post ufficiali). Frasi con la maiuscola, dopo il punto mediano «·» la parola comincia con la maiuscola, «Derby» con la D maiuscola, niente disclaimer sul racconto.
- **Prima di consegnare:** prova a 320 px senza scorrimento laterale, console senza errori nuovi, tutti gli schermi della regola del registro.
- **A fine lavoro:** di' cosa hai cambiato, cosa hai provato e cosa no; aggiorna `STATO.md` nel registro; rispondi in italiano.
