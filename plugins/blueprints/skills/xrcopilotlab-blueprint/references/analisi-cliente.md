# Dall'analisi presso il cliente al manifest, partendo dal catalogo

Questa è la strada quando l'utente porta **materiale grezzo del cliente**: la trascrizione o il riepilogo di
un incontro, un'intervista, un file Excel o Word, un PDF, uno screenshot di una richiesta, una proposta di
progetto. Sostituisce la vecchia skill `xrcopilotlab-assessment`: non si produce più un dossier Word da
passare a mano, si arriva al manifest. Un dossier già scritto con quella skill resta una fonte valida e si
legge come qualunque altro materiale.

L'idea di fondo: **non si parte mai da un foglio bianco**. Prima si cerca nel catalogo di produzione il blueprint più vicino,
lo si legge per intero e lo si usa come esempio di partenza. La struttura, il modo di scrivere i system
message, i moduli e i bivi sono già collaudati: copiarne la forma rende il nuovo manifest più preciso e lo
fa passare prima dal validatore.

## 1. Leggere il materiale, tutto

- PDF: estrarre il testo (`pdftotext -layout`); Word: `pandoc`; Excel: tutti i fogli, **anche quelli nascosti**,
  con intestazioni e valori ammessi (spesso il foglio è il vero requisito: i campi, le dipendenze, chi fornisce
  il dato); immagini e screenshot: guardarli.
- **Dati personali**: un file del cliente può contenere nominativi, email, telefoni del suo personale (fogli di
  censimento, rubriche). Non finiscono né nel manifest né nella knowledge: se il file serve come documento
  di riferimento, se ne carica una **copia ripulita** (solo i fogli e le colonne che servono) e lo si dice
  all'utente.
- Distinguere ciò che il cliente **ha detto** da ciò che è un **esempio** dell'incontro: tempi, volumi e SLA
  citati «per esempio» non sono requisiti.

## 2. Ricostruire il problema, non il testo

Per ogni scenario: che cosa arriva (l'evento che fa partire il lavoro), che cosa si ottiene alla fine, chi
fa che cosa oggi, dove una persona deve decidere, dove l'IA serve davvero (leggere, interpretare,
proporre) e dove basta una regola. Il «90% delle automazioni è tradizionale» vale anche qui: un controllo
di completezza su campi strutturati non è un agente.

Poi i **punti in sospeso**: tutto ciò che il materiale non chiarisce e che non si risolve tecnicamente da
soli — una fonte dati non definita, un campo di cui non si sa dove sta, un comportamento descritto in modo
ambiguo, un accesso non ancora disponibile, una decisione che spetta al cliente. Non si colmano con
ipotesi: si raccolgono come domande precise da fare al cliente. Se per scrivere il manifest serve
un'assunzione, la si dichiara come tale nella `description` dell'elemento e all'utente.

## 3. Il catalogo prima di tutto — solo quello di produzione

Cercare il blueprint più vicino **per problema**, non per settore: l'onboarding di un asset manager
assomiglia all'onboarding KYC di una banca più che a un altro blueprint «assicurativo».

**Si copia o si adatta solo da un modello del catalogo di produzione.** Vuol dire: un modello che
`xrcopilotlab-bp catalog list --env prod` elenca, che sul Marketplace ha stato **`in-produzione`**. Non si parte
da blueprint `su-misura` (sono di un cliente), `use-case`, `in-costruzione`, `idea` o `promossa`, né da un
manifest di staging o di un altro tenant: non sono collaudati come modello, e copiarli porta nel nuovo
blueprint difetti o dati di un altro cliente. Si possono leggere per capire un dominio, mai come base.
Se nel catalogo di produzione non c'è niente di vicino, la strada è «creare».

- Con il connettore **Hevolus Blueprint Marketplace** (se è disponibile nella sessione):
  `list_blueprints` con `status: in-produzione` per i candidati ammessi, `search_marketplace` con parole chiave
  in italiano sul problema (scartando dai risultati ciò che non è `in-produzione`), poi `get_blueprint` sui candidati, e
  `get_blueprint_flows` con `part: structure` sul più vicino — dà ruoli, agenti, attività, gateway e moduli
  del processo, cioè la forma da copiare. `get_blueprint_usage` dice requisiti e limiti; lo stato della
  scheda (`in-produzione`, `use-case`…) dice quanto è collaudato.
