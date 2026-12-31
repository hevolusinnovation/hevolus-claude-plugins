"""Allinea il plugin al repository sorgente di XRCopilotLab.

Le skill e i loro riferimenti vivono in xrcopilotlab-webapp-dotnet: qui ne serve una copia, perché
chi installa il plugin quel repository non ce l'ha. Copiarla a mano vorrebbe dire vederla divergere
alla prima modifica, quindi la copia si rifà con questo script e si committa.

Nel repository di prodotto le skill puntano a `docs/` e a `blueprints/`, che chi installa il plugin
non ha: i link si riscrivono sui file copiati, qui sotto.

    sync-from-source [percorso-del-repo-xrcopilotlab]
"""

import shutil
import sys
from pathlib import Path

from comune import RADICE, ferma, leggi_testo, prepara_console, scrivi_testo

DEST = RADICE / "plugins" / "blueprints" / "skills" / "xrcopilotlab-blueprint"
DEST_TEST = RADICE / "plugins" / "blueprints" / "skills" / "xrcopilotlab-blueprint-test"
DEST_GUIDE = RADICE / "plugins" / "blueprints" / "skills" / "xrcopilotlab-blueprint-guide"
DEST_DEMO = RADICE / "plugins" / "blueprints" / "skills" / "xrcopilotlab-blueprint-demo"
DEST_HOWTO = RADICE / "plugins" / "blueprints" / "skills" / "xrcopilotlab-blueprint-howto"
DEST_STORYBOARD = RADICE / "plugins" / "blueprints" / "skills" / "xrcopilotlab-blueprint-storyboard"
DEST_BPMFLOW = RADICE / "plugins" / "blueprints" / "skills" / "xrcopilotlab-blueprint-bpm-flow"
DEST_REPORT = RADICE / "plugins" / "blueprints" / "skills" / "xrcopilotlab-blueprints-report"
DEST_APP = RADICE / "plugins" / "blueprints" / "skills" / "xrcopilotlab-blueprint-app"
DEST_GOV = RADICE / "plugins" / "blueprints" / "skills" / "xrcopilotlab-blueprint-governance"

