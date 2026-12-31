# Lezioni: gli errori che un manifest può ripetere

Lo legge chi **scrive** un manifest, chi lo **rivede** ([`revisione.md`](revisione.md)) e chi **giudica**
un collaudo. Contiene ciò che non si ricava dallo schema né dal validatore. Si tiene corto: una riga per
lezione, e si toglie ciò che il validatore ha imparato a segnalare da sé.

Una riga nuova entra quando un rilievo confermato in revisione, o un fallimento di collaudo attribuito al
manifest, è un errore che può tornare in un altro blueprint. Non entra un difetto di una libreria (quello
è una segnalazione) né un requisito di un cliente.

## Regole che contano qui

- Un agente che risponde da documenti dice nel `systemMessage` che cosa scrivere quando il dato manca
  («non indicato») e che non deve dedurlo né stimarlo. Senza, un numero preciso, plausibile e sbagliato
  è la risposta più probabile.
- Un agente la cui risposta è letta da un passo successivo (un gateway, un altro agente, un modulo) ne
  fissa il formato nel prompt. Il passo successivo confronta ciò che riceve, non ciò che si intendeva.
- La condizione di un gateway si scrive sul **tipo** che il passo precedente produce davvero: un numero
  non è la stringa che lo contiene.
- Un agent task schedulato ha una quota giornaliera (100 al giorno di default): oltre, salta i giri
  senza errore. Un cron fitto vuole `executionPolicy.maxDailyExecutions`.
- I passi automatici che scrivono fuori (calendario, posta) stanno dopo il passo umano che li autorizza.
- Il compito di una persona mostra **solo i campi del suo modulo**: ciò che deve vedere per decidere (il
  testo d'origine, il mittente, gli estremi confermati al passo prima) va dichiarato con `context: true`.
- Un segnaposto `{{variabile}}` che al primo giro non ha valore **resta scritto così** nel messaggio
  all'agente: un prompt che cita le note di un rifacimento dice di ignorarle quando non sono valorizzate.
- `required: true` su un campo `bool` non impone il sì (vero e falso sono entrambi valori): se il sì è
  una condizione per andare avanti, serve un gateway.
- Un ramo «da rifare» che torna a un agente gli porta ciò che la persona ha chiesto di correggere,
  altrimenti rifà lo stesso lavoro con lo stesso ingresso.

## Eccezioni accettate: non riportare

<!-- Una riga per eccezione, con il perché. Esempio:
- `testData` con indirizzi `@esempio.invalid` in un manifest di staging: sono dichiarati e non arrivano a nessuno. -->

## Errori già fatti

Una riga per lezione: che cosa è andato storto, come si riconosce leggendo il manifest, e da dove viene
(tag e versione, o il numero della issue).

- Il nome di un'entità, prefisso compreso, deve stare nella colonna che lo riceve: un server MCP di 54
  caratteri è stato creato e poi non pubblicato, e l'apply si è fermato a metà. Oggi lo segnala il
  validatore; contare comunque i nomi lunghi dopo aver cambiato `naming.prefix`. (FINBANK v17, 21/10/2026)
- Una skill ritirata resta nei manifest vecchi: prima di ripartire da un modello del catalogo,
  controllare le `skills` di ogni agente contro `SKILLS.md`. (FINBANK v2, #1595)
- Un passo di ricerca senza un tetto di ricerche e pagine dura minuti: nel prompt va scritto il limite.
  (LEGAL, 22/10/2026)
