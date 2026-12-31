---
name: xrcopilotlab-blueprint-test
description: Collauda un blueprint XRCopilotLab applicato su un tenant. Scrive le domande di test per agenti, orchestratori e processi (o parte dalla suite nell'archivio del tenant), le esegue con `xrcopilotlab-bp test run` raccogliendo risposte e log (pipeline, knowledge, skill, eventi dell'istanza), giudica le risposte, attribuisce ogni fallimento a un componente (knowledge graph, skill, motore BPM, webapp, manifest), propone le issue aprendole solo dopo un sì, e scrive le domande di prova per il cliente. Senza i repository per confermare una causa, consegna il fallimento a uno sviluppatore e prosegue. Usa quando l'utente chiede di "testare un blueprint", "collaudare gli agenti", "scrivere le domande di test", "verificare le risposte e i log", "aprire le issue dei fallimenti", "preparare le domande per il cliente", oppure nomina `test run`, `test init` o una suite `.tests.yml`. Non per scrivere un manifest (xrcopilotlab-blueprint), la guida al cliente (xrcopilotlab-blueprint-guide) o test unitari.
---

# xrcopilotlab-blueprint-test

Porta un blueprint applicato da «esiste sul tenant» a «sappiamo come risponde, e sappiamo di chi è
ogni difetto», e da lì a «il cliente sa cosa provare e cosa aspettarsi». Cinque mosse: scrivere le
domande, eseguirle, giudicare, segnalare, e scrivere le domande di prova per il cliente. La **guida
allo scenario** — il racconto non tecnico, con i disegni e la sua pagina web — la scrive
[`xrcopilotlab-blueprint-guide`](../xrcopilotlab-blueprint-guide/SKILL.md), dal manifest: dalla
suite prende solo gli esempi di domande, e gli esiti del collaudo non li riporta.

La divisione del lavoro è netta e va rispettata, perché è ciò che rende il collaudo ripetibile:

| Chi | Fa | Non fa |
|---|---|---|
| **La CLI** (`xrcopilotlab-bp test`) | esegue i casi, raccoglie **tutte** le evidenze, verifica le attese meccaniche (frammenti, lingua, tempi, knowledge, skill, eventi), propone un sospetto per fallimento | non giudica se una risposta è *buona* |
| **Tu** (la skill) | scrivi le domande e le risposte attese, giudichi le risposte in prosa, confermi o smentisci il sospetto leggendo il codice, scrivi le segnalazioni | non chiami l'API direttamente, non apri issue senza un sì |
| **L'utente** | decide su quale tenant si esegue, approva le segnalazioni | — |

Input: `$ARGS` — il nome o il tag di un blueprint, il percorso di un manifest o di una suite,
un ambiente (`--env staging`), oppure niente.

Riferimenti, da leggere quando si arriva al passo:

| Passo | Documento |
|---|---|
| Se la CLI non c'è, o `xrcopilotlab-bp` non è un comando | la skill `xrcopilotlab-blueprint`, `references/installazione.md` — il plugin, e l'installazione a mano su macOS e Windows |
| Scrivere le domande | [`references/domande.md`](references/domande.md) — che cosa chiedere a un agente con knowledge, con skill, a un orchestratore, a un processo; i casi negativi; le attese che la CLI verifica |
| Giudicare le risposte | [`references/giudizio.md`](references/giudizio.md) — i quattro criteri (esattezza, nessuna invenzione, completezza, forma), i verdetti pass/parziale/fail, il file `giudizio.md`, e il **giudice indipendente** quando chi collauda ha scritto il manifest |
| Correggere il manifest dopo un fallimento | la skill `xrcopilotlab-blueprint`, [`references/lezioni.md`](../xrcopilotlab-blueprint/references/lezioni.md) (gli errori già fatti) e [`references/revisione.md`](../xrcopilotlab-blueprint/references/revisione.md) (la correzione si rivede prima del `push`) |
| Attribuire un fallimento | [`references/triage.md`](references/triage.md) — evidenza → componente → repository, e come confermare leggendo il codice |
| Scrivere la segnalazione | [`references/segnalazione.md`](references/segnalazione.md) — il modello per i tre repository e cosa non va scritto |
| Non poter verificare (niente cloni, niente repository) | [`references/consegna-dev.md`](references/consegna-dev.md) — come si consegna un fallimento a chi può guardarlo, e perché i test proseguono |
| Le domande di prova per il cliente | [`references/guida-cliente.md`](references/guida-cliente.md) — la traduzione inversa della suite; dove vanno, la struttura che ha retto, le regole. La guida allo scenario è di [`xrcopilotlab-blueprint-guide`](../xrcopilotlab-blueprint-guide/SKILL.md) |
| Guardare ciò che vede il cliente | [`references/browser.md`](references/browser.md) — quando aprire il browser invece della suite, come si collega Claude a Chrome (anche da Claude Desktop), cosa si riporta |
| Collaudare un processo | [`references/bpm.md`](references/bpm.md) — il modello di esecuzione (token, gateway, work item, soglie) tradotto nel motore, le otto domande da farsi su ogni processo del manifest, come leggere gli eventi di un'istanza, cosa il motore non fa |
| Formato della suite e del report | [`references/testing.md`](references/testing.md) |

## 0. Se `$ARGS` è vuoto, o chiede aiuto

Orientare e fermarsi. In ordine: a cosa serve (collaudare un blueprint applicato, con report e
triage); che cosa serve (la CLI, che si ottiene installando il plugin `blueprints@hevolus` e non
compilando il repository — vedi la skill `xrcopilotlab-blueprint`, `references/installazione.md` —
e lo stesso accesso: `xrcopilotlab-bp login` fatto una volta per ambiente con l'account aziendale `hevolus.it`, niente ruoli Azure; vedi la skill `xrcopilotlab-blueprint`, § «Come si entra: `login`, e nient'altro»);
quali suite ha già l'archivio (`xrcopilotlab-bp files ls --tag <TAG> --kind suite`); quali blueprint hanno un run sul tenant
(`xrcopilotlab-bp status --env <ambiente> --company <guid>`, **solo** se l'utente ha indicato un
ambiente). Poi la domanda: quale blueprint, su quale ambiente.

