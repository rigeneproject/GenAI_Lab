# Revisione comparativa di GenAI Lab_Fable e GenAI Lab_GPT

## Perimetro e verifiche

Revisione locale del 30 novembre 2026. Il riferimento Git di Fable è `5cbfbf3`; sono stati esaminati i file della directory fornita. Il riferimento GPT è `894740e`. Fable distingue il nucleo da ammettere dopo esperimenti preregistrati, i prototipi archiviati di P0/P1 e il piano P2. Alla data della copia, P2 è proposto e i gate G0/G1 sono aperti. I quattro package principali contengono solo gli inizializzatori. Le procedure descritte per P2 sono proposte collaudabili.

| Verifica | Esito osservato su Windows |
|---|---|
| Suite di repository Fable, `python -B -m pytest -q -p no:cacheprovider tests` | 19 passati. La configurazione limita la raccolta a `tests/`. |
| Suite congelate del tester e del verificatore, copiate in directory temporanee distinte per ciclo | P1/c1 contatore del budget: 151 passati. P1/c2 bootstrap: 132 passati, 1 fallito. |
| SHA-256 ricalcolato per ciascuna voce dei manifest | P0 136/136, P1 233/233, review P1 5/5. Le impronte dei tre manifest e dei due piani pilota corrispondono al ledger. Questo verifica la coerenza della copia con i riferimenti conservati. |
| Verificatore P1 eseguito sul registro originale | 208 eventi e 55 rapporti accettati. |
| Git nel percorso fornito | Git non riconosce la directory. Su una copia temporanea dei soli metadati in un percorso corto, HEAD si risolve e `git fsck --full --no-reflogs` termina con codice 0, segnalando un commit orfano. Per un checkout operativo Windows usare un percorso breve come già raccomandato dal README. |

## Riscontri prioritari

1. **Alta per il riuso statistico — dati invalidi trattati come esito negativo.** In `artifacts/P1/project/c2/paired_bootstrap.py:131` il secondo confronto è condizionato dal risultato del primo. Con due bracci validi identici e il terzo vuoto, la funzione restituisce `False`. Il test congelato `test_meets_rule_errors_propagate` fallisce perché attende un errore. Fable aveva già registrato il problema e deciso Q11: validare entrambi i confronti prima del verdetto. L'artefatto storico conserva il comportamento originale. Un successore destinato al riuso deve superare il test con il terzo braccio invalido anche quando il primo confronto è negativo.

2. **Alta per l'ammissione — il verdetto statistico può precedere la verifica del campione.** Con tre task, una replica per task, punteggi del candidato 1,0 / 0,8 / 0,6 e controllo sempre zero, `compare(..., seed=42)` restituisce `admit`. Lo statuto §6 richiede almeno 200 task, quattro famiglie e due repliche per braccio. Il modulo può legittimamente calcolare un intervallo su pochi dati; il nome del verdetto ne rende pericoloso l'uso diretto per promuovere un elemento. Fable identifica il proprietario del controllo come questione aperta Q1. Per GPT, dare esiti distinti a “effetto stimato” e “ammissione autorizzata” e mantenere E01–E03 fra i piloti esplorativi.

3. **Alta per il bilancio evolutivo — una salvaguardia dichiarata viene conteggiata come operante.** `artifacts/P1/tooling/evaluate.py:131` assegna sempre 6 all'indicatore E-s2, descritto come numero di salvaguardie in vigore. La tabella del rapporto riporta 6 per entrambi i cicli. Il ledger registra 2.370.510 token dei membri rispetto al cap iniziale di 2.300.000 (+70.510, +3,07%), un'autorizzazione intermedia circoscritta e tre deroghe alla regola di budget. Il consumo dell'orchestratore è escluso. Il rapporto documenta correttamente questi fatti; l'indicatore da solo non li rappresenta. Per ogni salvaguardia servono colonne distinte per configurazione, esercizio osservato, deroghe e copertura della misura. In `evaluate.py:92` anche l'assenza di test nascosti vale zero difetti nascosti: per l'indicatore B-f4 una misura assente può sembrare favorevole. Usare “non valutabile” e conservare il denominatore.

4. **Alta per un servizio persistente — evento e rapporto non formano un'unica transazione.** In `artifacts/P1/tooling/lab.py:139` il contatore viene salvato, poi il rapporto viene scritto, infine viene accodato l'evento. Un arresto tra due scritture può lasciare numerazione, dossier e log disallineati. Inoltre `verify()`, linea 1555, verifica per ogni rapporto presente l'esistenza di un evento coerente. Manca il controllo inverso che ogni evento di tipo record abbia esattamente un rapporto presente. È un limite accertato per ispezione; nella copia ricevuta tutte le voci dei manifest corrispondono. Prima di trasferire il registro in cloud servono riconciliazione bidirezionale e test di interruzione/ripresa.