# Ogni riga: dove sta nel repository di prodotto → dove va nel plugin.
# Un riferimento nuovo in una skill va aggiunto QUI: se non compare, la copia nel plugin non esiste
# e la skill punta a un file che chi l'ha installata non ha.
COPIE = [
    # La skill di provisioning e i riferimenti che le appartengono.
    (".claude/skills/xrcopilotlab-blueprint/SKILL.md", DEST / "SKILL.md"),
    (".claude/skills/xrcopilotlab-blueprint/references/installazione.md", DEST / "references"),
    (".claude/skills/xrcopilotlab-blueprint/references/regole-del-grafo.md", DEST / "references"),
    (".claude/skills/xrcopilotlab-blueprint/references/intervista.md", DEST / "references"),
    (".claude/skills/xrcopilotlab-blueprint/references/mcp-builder.md", DEST / "references"),
    (".claude/skills/xrcopilotlab-blueprint/references/knowledge.md", DEST / "references"),
    (".claude/skills/xrcopilotlab-blueprint/references/modelli.md", DEST / "references"),
    # L'analisi del materiale del cliente e le fonti dati italiane: la skill le cita, devono viaggiare con lei.
    (".claude/skills/xrcopilotlab-blueprint/references/analisi-cliente.md", DEST / "references"),
    (".claude/skills/xrcopilotlab-blueprint/references/fonti-dati-italia.md", DEST / "references"),
    # La revisione indipendente prima del push, e le lezioni che chi scrive e chi rivede leggono.
    (".claude/skills/xrcopilotlab-blueprint/references/revisione.md", DEST / "references"),
    (".claude/skills/xrcopilotlab-blueprint/references/lezioni.md", DEST / "references"),
    # I riferimenti che nel repository stanno altrove e qui devono viaggiare con la skill.
    ("docs/blueprints/manifest-reference.md", DEST / "references"),
    ("docs/blueprints/cli-reference.md", DEST / "references"),
    ("docs/blueprints/microsoft365-setup.md", DEST / "references"),
    ("docs/blueprints/catalogo.md", DEST / "references"),
    ("src/XRCopilotLab/XRCopilotLab.BluePrints/Schema/blueprint.v1.schema.json", DEST / "references"),
    # Dal 06/10/2026 i blueprint non stanno più nel repository di prodotto (regola 8): l'esempio reale è
    # la copia congelata che usano i test, quello minimo e la sua suite sono gli esempi della documentazione.
    ("tests/BluePrints/Fixtures/manifests/studiopolis-agenda.yml", DEST / "references" / "esempio-agenda.yml"),
    ("docs/blueprints/esempi/test-agenda.yml", DEST / "references" / "esempio-minimo.yml"),
    # La skill di collaudo: collauda un blueprint applicato con `xrcopilotlab-bp test`.
    (".claude/skills/xrcopilotlab-blueprint-test/SKILL.md", DEST_TEST / "SKILL.md"),
    (".claude/skills/xrcopilotlab-blueprint-test/references/domande.md", DEST_TEST / "references"),
    (".claude/skills/xrcopilotlab-blueprint-test/references/giudizio.md", DEST_TEST / "references"),
    (".claude/skills/xrcopilotlab-blueprint-test/references/triage.md", DEST_TEST / "references"),
    (".claude/skills/xrcopilotlab-blueprint-test/references/segnalazione.md", DEST_TEST / "references"),
    (".claude/skills/xrcopilotlab-blueprint-test/references/consegna-dev.md", DEST_TEST / "references"),
    (".claude/skills/xrcopilotlab-blueprint-test/references/bpm.md", DEST_TEST / "references"),
    (".claude/skills/xrcopilotlab-blueprint-test/references/browser.md", DEST_TEST / "references"),
    (".claude/skills/xrcopilotlab-blueprint-test/references/guida-cliente.md", DEST_TEST / "references"),
    ("docs/blueprints/testing.md", DEST_TEST / "references"),
    ("docs/blueprints/esempi/test-agenda.tests.yml", DEST_TEST / "references" / "esempio-suite-agenda.tests.yml"),
    # La skill delle due guide — per il cliente a slide, tecnica per l'AI Specialist: legge manifest, suite, materiali e dossier, non esegue niente.
    (".claude/skills/xrcopilotlab-blueprint-guide/SKILL.md", DEST_GUIDE / "SKILL.md"),
    (".claude/skills/xrcopilotlab-blueprint-guide/references/linguaggio.md", DEST_GUIDE / "references"),
    (".claude/skills/xrcopilotlab-blueprint-guide/references/grafici.md", DEST_GUIDE / "references"),
    (".claude/skills/xrcopilotlab-blueprint-guide/references/pagina-web.md", DEST_GUIDE / "references"),
    (".claude/skills/xrcopilotlab-blueprint-guide/references/guida-tecnica.md", DEST_GUIDE / "references"),
    # Il brief per l'agenzia di marketing: scenari vendibili, anonimi, in lingua da sales. Legge, non esegue.
    (".claude/skills/xrcopilotlab-blueprint-demo/SKILL.md", DEST_DEMO / "SKILL.md"),
    (".claude/skills/xrcopilotlab-blueprint-demo/references/fonti.md", DEST_DEMO / "references"),
    (".claude/skills/xrcopilotlab-blueprint-demo/references/scenari.md", DEST_DEMO / "references"),
    (".claude/skills/xrcopilotlab-blueprint-demo/references/scenari-esistenti.md", DEST_DEMO / "references"),
    (".claude/skills/xrcopilotlab-blueprint-demo/references/linguaggio-sales.md", DEST_DEMO / "references"),
    (".claude/skills/xrcopilotlab-blueprint-demo/references/riservatezza.md", DEST_DEMO / "references"),
    (".claude/skills/xrcopilotlab-blueprint-demo/references/brief.md", DEST_DEMO / "references"),
    (".claude/skills/xrcopilotlab-blueprint-demo/references/brief-template.html", DEST_DEMO / "references"),
    # Lo storyboard di un video breve da un manifest: scene descritte, voce e audio guida. Legge, non esegue.
    (".claude/skills/xrcopilotlab-blueprint-storyboard/SKILL.md", DEST_STORYBOARD / "SKILL.md"),
    (".claude/skills/xrcopilotlab-blueprint-storyboard/references/base-piattaforma.md", DEST_STORYBOARD / "references"),
    (".claude/skills/xrcopilotlab-blueprint-storyboard/references/da-guida.md", DEST_STORYBOARD / "references"),
    (".claude/skills/xrcopilotlab-blueprint-storyboard/references/registrazione.md", DEST_STORYBOARD / "references"),
    (".claude/skills/xrcopilotlab-blueprint-storyboard/references/tavola.md", DEST_STORYBOARD / "references"),
    (".claude/skills/xrcopilotlab-blueprint-storyboard/references/narrazione.md", DEST_STORYBOARD / "references"),
    (".claude/skills/xrcopilotlab-blueprint-storyboard/references/descrizione.md", DEST_STORYBOARD / "references"),
    (".claude/skills/xrcopilotlab-blueprint-storyboard/references/storyboard-template.html", DEST_STORYBOARD / "references"),
    (".claude/skills/xrcopilotlab-blueprint-storyboard/references/video-narrato.md", DEST_STORYBOARD / "references"),
    (".claude/skills/xrcopilotlab-blueprint-storyboard/references/processo-in-funzione.md", DEST_STORYBOARD / "references"),
    (".claude/skills/xrcopilotlab-blueprint-storyboard/references/guida-video.md", DEST_STORYBOARD / "references"),
    (".claude/skills/xrcopilotlab-blueprint-storyboard/compose-video.py", DEST_STORYBOARD / "compose-video.py"),
    (".claude/skills/xrcopilotlab-blueprint-storyboard/voce-elevenlabs.py", DEST_STORYBOARD / "voce-elevenlabs.py"),
    # La mail delle novità fra due versioni del plugin: legge lo storico del catalogo, lascia una bozza. Non esegue.
    # L'app di App Builder su un blueprint applicato: mappa, archetipo, layout, brief per App Buddy. Non applica.
    (".claude/skills/xrcopilotlab-blueprint-app/SKILL.md", DEST_APP / "SKILL.md"),
    (".claude/skills/xrcopilotlab-blueprint-app/references/integrazioni.md", DEST_APP / "references"),
    (".claude/skills/xrcopilotlab-blueprint-app/references/archetipi.md", DEST_APP / "references"),
    (".claude/skills/xrcopilotlab-blueprint-app/references/layout.md", DEST_APP / "references"),
    (".claude/skills/xrcopilotlab-blueprint-app/references/brief.md", DEST_APP / "references"),
    (".claude/skills/xrcopilotlab-blueprint-app/references/collaudo.md", DEST_APP / "references"),
    # La governance di un blueprint (#1637): legge la superficie del manifest, propone la sezione, la scrive dopo un sì.
    (".claude/skills/xrcopilotlab-blueprint-governance/SKILL.md", DEST_GOV / "SKILL.md"),
    (".claude/skills/xrcopilotlab-blueprint-governance/references/proposta.md", DEST_GOV / "references"),
    (".claude/skills/xrcopilotlab-blueprint-governance/assets/superficie.py", DEST_GOV / "assets"),
    (".claude/skills/xrcopilotlab-blueprint-governance/assets/archivio.sh", DEST_GOV / "assets"),
    # I flussi di un manifest disegnati in stile BPMN, in un artifact: la pagina legge da sola il manifest incorporato.
    (".claude/skills/xrcopilotlab-blueprint-bpm-flow/SKILL.md", DEST_BPMFLOW / "SKILL.md"),
    (".claude/skills/xrcopilotlab-blueprint-bpm-flow/references/notazione.md", DEST_BPMFLOW / "references"),
    (".claude/skills/xrcopilotlab-blueprint-bpm-flow/assets/bpm-viewer.html", DEST_BPMFLOW / "assets"),
    (".claude/skills/xrcopilotlab-blueprint-bpm-flow/assets/estrai-blocchi.sh", DEST_BPMFLOW / "assets"),
    (".claude/skills/xrcopilotlab-blueprint-bpm-flow/assets/assembla.sh", DEST_BPMFLOW / "assets"),
    # La mappa isometrica, i grafici e le figure d'autore (#1386). Il kit viene dalla skill «anatomy» (MIT):
    # licenza e origine viaggiano con i file.
    (".claude/skills/xrcopilotlab-blueprint-bpm-flow/assets/mappa-isometrica.js", DEST_BPMFLOW / "assets"),
    (".claude/skills/xrcopilotlab-blueprint-bpm-flow/assets/grafici.js", DEST_BPMFLOW / "assets"),
    # Il lettore «Segui una pratica», i casi tipici e il video muto (#1386).
    (".claude/skills/xrcopilotlab-blueprint-bpm-flow/assets/player.js", DEST_BPMFLOW / "assets"),
    (".claude/skills/xrcopilotlab-blueprint-bpm-flow/assets/percorsi.js", DEST_BPMFLOW / "assets"),
    (".claude/skills/xrcopilotlab-blueprint-bpm-flow/assets/video.js", DEST_BPMFLOW / "assets"),
    (".claude/skills/xrcopilotlab-blueprint-bpm-flow/assets/scena.js", DEST_BPMFLOW / "assets"),
    (".claude/skills/xrcopilotlab-blueprint-bpm-flow/references/figure-d-autore.md", DEST_BPMFLOW / "references"),
    (".claude/skills/xrcopilotlab-blueprint-bpm-flow/assets/iso/iso-kit.mjs", DEST_BPMFLOW / "assets" / "iso"),
    (".claude/skills/xrcopilotlab-blueprint-bpm-flow/assets/iso/iso.css", DEST_BPMFLOW / "assets" / "iso"),
    (".claude/skills/xrcopilotlab-blueprint-bpm-flow/assets/iso/iso-bpm.css", DEST_BPMFLOW / "assets" / "iso"),
    (".claude/skills/xrcopilotlab-blueprint-bpm-flow/assets/iso/inline-kit.sh", DEST_BPMFLOW / "assets" / "iso"),
    (".claude/skills/xrcopilotlab-blueprint-bpm-flow/assets/iso/ORIGINE.md", DEST_BPMFLOW / "assets" / "iso"),
    (".claude/skills/xrcopilotlab-blueprint-bpm-flow/assets/iso/LICENSE-anatomy-MIT.txt", DEST_BPMFLOW / "assets" / "iso"),
    (".claude/skills/xrcopilotlab-blueprint-bpm-flow/assets/iso/esempi/presa-in-carico.mjs", DEST_BPMFLOW / "assets" / "iso" / "esempi"),
    # Il manuale del catalogo dei blueprint: legge il catalogo, racconta i modelli, pubblica un artifact con il PDF. Non installa, non applica.
    (".claude/skills/xrcopilotlab-blueprints-report/SKILL.md", DEST_REPORT / "SKILL.md"),
    (".claude/skills/xrcopilotlab-blueprints-report/references/schema.md", DEST_REPORT / "references"),
    (".claude/skills/xrcopilotlab-blueprints-report/assets/report-viewer.html", DEST_REPORT / "assets"),
    (".claude/skills/xrcopilotlab-blueprints-report/assets/assembla.sh", DEST_REPORT / "assets"),
    # La guida d'uso del percorso intero, dall'installazione alla demo: pubblica un artifact, non esegue.
    (".claude/skills/xrcopilotlab-blueprint-howto/SKILL.md", DEST_HOWTO / "SKILL.md"),
    (".claude/skills/xrcopilotlab-blueprint-howto/references/percorso.html", DEST_HOWTO / "references"),
]

