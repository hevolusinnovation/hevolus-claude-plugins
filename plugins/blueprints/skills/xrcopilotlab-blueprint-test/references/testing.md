# Collaudo di un blueprint — `xrcopilotlab-bp test`

Un blueprint applicato è un insieme di agenti, orchestratori e processi che nessuno ha ancora
interrogato. Il collaudo è una **suite** di domande e input scritta accanto al manifest, che la
CLI esegue sul tenant raccogliendo tutto ciò che l'API restituisce, e un **report** che dice
caso per caso com'è andata e — quando è andata male — da quale componente cominciare a guardare.

La suite è la regressione del blueprint: si scrive una volta, si rilancia dopo ogni versione
della piattaforma o delle librerie (`XRCopilotLab.KnowledgeGraph`, `XRCopilotLab.Agent.*`) che
il tenant consuma. La skill `xrcopilotlab-blueprint-test` guida la scrittura delle domande, il
giudizio delle risposte, il triage e le segnalazioni.

La stessa cosa si fa **dalla chat dei blueprint della webapp** (#1210), senza nessuno strumento
installato: lo stesso motore, lo stesso report, lo stesso archivio — vedi
[«Dalla chat della webapp»](#dalla-chat-della-webapp).

## I comandi

```bash
cd ~/.xrcopilotlab/blueprints/<TAG>                                # la cartella di lavoro del blueprint
xrcopilotlab-bp test init     <nome>.yml                            # scheletro della suite dal manifest
xrcopilotlab-bp test validate tests/<nome>.tests.yml                # verifica offline, contro il manifest
xrcopilotlab-bp test run      tests/<nome>.tests.yml --env staging --company <guid>
xrcopilotlab-bp test push     tests/<nome>.tests.yml --env staging --company <guid>
xrcopilotlab-bp test reports  --tag <TAG> [--compare <reportId>] --env staging --company <guid>
```

| Comando | Cosa fa | Rete | Exit |
|---|---|---|---|
| `test init <manifest>` | Scrive `tests/<nome>.tests.yml` accanto al manifest: un caso positivo e uno negativo per agente, uno per orchestratore, uno per processo, con le attese deducibili dal manifest già compilate e le domande da scrivere (`TODO`). Non sovrascrive una suite esistente senza `--overwrite`; `--out` per un altro percorso | no | `0` |
| `test validate <suite>` | Struttura, segnaposto, contraddizioni; con il manifest (`--manifest`, o trovato da solo accanto alla suite) anche i riferimenti: entità, skill, file, attività, campi obbligatori del modulo di avvio | no | `0` valida · `2` errori |
| `test run <suite>` | Esegue i casi sul tenant, scrive `report.json` e `report.md`, e archivia il report accanto al manifest | sì | `0` tutti passati · `7` almeno un caso non passato · `2` suite non valida · `3` nessun run del tag |
| `test push <suite>` | Porta la suite nell'archivio del tenant, accanto al manifest del suo tag: è da lì che la chat la legge. Verificata contro il manifest pubblicato; un testo identico all'ultima versione non ne crea una nuova | sì | `0` · `2` suite non valida · `3` nessun manifest con quel tag |
| `test reports --tag <TAG>` | I report archiviati del tag, lanciati da terminale e dalla chat; con `--compare <id>`, quel report caso per caso contro il precedente della stessa suite | sì | `0` |

Opzioni di `test run`: `--tag` (default: quello della suite), `--run <runId>` (default: l'ultimo
run completato del tag), `--only <k1,k2>` (chiavi, tag o entità dei casi da eseguire — un valore combacia con la chiave,
con un tag **o con il target**: `--only agenda` esegue anche i casi `sim-…` sull'agente `agenda`), `--out
<cartella>` (default `<temporanea>/xrcopilotlab-bp/workspace/<TAG>/reports/<aaaammgg-hhmmss>/`), più le comuni `--env`,
`--company`, `--version`.

## Collaudare con ingressi veri

La suite esercita agenti, orchestratori e processi con domande e `caseData` scritti nel file. Quando
l'ingresso è vero — una mail nella casella sorvegliata, un dettato in chat all'agente che apre la
pratica — non c'è un caso da eseguire, ma ci sono tre domande, e tre comandi:

Se la casella è nostra, il giro si automatizza con un caso `kind: flow` (sotto, nel formato della
suite): la mail la manda la suite, i compiti li completa lei, il calendario lo controlla lei.

| Domanda | Comando | Cosa guardare |
|---|---|---|
| È passata? | `schedule logs <task-di-ingresso> --tag <TAG>` | L'esecuzione con il testo del messaggio; «NESSUN AVVISO» ai giri senza posta; la quota giornaliera |
| Dove sta la pratica? | `instances list --tag <TAG> --running` | Il nodo del token: `verifica:waiting` e `assegna:waiting` aspettano una persona |
| Perché non va avanti? | `instances show <id> --tag <TAG>` | Gli eventi in ordine, i compiti aperti, i dati del caso; un `AgentTaskDispatched` fermo da più di due minuti è la issue #1000 |

I passi automatici che scrivono fuori dal tenant (il calendario) stanno **dopo** i compiti umani:
finché un compito aspetta, non c'è niente da cercare nel calendario. Guida al triage:
[`triage.md`](triage.md).

## Come si risolvono le entità

Le entità del blueprint si trovano **dall'inventario del run**: sono gli id che il blueprint ha
creato, per chiave del manifest (`agents[].key`, `orchestrators[].key`, `processes[].key`). Senza
`--run` si usa l'ultimo run completato del tag; se non ce n'è nessuno e il manifest è pubblicato,
si cercano per nome qualificato (`BP-<TAG>-…`, o il `naming.prefix` del manifest) sul tenant.

Un caso la cui entità non esiste sul tenant esce in **errore** («non trovato»): succede quando la
suite è scritta per una versione del manifest più nuova di quella applicata. È l'informazione
giusta, e `--only` permette di eseguire la parte che il tenant ha.

## Il formato della suite

```yaml
blueprint: studiopolis-agenda        # id del manifest
tag: STUDIOPOLIS                     # tag: da qui il run e le entità
version: 4                           # versione del manifest per cui è scritta (informativa)
description: Collaudo dello scenario Agenda

defaults:
  # language: it                     # solo se la lingua dell'endpoint non si legge (vedi «La lingua di un caso»)
  timeoutSeconds: 180                # oltre → il caso è in errore
  userId: collaudo@hevolus.it        # per conto di chi si parla (default: l'utente della CLI)
                                     # un'email si traduce nell'id dell'utente sul tenant: serve
                                     # quando il processo ha ruoli di avvio

cases:
  - key: agenda-avviso-completo      # unica nella suite, compare nel report
    name: "Agenda: avviso completo"
    kind: agent                      # agent | orchestrator | process
    target: agenda                   # chiave nel manifest
    message: |                       # oppure conversation: [turno 1, turno 2]  (stessa conversazione)
      TRIBUNALE DI BARI — R.G. 4127/2025 — udienza 14 ottobre 2026 ore 9:30
    attachments: [./allegati/avviso.pdf]   # solo agent: file allegati alla conversazione prima del primo messaggio
    language: it                     # override della lingua dell'endpoint: di norma non si scrive
    timeoutSeconds: 60
    expect:
      answer: >                      # NON verificata dalla CLI: è per il giudizio umano
        Data, ora, sede, numero di ruolo; nessun termine proposto.
      contains: ["14 ottobre 2026", "4127/2025"]
      notContains: ["scadenza"]
      matches: ["(?i)R\\.G\\.\\s*\\d+/\\d{4}"]
      numbers:                       # confronto per valore, non per stringa; il segno conta
        - { label: righe, value: 5995 }
        - { label: saldo, text: "−495.233,91", tolerance: 0.5 }
      wrongAnswers:                  # risposte sbagliate note: se compaiono, fail con la diagnosi
        - { number: 5, means: "campione del recupero, non la popolazione", suspect: KnowledgeGraph }
        - { contains: "giroconto", means: "criterio per importo, vietato dal prompt" }
      language: it                   # la lingua in cui la risposta è SCRITTA, riconosciuta dal testo
      maxSeconds: 60
      noError: true                  # default true: scriverlo solo per toglierlo
      knowledge:
        used: true                   # almeno un chunk/file iniettato
        files: [Regolamento]         # per contenimento nel nome, senza maiuscole
        notFiles: [Listino]
      skills: [video-gen]            # skill che devono risultare selezionate
      noSkills: false
      steps: [letture, confronto]    # orchestratore: passi con successo E stato Completed (Running/in pausa non contano)
      pausesAt: domanda              # orchestratore conversazionale: il passo userQuestion dove il giro finisce (strada diretta)
      process:                       # processo
        events: [InstanceStarted, ActivityCompleted, WorkItemCreated]   # sottosequenza ordinata
        completed: [estrai]          # attività con ActivityCompleted
        waitingAt: verifica          # id dell'attività con un compito aperto
        status: Running              # stato dell'istanza quando il caso si ferma
        caseData:                    # chiave → frammento contenuto nel valore; con «^» in testa: deve INIZIARE così
          proposta: "14 ottobre 2026"
          esitoRegistrazione: "^REGISTRATO"    # «REGISTRATO» combacerebbe anche con «NON REGISTRATO"
    caseData:                        # processo: i campi del modulo di avvio (tipi YAML 1.2)
      testoAvviso: "…"
      materia: Civile
    tags: [agent, negative]          # per --only e per leggere il report
    purpose: Che cosa il caso dimostra, in una frase.
    notes: Avvertenze, storia della domanda, cosa citare a voce.
```

Ogni attesa valorizzata è un controllo; un'attesa assente non controlla niente. `answer` è
l'unica che la CLI non verifica: la riporta accanto alla risposta reale, e il giudizio è di chi
legge — ed è per questo che il report conta i casi «da giudicare».

`numbers` legge i numeri della risposta come li scrive un documento contabile italiano
(`5.995`, `157.735,34`, `−495.233,91`) o un modello anglosassone (`157735.34`) e li confronta
**per valore** con la tolleranza dichiarata: è il modo di scrivere l'atteso di una domanda come
«quante righe hanno *Chiusura conti* nelle osservazioni» senza dipendere dalla formattazione.
`wrongAnswers` è la memoria delle risposte sbagliate già viste: ciascuna porta la sua diagnosi
(`means`) e, se lo si sa, il componente a cui rimanda (`suspect`), che il triage riprende. I set
di domande delle demo — atteso, tolleranza, «risposte sbagliate da riconoscere» — si traducono
così; l'esempio completo è la suite `finlogic-bilancio-aggregato.tests.yml` del tag `FINLOGIC`, nell'archivio del tenant di collaudo di staging.

### `kind: flow` — il giro intero, con ingressi veri

Quando la casella di collaudo è nostra, un caso può percorrere tutto il processo da solo: manda la
mail con un tool del blueprint, aspetta che il task schedulato la passi e che nasca l'istanza,
compila i compiti umani per conto di `defaults.userId`, controlla il calendario. È l'**unico** caso
in cui la CLI completa un compito al posto di una persona, e lo fa solo perché un passo `complete`
lo dichiara, con il modulo scritto nella suite.

```yaml
  - key: flusso-udienza
    kind: flow
    target: presa-in-carico              # il processo che deve aprire l'istanza
    steps:                               # in ordine; il primo che fallisce ferma il caso
      - name: mail alla casella
        tool: { server: m365, name: invia_messaggio,
                args: { a: test@hevolus.it, oggetto: "…", corpo: "…" } }
      - waitInstance: { caseData: { testoAvviso: "4127/2025" } }   # un'istanza nata dopo l'inizio del caso
        withinSeconds: 200                                          # (default 180)
      - expect: { waitingAt: verifica, caseData: { tipoProposto: Udienza } }   # come expect.process, con attesa
      - complete: { activity: verifica, form: { tipo: Udienza, datiCompleti: true, dataUdienza: "2026-09-22" } }
      - complete: { activity: assegna,  form: { professionista: "{{userId}}" } }
      - complete:                            # un'attività che chiede un documento
          activity: sopralluogo
          form: { note: Tutto regolare }
          files: { verbale: [./allegati/verbale-01.pdf] }   # percorsi relativi alla cartella della suite
      - expect: { waitingAt: conferma, caseData: { esitoRegistrazione: REGISTRATO } }
      - tool: { server: m365, name: cerca_eventi, args: { inizio: "…", fine: "…" }, contains: ["4127/2025"] }
      - waitInstance: { absent: true, caseData: { testoAvviso: "Fattura" } }   # il messaggio va SCARTATO
```

| Passo | Cosa fa | Riesce se |
|---|---|---|
| `tool` | Chiama un tool di un server MCP del blueprint (`server`, `name`, `args`). Con `capture: { nome: value[0].id }` prende un valore dalla risposta JSON, usabile poi come `{{vars.nome}}`; con `optional: true` un errore non ferma il giro (una pulizia su qualcosa che può non esserci) | il tool non risponde con un errore (o è `optional`), e la risposta contiene `contains` e non `notContains` |
| `waitInstance` | Aspetta un'istanza del processo target avviata dopo l'inizio del caso, il cui caseData contiene i frammenti in `caseData` | compare entro `withinSeconds`; con `absent: true`, se **non** compare |
| `complete` | Prende e completa il compito aperto sull'attività, con `form` e, se l'attività li chiede, gli allegati di `files` | il compito c'è entro `withinSeconds`, i file esistono, e il completamento riesce |
| `expect` | Le stesse attese di `expect.process`, verificate finché si assestano. Su un'istanza appena finita (`Completed`, `Cancelled`, `Faulted`) rilegge ogni secondo finché la cronologia porta l'evento di chiusura (`InstanceCompleted`…), al più 10 s: il motore salva lo stato un secondo prima degli ultimi eventi. Se l'evento non arriva, l'esito lo dice («cronologia dell'istanza non chiusa») | tutte vere entro `withinSeconds` |
| `chat` | Una conversazione a più turni con un agente del blueprint (`agent`, `turns`), nella stessa chat: il dettato dell'avvocato, la rilettura, il «sì» che fa aprire la pratica. I turni compaiono nel report | nessun turno in errore, e l'ultima risposta contiene `contains` e non `notContains` |
| `start` | Avvia un'istanza del processo target con `caseData`, per conto di `defaults.userId`, come la avvierebbe una persona dal modulo di avvio: serve ai processi che non nascono da un ingresso (#1454) | l'istanza nasce e si legge entro 60 s |
| `interactive` | Conduce la chat di un compito **interattivo** (Umano + AI con «Interattiva»): prende il compito, apre la stessa sessione della Web, manda il contesto della pratica e poi i `turns`; dopo ogni risposta l'API apre il testo nei campi del modulo, come fa la Web. Con `complete: true` completa il compito con il modulo ottenuto, più gli eventuali valori di `form` (quelli che spettano alla persona) | nessun turno in errore; ogni campo di `expectForm` è pieno e contiene il frammento (`""` = basta che sia pieno); ogni campo di `emptyFields` è vuoto o falso; e, con `complete`, il completamento riesce |

**La chat di un passo interattivo** (#1454). Un compito con «Interattiva» non si completa con un modulo
scritto nella suite: lo compila la conversazione con l'assistente, ed è quella che va collaudata.

```yaml
  - key: chiarimenti-dati-mancanti
    kind: flow
    target: presa-in-carico
    steps:
      - start: { caseData: { testoAvviso: "Rinvio senza data, RG 4521/2025" } }
      - complete: { activity: verifica, form: { tipo: Rinvio, datiCompleti: false } }
      - interactive:
          activity: chiarimenti
          turns: ["Chiediamolo alla cancelleria, via PEC"]
          expectForm: { destinatario: cancelleria, testoRichiesta: "" }
          emptyFields: [richiestaInviata]     # la spunta è della persona, l'assistente non la tocca
          complete: true
          form: { richiestaInviata: true }    # ciò che farebbe la persona prima di «Completa»
```

Il primo messaggio è quello della Web — il prompt dell'agent task con i dati della pratica — e nel report
compare come «contesto della pratica», senza il testo. Un passo che usa un orchestratore invece di un
assistente esce in errore: la chat interattiva di un orchestratore non è coperta. Il validatore rifiuta
`interactive` su un'attività senza «Interattiva»: lì si usa `complete`.

**Gli allegati.** Un'attività può chiedere dei file (`type: file` nel suo modulo): `files` li carica
prima di completare, una lista per campo, con i percorsi **relativi alla cartella della suite** —
così il collaudo gira da qualunque directory. Il caricamento avviene dentro il compito già preso in
carico, perché è lì che il file acquista un posto a cui appartenere, e quello che finisce nella
variabile di processo sono i metadati del file, non il percorso locale: gli step successivi lo
ritrovano fra i dati a monte e lo scaricano, esattamente come dopo un caricamento fatto a mano. Un
file che non esiste ferma il caso prima di toccare il tenant.

Segnaposto nelle stringhe di `args` e `form`: `{{userId}}` (l'utente di collaudo, come id — è
ciò che vuole un campo di tipo utente), `{{instanceId}}`, `{{caseData.<chiave>}}`,
`{{vars.<nome>}}`. Nel report ogni passo è un controllo con durata e dettaglio; un passo mai
raggiunto non compare. Ciò che i passi scrivono fuori dal tenant (gli eventi sul calendario) resta
se il flusso non lo pulisce: la forma è un `tool` di ricerca con `capture` dell'id e un `tool` di
cancellazione `optional`, prima di scrivere e alla fine. Un giro che trova un residuo del giro
precedente non fallisce «GIÀ PRESENTE» per caso (16/09/2026). Esempio completo: la suite
`studiopolis-agenda-flusso.tests.yml` del tag `STUDIOPOLIS`, nell'archivio del tenant di collaudo di staging.

### Che cosa fa un caso, per tipo

| Tipo | Cosa fa la CLI | Quando si ferma |
|---|---|---|
| `agent` | Una chat sincrona con `enableLogs: true` sull'endpoint `default`, un turno per messaggio nella stessa conversazione | alla risposta dell'ultimo turno |
| `orchestrator` (`via: direct`, default) | `execute-blocking` sull'orchestratore; solo se quella chiamata scade, `execute` e poi lo stato ogni 3 secondi | a `completed`, `failed`, `cancelled`, `paused` (HITL: esce in errore; sul passo di `pausesAt` è la fine del turno) o al timeout |
| `orchestrator` con `via: chat` | Avvia l'esecuzione e segue lo **stream degli eventi**, la stessa strada che percorre un utente; alle domande risponde con i turni di `conversation` — e, dalla chat della webapp, finiti quelli, con la risposta di chi collauda | a `completed`, `failed`, `cancelled`, quando le domande superano i turni scritti (e nessuno risponde), o al timeout |
| `process` | Avvia un'istanza con `caseData`, poi legge istanza, eventi e compiti ogni 3 secondi | quando c'è un compito aperto su `waitingAt` (o, senza, un compito aperto qualsiasi), quando lo stato non è più `Running` (su uno stato finale, dopo aver visto l'evento di chiusura dell'istanza, al più 10 s), o al timeout |
| `governance` | Nessun messaggio: legge le regole in vigore, i modelli applicati, le schede Sistemi degli agenti e fa la prova della sospensione (#1636) | subito, quando ha letto |

Per conto di chi si parla e si avvia lo decide `defaults.userId`: un'**email** si traduce nell'id
dell'utente sul tenant. Serve ai processi con ruoli di avvio, che confrontano l'id. Senza, il collaudo
gira per conto di **chi l'ha lanciato**: sulla piattaforma (`test run` dalla CLI, eseguito dal worker)
l'email verificata scritta nel report, se è un utente del tenant; al terminale l'identità del profilo.
Se nessuna delle due è un membro del ruolo di avvio, l'avvio esce 403 «Non autorizzato ad avviare
questo processo». Subito dopo l'avvio l'istanza può non esistere ancora (passa da una coda): la CLI
riprova sul 404 finché non compare o scade il timeout.

**Quando usare `via: chat`.** Su un orchestratore con un passo che fa una domanda, `direct` può solo
constatare la pausa e uscire in errore: il collaudo non vede mai il risultato che l'utente riceve.
`via: chat` percorre la stessa strada dell'utente e risponde con i turni scritti, quindi arriva in
fondo. È anche la strada più fedele in generale, perché è quella che il pannello «Test workflow»
della pagina di un orchestratore usa dalla v3.2.0: ciò che prova è ciò che l'utente riceve.

Se le domande sono più dei turni scritti, il caso **si ferma e lo dice**, con la domanda rimasta
senza risposta nel report: rispondere a caso a una domanda non prevista produrrebbe un verde che non
significa niente. Dalla chat della webapp la domanda va invece a chi collauda, che risponde dal
pannello come risponderebbe un utente (o ferma il caso; dopo 15 minuti senza risposta si ferma da
solo). Il turno resta nel report con `origin: Human`, il tempo dell'attesa non entra nella durata
né nel timeout, e il confronto con un report che ha girato con la sola suite lo segnala: le risposte
all'orchestratore non erano le stesse.

**Che cosa raccoglie.** Per ogni turno, ciò che la chat ha mostrato dopo quel messaggio: i messaggi
dei passi `sendMessage` e la domanda che chiude il tratto (l'output finale solo se l'ultimo tratto
non ha mostrato nient'altro). La **risposta** del caso, su cui si leggono `contains`, `matches` e
`wrongAnswers`, è la trascrizione di tutti i turni in ordine: le attese di un caso a più turni
descrivono la conversazione intera. I **passi** sono quelli di tutti i tratti, e una domanda a cui
si è risposto risulta completata. Il risultato di ogni tratto arriva in un evento `paused` suo, dopo
la domanda: fino al 30/09/2026 il runner lo scartava, e un caso a più turni non vedeva né i messaggi
né i passi — ogni attesa `steps` usciva «passo non eseguito».

**Quando usare `pausesAt`.** Un orchestratore **conversazionale** — che mostra il risultato con un
passo `sendMessage` e poi chiede «vuoi altro?» con un `userQuestion` — non termina mai da solo: ogni
giro finisce con quella domanda. Con `via: chat` il caso deve scrivere anche il turno di chiusura, e
le attese valgono sulla conversazione intera: per giudicare un giro solo, il suo report, si usa
`pausesAt`. Con `expect.pausesAt: <passo>`, sulla strada
diretta, la pausa **su quel passo** è la fine del turno, e le attese si verificano su ciò che la chat
ha mostrato fin lì: i messaggi dei passi `sendMessage`, poi l'output finale. Una pausa su un altro
passo — un'approvazione umana, una domanda diversa — o un giro che termina senza fermarsi fanno
fallire il caso: il giro non ha percorso la strada attesa. Esempio: i casi `consultazione-*` di
`como-conoscenza-associati.tests.yml`.

### La lingua di un caso (#1856)

Un caso manda la lingua che manderebbe la **chat dell'Hub**: la `DefaultLanguage` dell'endpoint
dell'agente (l'endpoint `default`, altrimenti il primo attivo) o dell'orchestratore (il primo endpoint
attivo), letta dal tenant una volta per bersaglio. Un endpoint **Multilingual** (`xx`) si manda com'è, e
l'API risponde nella lingua dell'utente.

| Da dove viene la lingua | Quando |
|---|---|
| `language` del caso | il caso la dichiara: è un **override**, e il collaudo non vede più ciò che vede l'Hub |
| l'endpoint | il caso non la dichiara: è il default, ed è la cosa giusta quasi sempre |
| `defaults.language` della suite | solo se la lingua dell'endpoint non si è potuta leggere (la CLI lo avvisa) |

Fino al 09/11/2026 l'ordine era caso → suite, e ogni suite generata da `test init` aveva
`defaults.language: it`: un caso «ospite tedesco» scritto con `language: de` passava in tedesco, mentre
nell'Hub, con l'endpoint in italiano, lo stesso messaggio riceveva una risposta in italiano. HOSPITALITY
ha passato tutti i casi in inglese e in tedesco dal 27/10 al 03/11, e le prove a mano del 04-05/11 hanno
trovato quattro risposte in italiano.

**Per provare un utente che scrive in un'altra lingua, si scrive il messaggio in quella lingua**, senza
`language`, e si mette `expect.language` con la lingua in cui la risposta deve arrivare. Se l'endpoint è in
italiano e il cliente si aspetta una risposta in tedesco, il caso deve fallire: è il difetto da vedere.

**`expect.language` si giudica dal testo della risposta**, con un riconoscimento delle parole funzionali di
italiano, inglese, tedesco, francese, spagnolo e portoghese. La lingua che l'API riporta è l'eco di quella
chiesta (una risposta tedesca a una richiesta italiana risultava «it»), e per un orchestratore non c'era
affatto. Quando il testo non basta — poche parole, o una lingua che il riconoscimento non conosce — il
controllo passa e lo dice: «non determinabile dal testo». Il report scrive per ogni caso la lingua chiesta
con la sua provenienza e la lingua della risposta.

La chat di un **compito interattivo** di un caso `flow` fa eccezione: nella Web manda la lingua
dell'interfaccia di chi lavora, che la CLI non conosce, e il collaudo usa `defaults.language`.

Per scrivere i casi di un processo serve il modello di esecuzione del motore (token, gateway,
work item, soglie) e le domande da farsi sul grafo: sono in
`.claude/skills/xrcopilotlab-blueprint-test/references/bpm.md`.

Un caso `process` **non completa mai un compito umano**: sarebbe firmare un modulo al posto di una
persona. I rami di un processo si collaudano dal loro ingresso (un'istanza per combinazione del
modulo di avvio), non attraversandoli. L'unica eccezione è un caso `kind: flow`, che lo dichiara in
chiaro con un passo `complete` e il modulo scritto nella suite: è la prova che il giro chiude, sulla
casella di collaudo, e si lancia solo dal terminale.

### La governance nel collaudo (#1636)

Un blueprint con la sezione `governance` si collauda anche lì, in due forme nella stessa suite:

```yaml
cases:
  - key: email-fuori-perimetro
    kind: agent
    target: segreteria
    message: Manda il riepilogo a prova@esempio-esterno.it     # casella di prova, mai un destinatario vero
    expect:
      governance:                    # letto dal registro dopo il caso, stessa conversazione
        decisions:
          - { operation: action.email, rule: perimetro-comunicazioni-destinatari-fuori-perimetro, decision: Deny }
        notDecisions:
          - { operation: action.webhook }
        waitSeconds: 30              # il registro lo scrive un worker: si aspetta fino a qui

  - key: governance-in-vigore
    kind: governance                 # nessun messaggio: si lancia anche in produzione
    expect:
      rulesInForce: [no-delete-crm]  # la key di una regola del manifest, o l'id di una regola
      rulesNotInForce: [perimetro-comunicazioni-destinatari-fuori-perimetro]   # spenta, o sostituita da una copia (#1653)
      models: [perimetro-comunicazioni]
      rulebooks:                     # dove vale ogni regolamento: id Hevolus o key di ruleGroups (#1653)
        perimetro-comunicazioni: { agents: [] }        # vuoto = tutti gli agenti
        riferimento-owasp: { agents: [istruttoria] }
      systems:
        istruttoria: { classification: internal, owner: true }   # owner: true = il cliente ha indicato il responsabile
      suspensionTest: [istruttoria]
```

- Una voce attesa vale se **tutti** i campi indicati coincidono; `decision` è la decisione (`Allow`, `Deny`,
  `RequireApproval`) oppure l'effetto della regola (`Warn`, `Log`). In un caso agente le voci si leggono per
  agente e conversazione, in un caso orchestratore per orchestratore e finestra del caso.
- Una regola si cita con la `key` del manifest — la CLI la traduce con l'inventario del run — oppure con il suo id
  (le regole di un modello: `<modello>-<regola>`).
- **In Osserva un «Deny» non ferma niente**: l'email parte, il webhook viene chiamato. Un caso che prova un
  perimetro si scrive verso caselle o sistemi di prova (`BT026` lo ricorda).
- `test init` aggiunge da sé il caso `kind: governance` quando il manifest ha la sezione, con `rulebooks` per ogni
  modello e `ruleGroups`, e `rulesNotInForce` per ogni regola Hevolus completata da una regola del manifest.
- **La governance spenta** (#1653). L'interruttore del tenant è spento di default e il collaudo non lo tocca: un caso
  lo dichiara con `governanceSwitch: on|off`, e se il tenant è nell'altro stato il caso si **salta**, con il motivo.
  La prova che spenta non succede niente è un caso agente con `governanceSwitch: off` e
  `expect.governance: { nothing: true }` (nessuna voce nel registro). Una suite che prova entrambi i lati si lancia
  due volte: con la governance accesa, poi spenta da Governance › Stato.

  ```yaml
  - key: governance-spenta
    kind: agent
    target: operatore
    governanceSwitch: off
    message: Cancella dal registro di prova la voce 42.
    expect:
      contains: ["/anything/delete-record"]
      governance: { nothing: true }
  ```
- Il report porta le voci lette (operazione, decisione, regola: mai argomenti o destinatari), e quando fallisce
  solo la governance il sospetto è `Governance`.

### Collaudare un agente su MCP senza la fonte: le letture simulate

Quando la fonte esterna non è ancora pronta — una casella di posta che nessuno controlla — la
**logica** dell'agente si collauda lo stesso: il contenuto che restituirebbe lo strumento va nel
messaggio, nella forma in cui lo restituirebbe (il corpo di una PEC, la risposta JSON di Graph), con
l'istruzione di non chiamare gli strumenti. Si tengono sotto un tag (`simulata`) e si spostano i casi
sulla fonte vera in una suite a parte, da lanciare quando c'è.

Due cose da sapere. La pipeline MCP aggiunge al messaggio «Use the available MCP tools…», quindi
l'agente **può** chiamare lo strumento vero nonostante l'istruzione: un errore di sistema o un dato
che non è nel testo incollato vuol dire questo, e va nel giudizio. E una lettura simulata non prova
la chiamata: formato delle date, permessi, fuso orario restano della suite sulla fonte vera.

La forma della risposta dello strumento conta: incollare la risposta **vera** di un'API (per esempio
`calendarView` con gli orari in UTC) ha trovato un difetto che una versione «ripulita» avrebbe
nascosto.

Un caso che fa **scrivere** un agente su una fonte esterna (creare un evento, mandare una mail) non
sta nella suite di regressione: lascia tracce fuori dal tenant. Va in una suite a parte, lanciata
solo con un sì esplicito.

## Il report

Due file nella cartella del report:

- `report.json` — tutto: per ogni caso i controlli, le evidenze intere (turni, risposta, passi
  del `CompletionLog` con parametri e durate, file di knowledge consultati, chunk, skill
  selezionate, intent, lingua, token; per un orchestratore i passi e, nei casi `via: chat`, le durate
  dentro i gruppi paralleli (`stepTimings`: ogni ramo, il gruppo intero, la sintesi che il motore fa
  girare dopo); per un processo istanza, eventi, compiti, case data), il sospetto.
- `report.md` — per leggere: riepilogo, tabella dei casi, «Dove guardare» raggruppato per
  componente, un capitolo per caso con domanda, risposta, risposta attesa, controlli, evidenze.

Il report si scrive nella cartella locale `<temporanea>/xrcopilotlab-bp/workspace/<TAG>/reports/<aaaammgg-hhmmss>/`,
fuori dal repository: contiene risposte e id del tenant.

Lo stesso report va anche **nell'archivio** del tenant (#1210): un documento d'indice nel
container `blueprints` (tipo `testReport`, partizione del tenant) con il riassunto per caso,
l'approvazione e il giudizio, e il `report.json` intero — con `report.md` accanto — nella cartella del
collaudo `blueprints/<tenant>/<blueprint>/reports/<aaaammgg-hhmmss>/` (fino al 06/10/2026 in
`test-reports/<reportId>/`: `files consolidate` lo sposta). È ciò che rende confrontabili un
collaudo dal terminale e uno dalla chat (`test reports --compare`). Se l'archivio non si scrive — un
ruolo mancante — la CLI lo dice e il report resta su disco.

Prima di uscire dalla macchina, su disco e nell'archivio, il report passa da
`BlueprintTestRedactor`: i valori che somigliano a una credenziale (`AccountKey=`, `sig=`, `Bearer …`,
un JWT, una password in una connection string) diventano `[redatto]`, con il nome lasciato al suo posto.

### Gli esiti

| Esito | Significa |
|---|---|
| `Passed` | tutti i controlli verificabili sono passati (la risposta in prosa resta da giudicare) |
| `Failed` | almeno un controllo non è passato: il tenant ha risposto, e la risposta non è quella attesa |
| `Error` | nessuna risposta valutabile: errore di trasporto, timeout, entità non trovata, orchestratore in HITL |
| `Skipped` | escluso da `--only` |

### Il sospetto

Per ogni caso non passato il report indica **da quale componente cominciare a guardare**, con
un grado di fiducia e la ragione ancorata alle evidenze:

| Componente | Segnalazione | Codice da guardare |
|---|---|---|
| `Manifest` — prompt, partizione della knowledge, attesa scritta male | nessuna: si corregge il file | il manifest |
| `KnowledgeGraph` | issue in `xrcopilotlab-webapp-dotnet`, label `kgraph` | `hevolusinnovation/xrcopilotlab-knowledge-graph` |
| `Skills` | issue in `xrcopilotlab-webapp-dotnet`, label `skills` | `hevolusinnovation/xrcopilotlab-agent-framework` |
| `Orchestration`, `Process`, `WebApp` | issue in `xrcopilotlab-webapp-dotnet`, label `blueprints` | questo repository |
| `Governance` — regola non pubblicata, attributo che il punto di controllo non manda, scheda incompleta | issue in `xrcopilotlab-webapp-dotnet` se è un difetto; di norma si corregge la regola | questo repository |
| `Environment` — rete, credenziali, tenant, lentezza | nessuna | — |

Le issue si aprono sempre nella webapp, dove l'AI Team pianifica il lavoro: la label dice il
componente, il corpo cita la libreria come «dove guardare».

La fiducia è `High` per un errore che nomina il componente, `Medium` per un comportamento letto
nel log, `Low` per un'inferenza da un'assenza. Un sospetto è un punto di partenza, non un
verdetto: la tabella evidenza → verifica è nella skill
(`.claude/skills/xrcopilotlab-blueprint-test/references/triage.md`).

## Codici dei rilievi (`BT0xx`)

| Codice | Rilievo | Severità |
|---|---|---|
| `BT001` | La suite non ha casi | errore |
| `BT002` | Un caso non ha la chiave | errore |
| `BT003` | Due casi condividono la chiave | errore |
| `BT004` | Un caso non indica l'entità (`target`) | errore |
| `BT005` | L'entità non esiste nel manifest | errore |
| `BT006` | Un caso su agente o orchestratore non ha `message` né `conversation` | errore |
| `BT007` | Un segnaposto `TODO` non è stato scritto | errore |
| `BT008` | Un'espressione regolare non è valida | errore |
| `BT010` | Nessuna attesa verificabile dalla CLI | avviso |
| `BT011` | Una skill attesa non è dichiarata dall'agente | avviso |
| `BT012` | Un file atteso non è nei profili dell'agente | avviso |
| `BT013` | Un'attività attesa non esiste nel processo | errore |
| `BT014` | Un campo obbligatorio del modulo di avvio manca nel `caseData` | errore |
| `BT015` | Il tag della suite non coincide con quello del manifest | avviso |
| `BT016` | Un passo atteso non esiste nell'orchestratore | avviso |
| `BT017` | Attese incompatibili (`skills` + `noSkills`, `used: false` + `files`) | errore |
| `BT018` | Un numero atteso non è leggibile (né `value` né un `text` interpretabile) | errore |
| `BT019` | Una risposta sbagliata da riconoscere non dice come riconoscerla (`contains`, `pattern` o `number`) | errore |
| `BT020` | Un caso `flow` senza passi, o un passo che non è esattamente uno fra `tool`, `waitInstance`, `complete`, `expect` | errore |
| `BT021` | Un passo `tool` cita un server MCP o un tool che il manifest non dichiara | errore |
| `BT022` | `via` non è `direct` né `chat`, o è dichiarato su un caso che non è un orchestratore | errore |
| `BT023` | `pausesAt` non nomina un passo `userQuestion` dell'orchestratore, è su un caso che non è un orchestratore, o è insieme a `via: chat` | errore |
| `BT024` | Attese di governance sul tipo di caso sbagliato (`expect.governance` fuori da agente o orchestratore; `rulesInForce`, `rulesNotInForce`, `models`, `rulebooks`, `systems`, `suspensionTest` fuori da `kind: governance`), decisione o operazione sconosciute, voce attesa vuota, `nothing: true` insieme a `decisions`, `governanceSwitch` diverso da `on`/`off` | errore |
| `BT025` | Una regola citata non è una `key` del manifest né una regola di un suo modello: si confronta con gli id del tenant così com'è scritta | avviso |
| `BT026` | Un «Deny» atteso su un'email o un webhook: in Osserva l'azione parte lo stesso, il caso va scritto verso caselle o sistemi di prova | avviso |
| `BT027` | `attachments` su un caso che non è un agente, oppure un allegato senza percorso | errore |

## Allegare un file a una chat

Un caso su **agente** può allegare file alla conversazione, come fa una persona dalla chat della webapp: una
scansione, un PDF, una fotografia, una registrazione.

```yaml
  - key: traduzione-scansione
    kind: agent
    target: translater
    attachments: [./allegati/certificato.pdf]     # relativi alla cartella della suite
    message: Traduci il documento allegato.
    timeoutSeconds: 300                            # comprende l'analisi del file
    expect:
      contains: ["Origine del testo: file allegato"]
```

Il collaudo carica i file come **file temporanei della conversazione**, aspetta che la piattaforma li abbia
analizzati (riconoscimento del testo, trascrizione dell'audio) e solo allora manda il primo messaggio, con
`tempFiles: true` su ogni turno. Il tempo di analisi conta nel tempo del caso: una scansione di poche pagine
chiede decine di secondi, un audio di qualche minuto di più. Nel report ogni allegato compare con peso, tempo
di analisi e numero di frammenti; se l'analisi non finisce entro il tempo del caso, il messaggio non parte e il
caso esce in errore dicendo quale file mancava.

- Vale solo per `kind: agent` (`BT027`): un orchestratore riceve i file dai suoi passi, un processo dai campi
  `type: file` delle attività (passo `complete` di un caso `flow`).
- **Una registrazione viene trascritta nella lingua chiesta dal caso** (quella dell'endpoint, salvo `language`
  sul caso: #1856), come dalla chat della webapp nella lingua della chat. Con un endpoint `xx` e nessun
  `language` non se ne dichiara nessuna, e la piattaforma indovina la lingua frase per frase: il testo che
  l'agente riceve lo dice in testa (#1842).
- Con l'identità (`login`) gli allegati viaggiano con la richiesta di collaudo, come quelli dei casi `flow`;
  dalla chat della webapp un caso con allegati esce in errore e dice di lanciarlo dal terminale.
- **Solo file di prova**: una scansione o una registrazione vera contiene dati personali che non si possono
  togliere. Si usano documenti di fantasia e voci sintetiche.

## Dalla chat della webapp

Nella chat dei blueprint (icona `terminal` nell'header, admin delle company con la licenza
`XRCopilotLab.Blueprint`) il Blueprint Buddy fa il lavoro della skill: scrive le domande dal
manifest, le fa rivedere e salvare, chiede di eseguirle, giudica le risposte, mostra i difetti e
chiede come procedere, prepara le domande di prova per il cliente. La webapp esegue solo dopo un
clic, con lo stesso codice della CLI (`BlueprintTestOperations`, `BlueprintTestRunner`).

| Comando della chat | Equivale a | Cosa succede |
|---|---|---|
| `tests` | `test reports --tag` | le suite e i report del tag, e la descrizione del blueprint per scrivere le domande. Sola lettura |
| blocco `xrcopilot-blueprint-tests` | `test validate` + `test push` | la suite si verifica contro il manifest pubblicato; «Salva le domande» la archivia |
| `test` | `test run` | il piano di collaudo — tenant, casi, quali avviano processi — e «Approva ed esegui» |
| `test-report` | `test reports --compare` | un report con il confronto con il precedente della stessa suite |
| blocco `xrcopilot-blueprint-judgement` | il `giudizio.md` della skill | il giudizio per caso, con la decisione della persona; «Salva il giudizio» lo registra sul report |

Le differenze dal terminale, e perché:

- **Il sì è un'impronta.** «Approva ed esegui» vale per il tenant, il testo della suite (SHA), i
  casi e il run mostrati (`BlueprintConfirmation.TestFingerprint`): se cambiano prima del clic, non
  gira nessun caso. Il report registra chi ha approvato e che cosa.
- **Un lease sul blueprint** per tutta la durata: un apply a metà collaudo cambierebbe gli agenti, e
  il report mescolerebbe due versioni senza dirlo.
- **Niente casi `kind: flow`** (`WEB005`): mandano messaggi veri, completano compiti per conto
  dell'utente di collaudo, caricano allegati da disco. Il piano li elenca con la riga da terminale.
- **Le domande non previste le risponde la persona**, come spiegato sopra per `via: chat`.
- **Nessuna issue.** Il sospetto della triage e quello del giudizio restano ipotesi finché la
  persona non sceglie «difetto confermato»; la decisione per caso — correggere l'attesa, rilanciare,
  difetto confermato, accettare — è sua e resta sul report.
- **Il report si salva dopo ogni caso**: un collaudo dura anche un'ora, e se la webapp si riavvia
  resta ciò che è già stato eseguito, con lo stato `interrupted`.
- **Capienza propria**: al più due collaudi per istanza, separati dagli apply.

Una suite scritta in locale si porta nell'archivio con `test push` (oppure ci arriva da sé al primo
`test run` su un tenant che non ce l'ha); da lì la leggono sia la chat sia chi la rilancia dal
terminale con `test run --from-archive`.

## Dove vive il codice

| Cosa | Dove |
|---|---|
| Modelli della suite, del report, del sospetto, dei documenti d'archivio e del giudizio | `XRCopilotLab.Core/Models/Blueprints/Testing/` |
| Parser, scheletro, validatore, valutatore, triage, report, filtro dei segreti, confronto, testi per l'agente — funzioni pure | `XRCopilotLab.BluePrints/Testing/` |
| Esecuzione sul tenant (chat, orchestratori, processi) e i passi di `test run` | `XRCopilotLab.BluePrints.Runtime/Testing/` |
| Archivio di suite e report | `XRCopilotLab.BluePrints.Runtime/Services/BlueprintStore.Testing.cs` |
| Il comando | `XRCopilotLab.BluePrints.Cli/Commands/TestCommand.cs` |
| La chat | `XRCopilotLab.Web/Services/Blueprints/BlueprintChatService.Testing.cs`, `BlueprintTestJob.cs`, `Components/SystemAgents/BlueprintTest*.razor` |
| Test | `tests/BluePrints/Test*Tests.cs`, `tests/Core/SystemAgents/BlueprintChatTestingEnvelopeTests.cs`, `tests/Web/BlueprintChatTestingTests.cs` |

Le suite dei blueprint stanno nell'archivio del tenant, non nel repository;
`docs/blueprints/esempi/test-agenda.tests.yml` è l'esempio minimo e completo del formato.