5. **Media per la pianificazione — il registro può accettare una dipendenza circolare.** In `tests/test_repository_documents.py:51`, due task in stato `todo`, ciascuno dipendente dall'altro, producono una lista vuota di problemi. Il controllo verifica l'esistenza della dipendenza e lo stato dei task avviati. Il rischio è un piano dichiarato coerente in cui nessuno dei due task può iniziare. Aggiungere rilevamento dei cicli e un test negativo dedicato. Il caso è sintetico.

6. **Media per i confronti scientifici — i piloti lasciano aperta la domanda centrale.** In P0 sia il collettivo sia il riferimento superano tutti i 74 test del tester e tutti i 29 nascosti. Il compito ha scarso potere discriminante. P1 è privo di braccio di confronto; P2 prevede più cambiamenti insieme, modelli indicati per alias e costo dell'orchestratore escluso. Il piano P2 §2 riconosce i limiti causali. La riserva prevista lascia 7.372 token su 1.525.000 per ciclo, circa lo 0,48%; alcune stime riguardano ruoli mai eseguiti in P1. Per il pilota è possibile verificare se il meccanismo si arresta correttamente. Un vantaggio del collettivo o un cap operativo garantito richiedono un altro test.

## Cosa trasferire in GenAI Lab_GPT

| Priorità | Idea di Fable | Applicazione e criterio di prova in GPT |
|---|---|---|
| 1 | Collegare la verifica al preciso artefatto accettato (C17), con controlli negativi prima dell'esecuzione | Per il seguito di E03, l'orchestratore produce la scheda dalla misura originale e registra ID, versione/impronta della fonte e versione della regola. Su dossier nuovi presentare anche fonte assente, fonte discordante e valori ai due lati della soglia. Misurare correttezza, rinvii motivati e copertura sui casi validi. |
| 2 | Confronti con singolo agente e con agenti che lavorano separatamente a parità di budget (metodo §3) | Confrontare il direttorio con un singolo revisore che riceve la stessa scheda e con revisori senza scambio. Rendere uguali dati e budget totale, inclusa la preparazione. Registrare chiamate, token, durata, errori e rinvii. In E03 il braccio strutturato richiedeva una chiamata aggiuntiva per voto. |
| 3 | Stato “non valutabile”, aspettativa esplicita della modifica e retrospettiva protetta (C12–C13) | Ogni variazione epigenetica registra previsione e finestra di misura. Un ciclo interrotto sospende il giudizio sulla variazione. Provare ripresa e ripristino prima dell'auto-modifica continuativa. |
| 4 | Prenotazione del costo delle fasi ancora obbligatorie (C10–C11) | Il conteggio delle chiamate in `lab/__main__.py` può essere affiancato dalla riserva per verifica e chiusura. Su un budget sintetico insufficiente, controllare che il ciclo si fermi prima dello sviluppo e possa ancora archiviare l'esito. Separare cap inderogabile, stima ed eventuale autorizzazione. |

Il primo trasferimento è quello più direttamente giustificato dai dati GPT: in E03 tutte le 18 schede hanno indicato la proposta al posto della misura indipendente. Eviterei di importare il runtime pilota o di sommare nuovi agenti prima della prova sulla provenienza. La proposta è un adattamento a GPT, da verificare sperimentalmente.

## Bilancio evolutivo di GPT

Riferimento: GPT dopo E03. Questo sviluppo ha prodotto una revisione comparativa documentale e collaudi sul codice congelato di Fable.

| Sistema | Struttura | Funzionamento |
|---|---|---|
| Laboratorio digitale | **Positivo nella documentazione.** Il rapporto collega quattro proposte di trasferimento a prove di accettazione specifiche. | **Non valutabile per il runtime GPT.** Occorre eseguire il confronto sui dossier nuovi. |
| Sistema-cervello | **Stabile.** Ruoli, comunicazioni e memoria del direttorio sono quelli di E03. | **Non valutabile.** La revisione non genera nuovi voti GPT. Resta aperto l'effetto della scheda compilata dall'orchestratore. |
| Sistema genetico-epigenetico | **Stabile.** Le proposte di riserva e di ripristino sono registrate come ipotesi; genoma e parametri conservano la versione precedente. | **Non valutabile.** Serve osservare una modifica regolatoria seguita da conferma o ripristino. |
| Modello evolutivo del laboratorio-cervello | **Positivo nel disegno delle prove.** Sono esplicitati il confronto a pari budget e la distinzione fra salvaguardia dichiarata, osservata e derogata. | **Non valutabile.** Per misurarne l'utilità occorre un ciclo GPT che selezioni o respinga una modifica applicando questi criteri. |

**Incertezza prioritaria.** Con una fonte verificabile fornita dall'orchestratore, il direttorio aggiunge valore rispetto a un revisore singolo con lo stesso budget? Valutare sia le conclusioni corrette sui dossier validi sia i rinvii appropriati quando la fonte manca.