# I link da riscrivere sui file copiati: file → [(prima, dopo), …].
RISCRITTURE = {
    DEST / "SKILL.md": [
        # La guida del rilascio verso il cloud del cliente (#1971) non viaggia con il plugin: i comandi sono nel
        # riferimento della CLI.
        (
            "Documentazione: [`docs/blueprints/export/README.md`](../../../docs/blueprints/export/README.md).",
            "Comandi e opzioni: [`references/cli-reference.md`](references/cli-reference.md), § `release`.",
        ),
        (
            "[`docs/blueprints/manifest-reference.md`](../../../docs/blueprints/manifest-reference.md)",
            "[`references/manifest-reference.md`](references/manifest-reference.md)",
        ),
        (
            "[`docs/blueprints/cli-reference.md`](../../../docs/blueprints/cli-reference.md)",
            "[`references/cli-reference.md`](references/cli-reference.md)",
        ),
        # La stessa destinazione compare anche con altre etichette: si riscrive il solo indirizzo.
        (
            "](../../../docs/blueprints/cli-reference.md)",
            "](references/cli-reference.md)",
        ),
        (
            "](../../../docs/blueprints/manifest-reference.md#",
            "](references/manifest-reference.md#",
        ),
        # La regola del catalogo sta nelle regole del repository di prodotto: nel plugin la guida del catalogo.
        (
            "(regola 10 di\n[`blueprints.md`](../../rules/blueprints.md), #1595)",
            "([`references/catalogo.md`](references/catalogo.md#una-versione-sola-per-modello-1595),\n#1595)",
        ),
        # SKILLS.md è il catalogo delle capacità nel repository di prodotto: non viaggia, si cita senza link.
        (
            "[`SKILLS.md`](../../../SKILLS.md)",
            "`SKILLS.md` (il catalogo delle capacità, nel repository di prodotto)",
        ),
        # copertura.md rimanda a file del prodotto che il plugin non ha: non viaggia, si cita senza link.
        (
            "[`copertura.md`](../../../docs/blueprints/copertura.md)",
            "`copertura.md` (il registro di copertura, nel repository di prodotto)",
        ),
        (
            "| Guida d'insieme | [`BLUEPRINTS.md`](../../../BLUEPRINTS.md) |",
            "| Manuale d'uso del plugin | [`../../docs/manuale.md`](../../docs/manuale.md) |",
        ),
        (
            "Lo schema autorevole è `src/XRCopilotLab/XRCopilotLab.BluePrints/Schema/blueprint.v1.schema.json`.\n"
            "Un esempio completo e commentato è in `docs/blueprints/esempi/test-agenda.yml`.",
            "Lo schema è in [`references/blueprint.v1.schema.json`](references/blueprint.v1.schema.json).\n"
            "Due esempi commentati: [`references/esempio-agenda.yml`](references/esempio-agenda.yml) (scenario reale)\n"
            "e [`references/esempio-minimo.yml`](references/esempio-minimo.yml) (il giro più corto).",
        ),
    ],
    DEST / "references" / "cli-reference.md": [
        (
            "[`README.md`](README.md)",
            "[`manuale.md`](../../../docs/manuale.md)",
        ),
        (
            "[`primi-passi.md`](primi-passi.md)",
            "[`manuale.md`](../../../docs/manuale.md)",
        ),
        (
            "[`testing.md`](testing.md)",
            "[`testing.md`](../../xrcopilotlab-blueprint-test/references/testing.md)",
        ),
    ],
    DEST / "references" / "manifest-reference.md": [
        (
            "[`XRCopilotLab.BluePrints/Schema/blueprint.v1.schema.json`]"
            "(../../src/XRCopilotLab/XRCopilotLab.BluePrints/Schema/blueprint.v1.schema.json)",
            "[`blueprint.v1.schema.json`](blueprint.v1.schema.json)",
        ),
        (
            "[`docs/blueprints/esempi/test-agenda.yml`](../../docs/blueprints/esempi/test-agenda.yml)",
            "[`esempio-minimo.yml`](esempio-minimo.yml)",
        ),
    ],
    DEST / "references" / "mcp-builder.md": [
        (
            "[`docs/blueprints/microsoft365-setup.md`](../../../../docs/blueprints/microsoft365-setup.md)",
            "[`references/microsoft365-setup.md`](microsoft365-setup.md)",
        ),
    ],
    DEST_STORYBOARD / "references" / "base-piattaforma.md": [
        (
            "[`docs/blueprints/manifest-reference.md`](../../../../docs/blueprints/manifest-reference.md)",
            "[`manifest-reference.md`](../../xrcopilotlab-blueprint/references/manifest-reference.md)",
        ),
    ],
    DEST_STORYBOARD / "references" / "guida-video.md": [
        (
            "(../../../../docs/blueprints/manifest-reference.md)",
            "(../../xrcopilotlab-blueprint/references/manifest-reference.md)",
        ),
    ],
    DEST_TEST / "SKILL.md": [
        # La skill del marketplace è del team e non viaggia con il plugin: si cita senza link.
        # Dal 11/2026 la sorgente la cita con il link al repository del marketplace, che è privato: chi installa il
        # plugin non lo apre, quindi resta la citazione senza link.
        (
            "[`xrcopilotlab-blueprint-marketplace`](https://github.com/hevolusinnovation/hevolus-blueprint-marketplace/blob/main/.claude/skills/xrcopilotlab-blueprint-marketplace/SKILL.md)",
            "`xrcopilotlab-blueprint-marketplace` (del team: chiedila a chi cura il marketplace)",
        ),
        (
            "[`docs/blueprints/testing.md`](../../../docs/blueprints/testing.md)",
            "[`references/testing.md`](references/testing.md)",
        ),
        # La stessa destinazione compare anche con altre etichette: si riscrive il solo indirizzo.
        (
            "](../../../docs/blueprints/testing.md)",
            "](references/testing.md)",
        ),
    ],
    DEST_TEST / "references" / "testing.md": [
        (
            "[`.claude/skills/xrcopilotlab-blueprint-test/references/triage.md`]"
            "(../../.claude/skills/xrcopilotlab-blueprint-test/references/triage.md)",
            "[`triage.md`](triage.md)",
        ),
    ],
}