Per i comandi non scrivere a memoria: `xrcopilotlab-bp --help`.

## Se compare che il plugin è indietro

L'avviso arriva in due posti: **all'apertura della sessione** (un hook del plugin) e **in cima
all'output di un comando**. Le righe sono due, e dicono cose diverse:

```
xrcopilotlab-bp: c'è il plugin blueprints 2.19.0, questo è il 2.18.0: skill o CLI nuove. Aggiornalo con '/plugin marketplace update hevolus' e '/plugin update blueprints@hevolus', poi riavvia la sessione.
xrcopilotlab-bp: c'è la 2.16.0, il plugin chiede la 2.15.0. Aggiornalo con '/plugin update blueprints@hevolus'.
```

La prima vuol dire che è uscita una versione del **plugin** — skill nuove o aggiornate, a volte una
CLI nuova — e ci sono **due comandi e un riavvio**: le skill si caricano all'apertura della
sessione, quindi senza riavvio si continua a seguire quelle vecchie. La seconda vuol dire che c'è
una CLI più recente di quella che il plugin chiede.

**Non ignorarla e non lasciarla sepolta nell'output**: dilla all'utente a parole, una riga, e
proponi il comando. Chi legge una risposta lunga quella riga non la vede, e se ne accorge settimane
dopo — quando un comando del manuale «non esiste», che è il modo peggiore di scoprirlo.

Due cose da sapere mentre lo dici:

- **non puoi aggiornare tu**: `/plugin update` è un comando del client, lo digita la persona. Anche
  potendo, aggiornare sostituisce le skill mentre le stai seguendo: si fa fra un lavoro e l'altro,
  non a metà di un `apply`.
- **non è urgente**, e va detto: ciò che sta girando funziona. Se l'utente è a metà di qualcosa, si
  finisce e si aggiorna dopo.

## 1. Da dove si parte

I file del blueprint non stanno nel repository: manifest, suite, report e giudizi vivono
**solo** nell'archivio del tenant su cui il blueprint è applicato (Azure Blob Storage). Una copia su disco è un appoggio che si butta, in una cartella temporanea della sessione (`<scratch>`, mai sotto `~/.xrcopilotlab/`: ogni comando che scrive file riceve `--out <scratch>/…`): si riparte **sempre da `pull`**,
mai da ciò che c'è già su disco, e **ogni modifica va nell'archivio subito** — `push`, `test push`,
`files put` — con la versione e il blob riportati all'utente (regola 8 di `.claude/rules/blueprints.md`).
Non dire «salvato in cartella»: dire dove sta nell'archivio. Si comincia portandoli in locale:

```bash
xrcopilotlab-bp pull --tag <TAG> --env <ambiente> --company <guid> --out <scratch>/<nome>.yml
xrcopilotlab-bp files get --all --kind suite --tag <TAG> --env <ambiente> --company <guid> --out <scratch>/tests   # ultima versione di ogni suite
```

Un blueprint si mette a punto sul tenant di collaudo di staging, e lì sta la sua storia. Il tenant di
un cliente ha il manifest e, al primo collaudo, la suite: se manca, `test run` la archivia da sé.

Tre situazioni, e la prima cosa da fare è capire in quale si è:

1. **L'archivio ha già la suite** (`<nome>.tests.yml`). È la regressione del blueprint: si parte da
   lì. Si aggiungono casi solo se il manifest è cambiato o se l'utente porta domande nuove; non
   si riscrive ciò che c'è.
2. **L'utente porta delle domande** — da un assessment, da una demo, da una lamentela del
   cliente. Si traducono in casi, ognuna con la sua risposta attesa, e si aggiungono a una suite
   nuova o esistente. Le domande dell'utente hanno la precedenza su quelle che scriveresti tu:
   sono quelle che il cliente farà davvero.

   Un **set di domande della demo** — nella forma di `demo-domande-orchestratore.md` e
   `demo-domande-per-agente.md` di FinLogic — si traduce campo per campo, e non si perde niente:

   | Nel documento | Nella suite |
   |---|---|
   | La domanda (nel blocco di codice o citata) | `message`, **identica**: la formulazione è stata scelta apposta |
   | «Cosa dimostra» / «Cosa verifica» | `purpose` |
   | «Atteso» / «Risposta attesa», in prosa | `expect.answer` |
   | I numeri dell'atteso, con la tolleranza dichiarata in testa al documento | `expect.numbers` con `label`, `value` (o `text` come nel documento) e `tolerance` |
   | Codici, nomi, diciture che devono comparire | `expect.contains` |
   | «Risposte sbagliate da riconoscere», «Se va storta», «due numeri sbagliati da saper riconoscere» | `expect.wrongAnswers`, ognuna con `means` = la spiegazione del documento e, quando il documento la dà, `suspect` = il componente |
   | «Perché la domanda è cambiata», avvertenze, cosa citare a voce | `notes` |
   | Domande per singolo agente / per la catena | `kind: agent` con `target` = l'agente / `kind: orchestrator` |
   | Sezioni «da non fare in demo», «trabocchetto» | casi con tag `negative`; le «da non fare» non entrano nella suite se il documento dice che il numero sarebbe giusto ma fuorviante |

   Tre regole di quei documenti che valgono per ogni suite: una **conversazione nuova per ogni
   domanda** (la CLI lo fa da sola: mai `conversation:` multi-turno per domande indipendenti);
   un **numero si chiede come aggregazione sui dati**, un criterio a parte — mai «quante ne hai
   riconosciute»; le **regole di dominio vanno nella domanda** («escludendo le righe con Chiusura
   conti»), perché il calcolo non legge il system message. L'esempio tradotto per intero è
   la suite `finlogic-bilancio-aggregato` nell'archivio del tag FINLOGIC su staging.