- Con la CLI, sempre disponibile, ed è la prova che il modello è davvero nel catalogo di produzione:
  `xrcopilotlab-bp catalog list --env prod` per i modelli pubblicati e
  `xrcopilotlab-bp catalog pull <modello> --env prod --out <file>` per avere **il manifest vero** del modello
  (è l'esempio migliore: è YAML che il validatore ha già accettato). Va fatto il `login --env prod` prima.

Le schede del Marketplace e i manifest dei modelli si leggono, non si copiano nei documenti per il cliente:
blueprint su misura, nomi di altri clienti e uso in produzione sono materiale interno.

## 4. Decidere: riusare, adattare o creare

Si propone all'utente **una** di tre strade, con il perché:

1. **Riusare** — un modello del catalogo di produzione copre lo scenario così com'è: si installa dal catalogo
   (§ 6-quinquies della skill) e si personalizza con ruoli, membri e knowledge del cliente. Nessun manifest
   nuovo da scrivere.
2. **Adattare** — un modello copre la forma ma non il dominio (è il caso più frequente): si parte dal suo
   manifest (`catalog pull`) o dalla sua struttura (`get_blueprint_flows`), si tengono lo schema del
   processo, il modo di scrivere i system message e le regole di governo (chi decide, cosa l'agente non fa),
   e si riscrivono dominio, moduli, ruoli e knowledge. Nel commento in testa al manifest si scrive da quale
   modello si parte.
3. **Creare** — niente nel catalogo è vicino: si scrive da zero seguendo l'intervista
   ([`intervista.md`](intervista.md)), ma si prende comunque come esempio di stile il modello più simile per
   tipo di lavoro (un processo con revisione umana, una chat su documenti…).

Se lo scenario è **ricorrente** — lo stesso problema tornerà su altri clienti — dirlo: è un candidato a
diventare un modello del catalogo (con il connettore, `propose_blueprint` dopo un sì dell'utente). Uno
scenario di un solo cliente va in produzione da sé, senza proposta.

## 5. Dove una persona decide: il modello decisionale della «Sala decisioni»

Quasi ogni processo di un cliente ha un punto in cui una persona decide: approvare o respingere, procedere
o fermarsi, quale opzione scegliere, una revisione a quattro occhi. Lì il blueprint migliora molto se si
prende la forma del modello **DECISIONMAKING** («Sala decisioni», `decision-making` nel catalogo di
produzione): invece di un modulo con «approva / respingi», la persona riceve un caso già istruito, verificato
da più punti di vista e con una raccomandazione motivata. Leggerne il processo e l'orchestratore più vicini
al caso (con il connettore, `get_blueprint_flows` con `part: structure` e il nome del flusso, per esempio
«Go/No-go di una gara»; con la CLI, `catalog pull decision-making --env prod`) e copiarne la forma:

1. **Istruttoria.** Un agente istruttore mette in ordine il caso in un **fascicolo**: la domanda da
   decidere, le opzioni, i fatti, i vincoli e che cosa manca. Nell'orchestratore produce un output
   strutturato (`fascicolo`, `completo` si/no, `mancano`); uno `switch` su `completo` porta a una
   `userQuestion` che chiede alla persona i dati essenziali mancanti (con «procedi» per andare avanti
   trattandoli come «da verificare») e l'istruttore aggiorna il fascicolo. Nel processo BPM è un passo
   `Automated` con `outputVariable: fascicolo`.
2. **Criteri bloccanti prima di tutto.** Se il dominio ha requisiti senza i quali non si procede (un
   requisito obbligatorio di una gara, un KYC scaduto), un controllo dedicato li verifica e, se uno manca
   con certezza, il caso si chiude subito e lo dice: la sala non serve.
3. **Verifiche di più uffici, senza vedersi.** Tre agenti, uno per ambito (nelle gare: commerciale,
   tecnico, amministrazione e conformità), danno ciascuno un parere sul fascicolo. Nell'orchestratore sono
   un `parallelGroup` con un `agentOutputs` per parere; **nel processo BPM vanno in sequenza** (passi
   `Automated`, ognuno con il suo `outputVariable`), perché il motore non ricongiunge i rami paralleli.
   I pareri sono prove da pesare, non decisioni.
4. **La raccomandazione.** Il decisore, con la skill di piattaforma «Sala decisioni», usa una **scheda
   della decisione** (`skillMetadata.payload`): domanda, forma (es. sì/no/a condizioni), opzioni con il loro
   significato, criteri bloccanti (`knockouts`) con l'opzione che ne segue, criteri con i pesi, il pannello
   di ruoli che valutano alla cieca, la soglia, la classe di rischio e come si registra l'esito. Scrive un
   dossier: raccomandazione, **quanto è sicura**, le obiezioni migliori (un contraddittore attacca l'opzione
   in vantaggio), la prova decisiva, le cose da verificare e i casi simili che ricorda. La scheda si scrive
   **con chi decide** al cliente (circa un'ora per tipo di decisione): criteri e pesi sono i suoi, non
   inventati.
5. **Decide la persona, e scrive perché.** Nel processo è un passo `AiAssisted` con il ruolo di chi
   decide: il modulo mostra la raccomandazione (`context: true`), chiede la scelta fra le opzioni della
   scheda (`select`) e la **motivazione obbligatoria** in due righe. Può scegliere diversamente dalla
   raccomandazione: è normale. In chat c'è anche «Non decido ora», che non registra niente.
6. **Memoria della decisione.** Un passo registra scelta e motivo accanto alla raccomandazione (nella
   sala, `RecordChoice` con il `decision_id`); quando l'esito si saprà, si dice al decisore in chat. È ciò
   che rende misurabili la coerenza fra persone e la qualità delle decisioni nel tempo.
7. **La bozza dell'atto.** Dopo la scelta un agente redattore prepara la bozza del documento che la
   esegue (la delibera, la lettera, il piano di lavoro); un passo `AiAssisted` la fa correggere alla
   persona e chiede chi la firma o la invia. Un bivio esclusivo sulla scelta manda alla fine le opzioni che
   chiudono il caso.

Che cosa serve e che cosa non fa, da dire all'utente quando si propone: la skill di piattaforma «Sala
decisioni» deve essere rilasciata nell'ambiente; un ruolo con persone per ogni tipo di decisione; la
scheda scritta con chi decide. La sala **non decide**, non firma e non invia gli atti, non verifica da sola
le norme in vigore (le segnala come da verificare) e non si usa per decisioni su consumatori, salute o vita
(credito solo a imprese, sinistri solo su beni); nella selezione del personale ignora i dati personali.
Non serve dove la decisione è già scritta in una regola: lì basta un gateway.

Esempio, dal blueprint di Generali: la revisione a quattro occhi della product card diventa un caso
istruito (fascicolo con i campi mancanti e le incoerenze), verificato da Client Facing, Investimenti e
Operations, con un criterio bloccante (KYC del cliente non completo) e una raccomandazione «approvare,
approvare a condizioni, rimandare» che il revisore conferma o cambia, scrivendo il perché.

## 6. Prima di disegnare: ciò che la piattaforma fa già

- **Un agente che risponde su documenti** è un agente con un **profilo di knowledge**, senza server MCP:
  i documenti si caricano nel topic (vedi [`knowledge.md`](knowledge.md)). Non si propone mai un «MCP
  file-server». La sincronizzazione automatica da una cartella o un CMS del cliente è un'aggiunta opzionale,
  fuori dal perimetro di partenza.
- Widget di embed, dashboard dei KPI, versionamento dei processi, notifiche, audit, scadenze con alert agli
  owner: sono della piattaforma, non agenti da costruire.
- Un **gestionale da simulare** per la demo (anagrafiche, pratiche, documenti finti del cliente) si fa con
  il gestionale demo dei dati sintetici e un server MCP `builder` sulla sua REST, con la chiave dell'azienda.

## 7. Le fonti dati: fattibilità prima di promettere

Per ogni sistema esterno che un agente dovrebbe leggere o scrivere: domande al cliente, verifica tecnica
(endpoint, autenticazione, permessi, limiti), una prova reale (una lettura di un'entità nota; una
scrittura solo in sandbox) e l'esito:

- **GO** — fattibile e verificabile ora: entra nel manifest come `connections` + `mcpServers`
  ([`mcp-builder.md`](mcp-builder.md));
- **CONDIZIONALE** — fattibile con un vincolo o un fallback, da dichiarare;
- **NO-GO** — non fattibile con l'accesso di oggi: non entra nel manifest; si dice il fallback (un modulo
  da compilare, un documento caricato, il gestionale demo).

Il discrimine principale è l'autenticazione: macchina-macchina (API key, OAuth client credentials) va bene
per un server MCP; un accesso interattivo (SPID, CIE, login di una persona) no, salvo OAuth delegato della
persona stessa. Per le fonti italiane ricorrenti c'è [`fonti-dati-italia.md`](fonti-dati-italia.md).

## 8. Che cosa si consegna

- il **manifest** in `blueprints/<tag-minuscolo>-<slug>.yml`, con in testa da quale modello si parte, le
  fonti lette e ciò che resta fuori dalla versione;
- all'utente, in chat: la strada scelta (riusare, adattare, creare), da quale modello del catalogo di
  produzione si parte e perché, dove si è applicato il modello decisionale, il disegno del processo, i
  **punti in sospeso** come domande da fare al cliente, e l'esito delle fonti dati;
- il resto è il percorso normale della skill: validare, piano, sì dell'utente, apply, collaudo con
  `xrcopilotlab-blueprint-test`.

Due regole di linguaggio per tutto ciò che può arrivare al cliente: niente prezzi né affermazioni
commerciali (un componente fuori perimetro si chiama «opzionale», con effort e prerequisiti, e la
valutazione economica resta a chi cura l'offerta), e niente nomi di tecnologie interne della piattaforma:
per il cliente esistono agenti, processi, la chat e, dove serve, le connessioni alle sue fonti.