def sincronizza(src_root):
    copiati = set()
    for origine, destinazione in COPIE:
        sorgente = src_root / origine
        if not sorgente.is_file():
            ferma(f"Non trovo {sorgente}: la sorgente si è spostata, o lo script è indietro")
        if destinazione.suffix:
            finale = destinazione
        else:
            finale = destinazione / sorgente.name
        finale.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(sorgente, finale)
        copiati.add(finale.resolve())
    return copiati


def riscrivi_link():
    for percorso, sostituzioni in RISCRITTURE.items():
        testo = leggi_testo(percorso)
        mancate = []
        for prima, dopo in sostituzioni:
            if prima not in testo:
                # Non è un dettaglio: un link non riscritto punta, nel plugin, a un file che non c'è.
                mancate.append(prima.splitlines()[0])
                continue
            testo = testo.replace(prima, dopo)
        scrivi_testo(percorso, testo)
        nome = percorso.relative_to(RADICE)
        if mancate:
            print(f"  ATTENZIONE {nome}: non ho trovato cosa riscrivere — " + " · ".join(mancate))
            print("             il testo nella sorgente è cambiato: aggiorna le RISCRITTURE in tools/sync_from_source.py")
        else:
            print(f"  percorsi riscritti in {nome}")


def cerca_orfani(copiati):
    """I file che stanno nel plugin ma nessuno sincronizza.

    Sono quelli copiati a mano una volta: restano fermi per sempre, e nessuno se ne accorge finché
    la skill non cita qualcosa che nella sorgente è cambiato mesi prima.
    """
    orfani = []
    for dest in (DEST, DEST_TEST, DEST_GUIDE, DEST_DEMO, DEST_STORYBOARD, DEST_BPMFLOW, DEST_REPORT, DEST_APP, DEST_GOV):
        for p in sorted(dest.rglob("*")):
            if p.is_file() and p.name != ".DS_Store" and p.resolve() not in copiati:
                orfani.append(p.relative_to(RADICE))
    if orfani:
        print()
        print("File nel plugin che nessuno sincronizza — aggiungili a COPIE o cancellali:")
        for p in orfani:
            print(f"  - {p}")
    return orfani


def main(argv):
    prepara_console()
    src_root = Path(argv[0] if argv else RADICE.parent / "xrcopilotlab-webapp-dotnet")

    if not (src_root / "CLAUDE.md").is_file():
        print(f"Non trovo il repository XRCopilotLab in '{src_root}'.", file=sys.stderr)
        ferma("Passalo come argomento: sync-from-source /percorso/di/xrcopilotlab-webapp-dotnet")

    copiati = sincronizza(src_root)
    riscrivi_link()
    orfani = cerca_orfani(copiati)

    print()
    print(f"Allineato da: {src_root}")
    return 1 if orfani else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