3. **Non c'è niente.** Si genera lo scheletro e si scrivono le domande:

   ```bash
   xrcopilotlab-bp test init <scratch>/<nome>.yml
   ```

   Per ogni **processo**, prima di scrivere i casi, rispondere alle otto domande di
   [`references/bpm.md`](references/bpm.md): da dove entra, qual è il primo compito umano, quali
   passi automatici stanno prima, su cosa decidono i gateway, i cicli, le soglie, cosa scrive fuori
   dal tenant. Ogni «sì» è un caso.

   Lo scheletro ha un caso positivo e uno negativo per agente, uno per orchestratore, uno per
   processo, con le attese deducibili dal manifest già compilate (file dei profili, skill
   dichiarate, campi del modulo di avvio, prima attività umana). I `TODO` sono le domande e le
   risposte attese: **le scrivi tu**, leggendo il manifest — il system message dice che cosa
   l'agente deve e non deve fare, ed è da lì che nascono i casi. Come, in
   [`references/domande.md`](references/domande.md).

**Se un agente legge una fonte esterna che non è ancora pronta** (una casella di posta, un calendario),
non si aspetta: si collauda la sua logica con le **letture simulate** — il contenuto che darebbe lo
strumento incollato nel messaggio, tag `simulata` — e i casi sulla fonte vera vanno in una suite a
parte, da lanciare quando c'è. I casi che fanno **scrivere** fuori dal tenant stanno in una terza
suite, solo con un sì. Come, in [`references/testing.md`](references/testing.md)
§ «Collaudare un agente su MCP senza la fonte». Esempio completo: le tre suite `studiopolis-agenda*`.

**Se il manifest ha la sezione `governance`** (#1636), la suite la collauda anche lei — `test init` aggiunge da
sé il caso `kind: governance`:

- un caso **`kind: governance`** che chiude ogni collaudo: regole del manifest in vigore (`rulesInForce`, per
  `key`), modelli applicati (`models`), la scheda Sistemi di ogni agente (`systems`, con `owner: true` solo
  quando il cliente ha già indicato il responsabile) e la prova della sospensione (`suspensionTest`). Con i
  regolamenti (#1653): `rulebooks` dice dove vale ognuno (`agents` vuoto = tutti), `rulesNotInForce` le regole
  Hevolus spente o sostituite da una copia. Non manda messaggi: si lancia anche in produzione;
- **`expect.governance`** sui casi agente e orchestratore che devono far scattare una regola: `decisions` (la
  voce che deve esserci nel registro) e `notDecisions` (quella che non deve esserci);
- **la governance spenta**: un caso agente con `governanceSwitch: off` e `expect.governance: { nothing: true }`.
  Il collaudo non accende né spegne l'interruttore del tenant: un caso scritto per l'altro stato si salta, con il
  motivo. Per provare entrambi i lati si lancia la suite due volte, e l'interruttore lo cambia una persona da
  Governance › Stato — chiedi prima di farlo tu dall'API.

**Prima di eseguire un caso con `expect.governance`, controlla gli effetti veri.** In Osserva una regola che
«nega» **registra e basta**: l'email parte, il webhook viene chiamato, il tool gira. Un caso che prova un
perimetro deve scrivere a caselle di prova o chiamare sistemi di prova (un servizio di eco, letture simulate),
mai indirizzi o sistemi del cliente. Se il caso li tocca, fermati e riscrivilo; `BT026` te lo ricorda, ma il
controllo è tuo. Riferimento: [`references/testing.md`](references/testing.md) § «La governance nel collaudo».

In tutti e tre i casi, prima di eseguire:

```bash
xrcopilotlab-bp test validate <scratch>/tests/<nome>.tests.yml
```

Il validatore trova il manifest da solo (`tests/x.tests.yml` → `x.yml`), verifica che ogni caso
punti a un'entità che esiste, che le skill e i file attesi siano dichiarati, che non restino
`TODO`. **I rilievi `BT0xx` sono per chi scrive la suite, cioè per te**: correggere e ripetere,
non girarli all'utente.

Poi **mostrare la suite all'utente** — le domande, non il file — e chiedere se sono quelle
giuste. Il modo giusto di mostrarle è già il documento per la sessione: **le domande di prova**
(l'artifact «<Scenario> — domande di prova», con la sorgente `demo-domande.md`), scritte dalla suite con
la traduzione di [`references/guida-cliente.md`](references/guida-cliente.md). Nasce qui, con una
tabella di stato vuota, e si aggiorna a ogni collaudo. Una domanda scritta bene ma sul problema sbagliato produce un report inutile, e l'unico
che sa quale sia il problema giusto è chi conosce il cliente.

## 2. Eseguire

```bash
xrcopilotlab-bp test run <scratch>/tests/<nome>.tests.yml --out <scratch>/report --env <ambiente> --company <guid>
```

Prima di lanciare, **dire su quale ambiente e tenant, e quanti casi**, e attendere il sì. Non è
distruttivo — ogni caso apre una conversazione nuova, avvia un'istanza di processo, lancia
un'esecuzione — ma consuma token del tenant, lascia conversazioni e istanze visibili
nell'interfaccia, e su un tenant di un cliente **non è cosa da fare di propria iniziativa**. In
produzione vale la regola dei blueprint: solo i tenant a cui chi collauda appartiene.

### Se compare `security-endpoints`: fermarsi

Prima di ogni caso la piattaforma controlla a quali host puntano gli endpoint AI del tenant. Se uno è fuori
dall'elenco approvato, il collaudo si ferma da solo, il report è rosso e gli altri casi restano saltati.

- **Fallito** («ALLARME SICUREZZA»): possibile dirottamento dei dati. Dirlo **per prima cosa** all'utente, con
  l'host e l'ambiente, e chiedere di avvisare subito CTO e DevOps. Non rilanciare, non cambiare la suite per
  aggirarlo, non aprire né contattare l'indirizzo, non correggere l'endpoint: serve come prova.
- **In errore** («non verificati»): gli endpoint non si sono potuti leggere. Non è un allarme, ma senza
  controllo non si collauda.
- Vale anche fuori da questo controllo: se nei log un modello, una ricerca o un server MCP chiama un host che
  non riconosci, fermati e segnalalo allo stesso modo, anche se tutti i casi sono passati.

Cose da sapere sull'esecuzione:

- Le entità si risolvono dall'**inventario dell'ultimo run completato** del tag: sono gli id che
  il blueprint ha creato, non una ricerca per nome. Con `--run <runId>` se ne sceglie uno. Se un
  caso esce «non trovato», il tenant ha una versione del manifest che non ha quell'entità: è
  l'informazione giusta, non un difetto — si riporta così.
- `defaults.userId` con l'**email** di un membro del ruolo di avvio, quando chi lancia la suite non lo è:
  senza, il collaudo gira per conto di chi l'ha lanciato (l'email verificata del report), e se quella
  persona non è nel ruolo i casi su un processo con ruoli di avvio escono 403.
- `--only chiave,tag,entità` esegue una parte. Utile per i casi con il tag `m365` o simili, che
  dipendono da una connessione esterna, e per rilanciare un solo caso dopo una correzione. Un valore
  combacia **anche con il target**: `--only agenda` prende pure i casi simulati sull'agente `agenda`.
- Un caso su **agente** può allegare file alla conversazione con `attachments: [./allegati/…]`, relativi alla
  cartella della suite: una scansione, un PDF, una registrazione. Il collaudo li carica come file temporanei,
  aspetta che la piattaforma li abbia analizzati e poi manda il messaggio; nel report ogni allegato porta peso,
  tempo di analisi e frammenti. Solo file di prova: documenti di fantasia e voci sintetiche, mai una scansione o
  una registrazione vera. Dettagli in `docs/blueprints/testing.md` § «Allegare un file a una chat».
- Un caso su **processo** avvia un'istanza vera e la segue finché arriva al compito umano atteso
  (o allo stato atteso, o al timeout). L'istanza resta lì: chi ha il ruolo la vedrà fra i suoi
  compiti. Dirlo all'utente prima, perché è la cosa che sorprende.
- Un caso su **orchestratore** che si ferma in HITL (`paused`) sulla strada diretta esce in errore:
  non può completare da solo, e non è un fallimento dell'orchestratore. Per un orchestratore che fa
  domande all'utente si scrive il caso con **`via: chat`** e `conversation` (il primo turno avvia,
  gli altri rispondono in ordine alle domande): percorre lo stream degli eventi come un utente e
  arriva in fondo. Se le domande superano i turni, il caso si ferma con la domanda non risposta nel
  report: si aggiunge il turno. Per un orchestratore conversazionale che chiude ogni giro con
  «vuoi altro?» basta **`expect.pausesAt: <passo userQuestion>`** sulla strada diretta. Dettagli in
  `docs/blueprints/testing.md`.
- Prima di leggere un giro come «locale», verificare che lo sia davvero: durante l'esecuzione il
  processo `xrcopilotlab-bp` deve avere una connessione verso `127.0.0.1:<porta dell'Api>`
  (`lsof -nP -a -p <pid> -iTCP`) e nel console dell'Api devono comparire righe `[KGraph]`. Un
  giro che va sull'ambiente di default risponde «dal frammento» a ogni domanda numerica e somiglia
  a una regressione della libreria: il 13/09/2026 sono state perse due ore così. La CLI ora rifiuta
  le opzioni sconosciute proprio per questo.
- `--env locale` non è un ambiente incorporato: richiede il profilo `locale` in
  `~/.xrcopilotlab-bp/profiles.json`. Se la CLI risponde «Quelli disponibili: staging, prod» il profilo
  manca: **non reinstallare la CLI e non lanciare il giro**. Si scrive con `xrcopilotlab-bp profile
  init-local` (cerca l'Api in ascolto, mostra il profilo, chiede conferma, non sovrascrive niente; la
  chiave resta in una variabile d'ambiente, mai nel file) — solo se l'utente vuole il locale. Se
  `profile` risulta un comando sconosciuto la CLI è precedente alla 2.17: `xrcopilotlab-bp update`, o il
  modello a mano in `docs/blueprints/cli-reference.md`. Un giro senza `--env` va su staging, e se da lì
  l'host non è raggiungibile i casi escono tutti in errore d'ambiente: il report è da scartare, non da
  giudicare.
- Se un'istanza locale dell'Api è il bersaglio (`--env locale`) e a un certo punto tutte le chiamate
  rispondono 500 in pochi millisecondi, non sono i casi: è l'host che ha smesso di invocare il worker
  (host `Running`, rotte inesistenti 404). Non dipende dal tipo di caso — il 13/09/2026 è successo sia
  durante un caso di processo sia a metà dei casi di chat, dopo 10-15 minuti dall'avvio. I casi
  successivi escono tutti in errore in 0 ms: si ferma il giro, si riavvia l'Api, si rilancia con
  `--only` la parte non eseguita, e si chiede la console del func host per capire perché.
- Un caso di processo fermo a `InstanceStarted → AgentTaskDispatched` vuol dire che l'esecuzione
  dell'agent task non è mai finita (anche un fallimento farebbe avanzare il token): si guarda il
  worker di AsyncOperations, e un'AsyncOperations locale che legge le code dell'ambiente condiviso è
  il primo sospetto.
- Exit code: `0` tutto passato, `7` almeno un caso non passato, `2` suite non valida, `3`
  nessun run del tag sul tenant. Il `7` **non** è un errore della CLI: è l'esito.

Il report finisce in `<scratch>/report/` (con `--out`; senza, la CLI userebbe `~/.xrcopilotlab/blueprints/<TAG>/reports/`: non lasciarglielo fare)
— `report.md` per leggere, `report.json` per tutto il resto — e mai nel repository: contiene
risposte e id del tenant. Il report registra anche l'host dell'API (`localhost:7013` per un giro
locale): l'etichetta «Staging» da sola non distingue un'API locale con i dati di staging da quella vera.

Il report va anche **nell'archivio del tenant**, accanto al manifest (#1210): la CLI stampa il suo
`reportId`. Da lì si confronta con il precedente della stessa suite — anche se lanciato dalla chat
della webapp — con `xrcopilotlab-bp test reports --tag <TAG> --compare <reportId>`, che dice caso per
caso migliorato, peggiorato o invariato: è il modo di verificare una correzione o un aggiornamento
della libreria. Una suite modificata si porta nell'archivio con `xrcopilotlab-bp test push <suite>`:
nasce una versione nuova, e la chat legge quella.

**La stessa cosa dalla webapp.** Chi non ha la CLI — sales, AI specialist, l'admin del tenant —
collauda dalla chat dei blueprint (icona `terminal`, licenza `XRCopilotLab.Blueprint`): il Blueprint
Buddy scrive le domande, le fa approvare, le esegue con lo stesso motore dopo un «Approva ed
esegui», giudica con la rubrica di questa skill e chiede alla persona come procedere sui difetti,
senza aprire issue. Le domande non previste di un orchestratore le risponde la persona dal
pannello, e il report le segna come date a mano. I casi `kind: flow` restano al terminale. Quando
l'utente lavora già lì, non serve rifare il giro con la CLI: si rilegge il report con
`test reports --compare`.

## 2-bis. Quando la suite non basta: il browser

La suite prova il prodotto **attraverso l'API**. Il cliente non usa l'API: fra la risposta e ciò che
lui vede c'è la chat, il form di avvio di un processo, la coda dei compiti — e quello strato sa
rompersi da solo, lasciando la suite verde.

Quando il caso è di quelli — il benvenuto che non compare all'apertura della chat, il campo allegato
che non si vede nel form, una voce che resta in inglese, un «da noi non funziona» senza altro — si
apre **Chrome con l'estensione Claude in Chrome** e si guarda. Funziona da Claude Code (`/chrome`,
anche nella scheda Code dell'app) e da Claude Desktop, usando la sessione già autenticata di chi
collauda.

Tre cose da non sbagliare, il resto è in [`references/browser.md`](references/browser.md):

1. **prima la suite, poi il browser** — aprirlo per qualcosa che la suite sa già dire è tempo speso
   a guardare una pagina invece che un log;
2. **si guarda, non si cambia**: niente modifiche alla configurazione dalla UI, mai su un tenant di
   un cliente in produzione. Un tenant ritoccato a mano smette di corrispondere al manifest;
3. **l'evidenza si porta via**: GIF, errori di console filtrati, richieste di rete fallite. Sono
   quelle che rendono una issue riproducibile — e vanno guardate prima di allegarle, perché una
   pagina autenticata riprende anche i dati del cliente.

## 3. Giudicare

Il report ha due specie di esito, e vanno trattate in modo diverso.

**I controlli meccanici** (`contains`, `knowledge.files`, `process.waitingAt`…) li ha già
verificati la CLI. Non ridiscuterli: se `contains: "4127/2025"` è fallito, il numero non c'è.

**Il giudizio è tuo, per ogni caso** — non solo per quelli con `expect.answer`. Leggi la
domanda, la risposta, l'attesa, i numeri trovati e le risposte sbagliate riconosciute, e dai un
verdetto: **pass**, **parziale** o **fail**, con il perché in una riga. I quattro criteri, in
ordine — esattezza dei numeri entro tolleranza e con il segno, nessuna invenzione, completezza,
forma — e il modo di applicarli sono in [`references/giudizio.md`](references/giudizio.md). Un
caso può essere `Passed` per la CLI e **fail** per te (i numeri ci sono, ma ha attribuito un
conto «dove gli sembrava giusto»); può essere `Failed` per la CLI e **pass** per te (un
`contains` che il modello ha riformulato legittimamente — e allora si corregge l'attesa).

**Se in questa sessione hai scritto o corretto tu il manifest, il giudizio non lo dai da solo.** Chi ha
scritto il prompt di un agente legge la sua risposta sapendo che cosa intendeva, e la trova giusta più
spesso di quanto lo sia. Il giudizio lo dà un **giudice indipendente** — un subagent in sola lettura che
riceve report, suite e rubrica, e **non** il tuo ragionamento né la storia delle correzioni — e tu
confronti il suo verdetto con il tuo: dove coincidono vale quello, dove divergono decide l'evidenza
del report, e se non basta il caso si mostra all'utente con i due verdetti. Il brief e le regole del
confronto sono in [`references/giudizio.md`](references/giudizio.md), § «Il giudice indipendente». Dove i
subagent non ci sono, il giudizio resta tuo e nel `giudizio.md` si scrive **«giudizio non indipendente:
dato da chi ha scritto il manifest»**.

Il giudizio si scrive in due file accanto al report, in `<scratch>/report/`:

- `giudizio.md` — una tabella caso · esito CLI · verdetto · perché, poi i casi da rivedere con
  atteso, risposta e diagnosi, poi le attese da correggere nella suite. È la parte che il report non
  può contenere, ed è quella che l'utente legge per prima;
- `giudizio.json` — i verdetti caso per caso (`{"items":[{"caseKey","verdict":"Pass|Partial|Fail|AwaitingVerification","reason","suspect":{"component","confidence","status"},"decision"}]}`).

Dopo averlo mostrato all'utente, si porta nell'archivio accanto al report:

```bash
xrcopilotlab-bp test judge --tag <TAG> --report <reportId> --file giudizio.json --summary giudizio.md --env <ambiente> --company <guid>
```

I verdetti vanno nel documento del report — `test reports --compare` li usa al posto dell'esito
meccanico, e la chat li mostra — e `giudizio.md` fra i file del report. Un giudizio già registrato
(magari dalla chat) si sostituisce solo con `--overwrite`, e solo con un sì. Una risposta sbagliata che riconosci e che la suite non elenca **va aggiunta ai
`wrongAnswers`** con la sua diagnosi: è così che il set si arricchisce.

Se il blueprint ha agent task **schedulati** su una fonte che il collaudo ha trovato rotta (un avviso
«Prove dei tool MCP», errori di credenziale nelle risposte), proporre all'utente di sospenderli con
`xrcopilotlab-bp schedule pause <chiave> --tag <TAG>` finché la fonte non è corretta: girano lo
stesso, e un esito d'errore mandato a un webhook apre un caso a ogni giro.

Per ogni agent task schedulato che alimenta un processo, prima di giudicare i casi di processo
guardare `xrcopilotlab-bp schedule logs <chiave> --tag <TAG>`: quota giornaliera, ultime
esecuzioni, e l'avviso se lo scheduler avanza mentre le esecuzioni no. Un ingresso che ha esaurito
la quota (100/giorno di default) non produce istanze e non produce errori: senza questo controllo
il collaudo lo attribuirebbe alla posta, al webhook o al motore.

**Quando l'utente prova con ingressi veri** — una mail alla casella, un dettato in chat — la suite
non c'entra e le domande diventano «è passata?», «dove sta la pratica?», «perché il calendario non
si aggiorna?». Si risponde con la CLI, non chiedendo all'utente cosa vede sullo schermo:
`schedule logs <task-di-ingresso>` dice se e quando il messaggio è passato;
`xrcopilotlab-bp instances list --tag <TAG> --running` mostra ogni istanza con il nodo del token;
`instances show <id>` gli eventi, i compiti e i dati del caso. Un token su `verifica:waiting` o
`assegna:waiting` è un compito che aspetta una persona — i passi automatici che scrivono fuori
(calendario) stanno **dopo** l'assegnazione — mentre un `AgentTaskDispatched` fermo da più di due
minuti è la issue #1000, e `show` lo segnala. Se il controllo rivela un dato sbagliato nel caso (una
data spostata di un giorno, un tipo diverso dall'atteso), dirlo prima che il passo successivo lo
usi.

Quando la casella di collaudo è nostra, il giro intero si scrive come caso **`kind: flow`**
(formato in [`testing.md`](references/testing.md)): la suite manda la mail con il
tool del blueprint, aspetta l'istanza, completa i compiti per conto di `defaults.userId`, controlla
il calendario. Va in una suite **a parte** (`<nome>-flusso.tests.yml`), lanciata con un sì
esplicito e nell'ordine del file, perché completa compiti e scrive sul calendario: prima di
proporla dire cosa lascia (istanze chiuse, eventi) e che gli eventi non vengono cancellati.

## 4. Il triage: di chi è ogni fallimento

Per ogni caso non passato (per la CLI o per te) il report porta un **sospetto**: componente,
fiducia, ragione. È un'ipotesi ancorata alle evidenze, non un verdetto, e il tuo lavoro è
**confermarla o smentirla** prima di segnalare. La tabella completa è in
[`references/triage.md`](references/triage.md); la regola di fondo è una:

> Un fallimento si attribuisce a un componente solo quando c'è un'evidenza **di quel componente**
> — un errore che lo nomina, un log che mostra che ha fatto la cosa sbagliata, un passo che
> manca dove doveva esserci. L'assenza di una cosa (nessun chunk, nessuna skill) è un indizio,
> non una prova, e va corroborata leggendo il codice.

I repository sono cloni fratelli di questo — `../xrcopilotlab-knowledge-graph`,
`../xrcopilotlab-agent-framework` — e la webapp è questo. **Leggili.** Se non ci sono — un
commerciale che prova uno scenario ha la CLI del plugin e nient'altro — la verifica è fuori
portata da qui: non ci si ferma e non si tira a indovinare, si consegna a chi può (§4-bis). Un sospetto sulla
knowledge graph con fiducia bassa diventa una segnalazione solo dopo aver guardato, per esempio,
come `CanonicalRetriever` seleziona le sorgenti per quella domanda, o se il profilo era attivo
(`KnowledgeGraphEndpoints`, tabella dei profili). Un sospetto sulle skill si conferma guardando
il selettore in `lib-skills` e l'assegnazione della skill all'agente in SQL. Le versioni che il
tenant consuma stanno in `src/XRCopilotLab/KGraph.props` (`KnowledgeGraphVersion`) e in
`AgentFramework.props` (`AgentFrameworkVersion`): vanno nella segnalazione.

Tre esiti possibili per ogni fallimento:

- **Difetto del manifest** (prompt, partizione della knowledge, attesa scritta male): si corregge
  il file — il manifest o la suite — seguendo «La correzione» qui sotto. Non è una issue.
- **Difetto di un componente, confermato**: si scrive la segnalazione (passo 5).
- **Non attribuibile**: si dice così, con le due o tre ipotesi e cosa servirebbe per decidere.
  Meglio un «non so» documentato di una issue nel repository sbagliato.

Non fermarsi al primo caso: fallimenti diversi con la stessa causa sono **una** segnalazione con
più casi a supporto, e un fallimento che si ripete su tutti i casi di un agente è quasi sempre
il manifest.

### La correzione: prima il caso rosso, poi il manifest, poi tutta la suite

Una correzione del manifest è una versione nuova, e una versione nuova può rompere ciò che funzionava.
Quattro regole, nell'ordine:

1. **Prima il caso che fallisce è nella suite.** Se il fallimento viene dalla suite, c'è già. Se viene
   da un ingresso vero, da una demo o da una lamentela del cliente, si scrive il caso, lo si esegue e lo
   si vede **fallire per la ragione diagnosticata** — non per un'attesa scritta male. Un caso che
   passa dice che la diagnosi è sbagliata o incompleta: si torna al triage. Poi `test push`.
2. **La causa prima della correzione.** Si corregge ciò che il triage ha mostrato con un'evidenza, non
   ciò che «potrebbe aiutare»: un prompt riscritto per tentativi è una versione per tentativo.
3. **La correzione si rivede prima del `push`**, come ogni versione
   ([`revisione.md`](../xrcopilotlab-blueprint/references/revisione.md): ai revisori si danno le due
   versioni e il fallimento che la correzione deve chiudere). Poi piano, sì, apply.
4. **`--only` per vedere che il caso ora passa, poi la suite intera** prima di dire che è chiuso:
   `test reports --compare <reportId>` dice che cosa è migliorato, peggiorato e rimasto uguale. Un caso
   che prima passava e ora no è un difetto della correzione, e si tratta prima di andare avanti.

**Dopo due correzioni che non chiudono lo stesso caso ci si ferma** e si dà all'utente ciò che si sa:
le due diagnosi, che cosa ha cambiato ogni versione, che cosa ha risposto l'agente. Una terza versione
per tentativi di solito dice che la causa non è nel manifest, o che manca una decisione del cliente.

Se il difetto è uno che un altro blueprint può ripetere, si propone la riga per
[`lezioni.md`](../xrcopilotlab-blueprint/references/lezioni.md): che cosa è andato storto, come si
riconosce leggendo il manifest, tag e versione.

## 4-bis. Se non puoi verificare: consegna, e vai avanti

Prima di concludere che un fallimento è «non attribuito», chiediti se il problema è che **questa
postazione non può guardare**. Si verifica, non si suppone:

```bash
ls ../xrcopilotlab-knowledge-graph ../xrcopilotlab-agent-framework
ls src/XRCopilotLab
gh repo view hevolusinnovation/xrcopilotlab-webapp-dotnet --json name
```

Se i cloni non ci sono, o non siamo dentro la webapp, o `gh` non raggiunge il repository, allora
confermare il sospetto e aprire la issue sono **fuori portata**, e non per colpa di chi collauda.

In quel caso:

1. **la suite si finisce lo stesso** — tutti i casi, report e giudizio come sempre. Fermarsi al
   primo fallimento lascerebbe il cliente senza verdetto anche sulle parti che funzionano;
2. per ogni fallimento da confermare si prepara una **consegna** a chi può guardarlo — il
   modello, gli allegati e le due cose da non fare sono in
   [`references/consegna-dev.md`](references/consegna-dev.md);
3. la si mostra all'utente e **si chiede se mandarla**, come per le bozze di issue. Il
   destinatario è `giuseppe.zileni@hevolus.it`. Se la sessione non ha uno strumento di posta,
   **dirlo**: il messaggio è pronto, sta lì, va mandato a mano. Mai dare per mandato ciò che non
   è partito;
4. quei casi restano **`🔁 in attesa di verifica`** nel giudizio e nella tabella di stato del
   cliente. Non `✅`, non `⛔`.

Il sospetto della CLI viaggia con la consegna **come sospetto**. Non avere i cloni non promuove
un'ipotesi a diagnosi: la regola del triage — un'assenza è un indizio, non una prova — vale
identica, cambia solo chi la applica.

Una cosa che questa strada ha guadagnato di recente: il manifest della versione provata si
riscarica dall'archivio con `xrcopilotlab-bp pull --tag <TAG>`, anche senza il repository. È
l'allegato senza cui il sospetto «è il prompt» non si può nemmeno valutare.

## 5. Segnalare — solo dopo un sì

Per ogni difetto confermato si prepara una **bozza** in
`<scratch>/report/segnalazioni/<n>-<repo>-<slug>.md` (con il report: `files put <cartella del report> --kind report --tag <TAG>` le porta nell'archivio), con il modello in
[`references/segnalazione.md`](references/segnalazione.md). La bozza contiene ciò che serve a
chi la riceve per riprodurre senza il tenant: la domanda, la risposta, i passi del log che
contano, i file consultati, le versioni, l'ambiente, l'id della conversazione o dell'istanza.

Poi si mostrano all'utente le bozze — titolo, repository, una riga di sintesi ciascuna — e si
chiede quali aprire. **Nessuna issue viene aperta senza questo sì**, e un sì vale per le bozze
mostrate, non per quelle che scriverai dopo.

**Le issue si aprono tutte in `hevolusinnovation/xrcopilotlab-webapp-dotnet`**, anche quando la
correzione andrà in una libreria: è lì che il lavoro dell'AI Team viene pianificato (progetto
«AI Team» #5), e le label dicono il componente — `kgraph` per la knowledge graph, `skills` per
l'agent-framework, `blueprints` per il resto — più `bug`. Il repository della libreria si cita nel
corpo come **dove guardare**, non come destinazione. Si apre con la skill
`xrcopilotlab-issue-report`, che scrive la issue problem-only in inglese e la registra nel
progetto: le si passa il problema (comportamento osservato, impatto, come riprodurre con il caso
della suite, comportamento atteso), **non** la bozza tecnica. La bozza tecnica — metodo
sospettato, passi del log, numeri, versioni — resta nel report, e la issue la cita in chiusura
come «Technical evidence: blueprint test report of <data>, case <key>» nella riga ammessa
`> Implementation notes captured for the planning phase.`

Il titolo comincia con il componente — «Knowledge graph: …», «Skills: …», «BPM: …» — e la issue
porta **anche l'inverso**: che cosa dovrebbe succedere, scritto come il caso della suite, così chi
corregge ha già il test di regressione. Se il difetto è di retrieval su un file tabellare, nel
corpo si propone il caso anche per la suite di regressione della libreria
(`AssessmentRegressionTests`, variabile `KG_ASSESSMENT_DATA`, nel clone della knowledge graph).

Dopo l'apertura, riportare i numeri delle issue nel `giudizio.md` accanto ai casi. Nessuna label di
versione: in quale release entra una issue lo decide Marcello Marchetti (`mamarche`).

## 6. Le domande di prova per il cliente

Al termine di un collaudo — e sempre al collaudo finale, quando il manifest è stabile — si
aggiornano o si scrivono **le domande di prova** (l'artifact «<Scenario> — domande di prova»), con la traduzione di
[`references/guida-cliente.md`](references/guida-cliente.md): la tabella di stato in testa presa
dall'ultimo giudizio (✅ pronta · 🟡 da correggere · ⛔ da non mostrare come funzionante · ⏳ attende
una fonte), le domande della suite con atteso e risposte sbagliate nella lingua del cliente, la
scheda di valutazione, e la sezione interna per chi conduce con i difetti aperti e i numeri di issue.

**Le stesse domande vanno nella scheda del Blueprint Marketplace**, senza tabella di stato e senza la sezione
per chi conduce: dopo ogni `test push` (suite nuova o cambiata) proporre all'utente il modo `domande <TAG>` della
skill `xrcopilotlab-blueprint-marketplace` (del team: chiedila a chi cura il marketplace), che le ricava dalla
suite nell'archivio. La fonte resta una sola, la suite: l'artifact e la scheda sono due traduzioni della stessa.

**La guida allo scenario** — il documento che racconta al cliente il flusso, dove lavora l'AI, le
domande di esempio e come è fatto il suo ambiente, con la sua pagina web — **non** si scrive qui, e
non riporta gli esiti del collaudo: un collaudo da solo non la fa aggiornare. Quando una correzione
nata dal collaudo diventa una versione del manifest che cambia ciò che il cliente vede, proporre
all'utente di aggiornarla con [`xrcopilotlab-blueprint-guide`](../xrcopilotlab-blueprint-guide/SKILL.md).

Si pubblicano come **artifact**, non come file in un repository — chi le usa, un Sales o un AI
Specialist dal plugin, spesso non ne ha uno: la pagina e, fra i suoi `files`, la sorgente
`demo-domande.md`, così la prossima sessione la rilegge (`Artifact` `action: "read"`, `path`) e la
ripubblica allo stesso `url`. Come, in [`references/guida-cliente.md`](references/guida-cliente.md).
Senza id del tenant, con lo stato reale e non quello sperato, e si **mostrano all'utente** prima di
darle per finite. Il triage resta
nel giudizio: al cliente si dice cosa non funziona e quando sarà corretto, non dove nel codice.

## 7. Chiudere

Riportare all'utente, in quest'ordine: quanti casi, quanti passati per la CLI, quanti per il
giudizio, **e chi l'ha dato** (giudice indipendente, oppure tu, dichiarandolo non indipendente); quante
versioni del manifest ha chiesto il collaudo dalla prima all'ultima, e quali casi le hanno chieste; i fallimenti attribuiti, per componente; le segnalazioni aperte con i numeri; i casi
**consegnati a uno sviluppatore** e se il messaggio è partito o è solo pronto; ciò
che è rimasto non attribuito e perché; dove stanno report e giudizio, **il link** all'artifact delle domande di prova, e se la guida allo scenario va aggiornata. E
ricordare che la suite, se l'hai cambiata, va **portata nell'archivio** con `test push`: è la
regressione del blueprint, e la prossima versione della libreria si collauda rilanciandola. Niente
di tutto questo va nel repository.

## Cosa non fare

- Non lasciare le domande di prova solo in un file locale o in un repository: sono un artifact, con la
  sorgente dentro, e un aggiornamento va allo stesso `url`.

- Non chiamare l'API a mano (`curl`, `.Client`): tutto passa da `xrcopilotlab-bp test`. Se
  manca un'evidenza, si estende la CLI, non si aggira.
- Non eseguire su un ambiente o un tenant che l'utente non ha indicato, e mai `--env prod` su
  un tenant che non sia quello di Hevolus.
- Non aprire issue senza un sì esplicito per quelle bozze, e non aprirle nei repository delle
  librerie: vanno nella webapp, con la label del componente.
- Non attribuire un fallimento a una libreria per esclusione: senza un'evidenza di quel
  componente, è «non attribuito».
- Non trasformare «non posso verificare» in una diagnosi: senza i cloni il sospetto resta un
  sospetto, e si consegna a chi può guardarlo (§4-bis).
- Non dire che una mail è stata mandata se la sessione non aveva uno strumento per mandarla, e
  non mandarla senza averla mostrata.
- Non marcare `✅` un caso consegnato e non ancora verificato: l'esito è `🔁 in attesa di verifica`.
- Non scrivere `TODO` in una domanda per «vedere cosa succede»: il validatore lo blocca, e a
  ragione — manderebbe al tenant la parola «TODO».
- Non scrivere nelle domande di prova id di istanze, run, webhook o chiavi, né il triage per
  componente: quello sta nel giudizio.
- Non dichiarare «collaudato» nelle domande di prova ciò che ha passato solo una simulazione o una
  prova a secco: si scrive come è stato provato.
- Non scrivere qui la guida allo scenario né la sua pagina web: è di `xrcopilotlab-blueprint-guide`.
- Non copiare nella issue della webapp il dettaglio tecnico: la regola problem-only vale anche
  per le issue che nascono da un collaudo.
- Non correggere il manifest e la libreria nello stesso giro: prima si sistema ciò che è del
  manifest e si rilancia; ciò che resta è ciò che si segnala.
- Non correggere il manifest prima che il caso che fallisce sia nella suite, e non dichiarare chiusa
  una correzione dopo il solo `--only`: serve la suite intera, con il confronto.
- Non fare una terza versione per lo stesso caso senza averne parlato con l'utente.
- Non presentare come indipendente un giudizio dato da chi ha scritto il manifest.
