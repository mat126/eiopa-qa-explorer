# EIOPA Q&A Explorer

## Documento programmatico di progetto

| Informazione | Valore |
|---|---|
| Versione | 0.3 |
| Data | 21/12/2026 |
| Autore | Matteo Morella |
| Stato | Blocco 2 in corso: strumenti di validazione e annotazione dev (release 0.1.1) |
| File | PROJECT_CONTEXT.md |

### Modifiche rispetto alla versione 0.2

- Blocco 1 completato: pipeline, interfaccia web e test (sezione 22).
- Verificate le condizioni di riutilizzo EIOPA (sezione 23).
- Aggiunta la mappatura degli articoli del Regolamento 2015/35 e della Direttiva 2009/138 e la gerarchia SCR → sotto-moduli (sezione 8).
- Aggiornati i numeri sullo stato "respinta" dopo la normalizzazione dei testi (sezione 4.4).
- Gli output elaborati non sono versionati: lo snapshot precedente si ricostruisce dal file grezzo (sezione 13).
- Aggiornata la tabella delle decisioni (sezione 21).

### Modifiche rispetto alla versione 0.1

- Aggiunte le evidenze dell'analisi del file `eiopa-qa.xlsx` (sezione 4.4).
- Il Question ID non è univoco: introdotta una chiave di record composta (sezioni 9.1 e 11.3).
- Lo stato "respinta" viene ricavato dal testo della risposta (sezioni 4.3 e 9.1).
- Segnalate come non affidabili le date di risposta della migrazione 2019 (sezione 7.5).
- Aggiunta l'applicabilità della normativa richiamata (sezioni 7.5 e 16).
- Classificazione riordinata: prima la mappatura dei topic ufficiali e dei template, poi i dizionari (sezione 8).
- Il pilastro diventa un attributo derivato dal macroargomento (sezione 7.2).
- Dataset pilota diviso tra estrazione e classificazione (sezione 14.1).
- SQLite rinviato: snapshot dei file grezzi più Parquet/JSON (sezione 13).
- Roadmap a versioni sostituita da blocchi di lavoro; l'MVP diventa la prima release (sezioni 18 e 19).
- Corretta la tabella dei filtri (sezione 10.3).
- Aggiunte le sezioni sullo stato attuale e sui punti da verificare (sezioni 22 e 23).

---

## 1. Descrizione del progetto

EIOPA Q&A Explorer è un progetto finalizzato all'acquisizione, alla
catalogazione, alla consultazione e al monitoraggio delle Questions &
Answers pubblicate da EIOPA, con particolare riferimento al framework
normativo Solvency II.

Il progetto nasce dalla necessità di rendere facilmente accessibile
un patrimonio informativo particolarmente ampio, la cui consultazione
manuale risulta onerosa.

L'obiettivo è sviluppare uno strumento che permetta di individuare
rapidamente i chiarimenti rilevanti per specifici argomenti normativi,
template di reporting, articoli, celle e riferimenti regolamentari.

Il progetto sarà sviluppato come applicazione autonoma e complementare
al progetto RAG QRT esistente. Il collegamento più promettente tra i due
è la chiave template + codice cella: data una cella di un QRT, mostrare
insieme l'istruzione LOG (RAG QRT) e le Q&A che la riguardano
(EIOPA Q&A Explorer).

---

## 2. Principi progettuali

Lo sviluppo dovrà rispettare i seguenti principi:

- Indipendenza dal progetto RAG QRT attuale.
- Utilizzo esclusivo di documentazione pubblica nella fase iniziale.
- Conservazione integrale delle fonti originali.
- Catalogazione automatica e riproducibile.
- Separazione tra informazioni ufficiali e informazioni derivate.
- Consultazione semplice e immediata attraverso un'interfaccia web.
- Aggiornamento incrementale del patrimonio informativo.
- Tracciabilità delle modifiche.
- Modularità del codice.
- Riduzione delle dipendenze da servizi esterni.
- Compatibilità con una futura integrazione nella RAG: i codici di
  template e cella seguono lo stesso formato del modulo `qrt_rag.codes`,
  pur senza dipendere dal suo codice.
- Classificazioni incerte segnalate, mai forzate.
- Rispetto delle direttive aziendali in materia di sicurezza
  informatica, trattamento dei dati e utilizzo dell'intelligenza
  artificiale.

---

## 3. Obiettivi

### 3.1 Obiettivi primari

1. Acquisire l'intero archivio ufficiale delle Q&A EIOPA.
2. Normalizzare e strutturare le informazioni disponibili.
3. Catalogare automaticamente le Q&A secondo differenti dimensioni
   informative.
4. Estrarre riferimenti normativi e tecnici presenti nei testi.
5. Individuare le Q&A respinte e la normativa abrogata.
6. Realizzare un'interfaccia HTML interattiva.
7. Consentire la consultazione delle Q&A senza ricorrere a strumenti
   di intelligenza artificiale generativa.
8. Automatizzare progressivamente il processo di aggiornamento.

### 3.2 Obiettivi secondari

- Individuare Q&A semanticamente correlate.
- Generare titoli descrittivi e sintesi.
- Tradurre o sintetizzare i contenuti in italiano.
- Monitorare le nuove pubblicazioni.
- Individuare modifiche alle risposte precedentemente pubblicate.
- Collegare le Q&A su template abrogati ai template equivalenti
  in vigore.
- Integrare il patrimonio informativo nel progetto RAG QRT.
- Valutare l'impiego di servizi AI aziendali autorizzati.

### 3.3 Attività fuori perimetro iniziale

- Modifica del progetto RAG QRT esistente.
- Generazione automatica di risposte normative.
- Elaborazione di dati aziendali riservati.
- Determinazione automatica e definitiva della validità giuridica
  delle Q&A.
- Integrazione con sistemi aziendali operativi.
- Acquisto di servizi AI o infrastrutture dedicate.

---

## 4. Fonte informativa

### 4.1 Fonte primaria

La fonte primaria è rappresentata dall'archivio ufficiale delle
Q&A EIOPA.

Risorse:

- [Pagina ufficiale EIOPA Q&A](https://www.eiopa.europa.eu/tools-and-data/qa-regulation_en)
- [Download archivio Excel](https://www.eiopa.europa.eu/sites/default/files/export_qa/eiopa-qa.xlsx?prefLang=en)
- [Motore di ricerca ufficiale](https://www.eiopa.europa.eu/search-qas_en)

La stabilità dell'URL di download e l'esistenza di una pagina pubblica
per ogni singola Q&A sono da verificare (sezione 23).

### 4.2 Baseline informativa

Il file iniziale `eiopa-qa.xlsx` contiene:

| Caratteristica | Valore |
|---|---:|
| Record | 2.812 |
| Colonne | 10 |
| Question ID distinti | 2.795 |
| Valori distinti di Regulation Reference | 102 |
| Valori distinti di QA Topic | 111 |
| Q&A relative al Regolamento 2015/2450 | 844 |
| Q&A relative al Regolamento 2015/35 | 442 |
| Q&A relative al Regolamento 2023/894 | 376 (394 contando i riferimenti multipli) |
| Q&A relative a DORA | 140 |
| Q&A senza QA Topic | 1.276 |
| Percentuale senza QA Topic | 45,4% circa |
| Periodo di presentazione | 26/11/2013 - 31/10/2026 |
| Periodo di risposta | 04/09/2014 - 04/12/2026 |
| Volume complessivo del testo | circa 4,4 MB |

La significativa presenza di record privi di una classificazione
tematica ufficiale rappresenta una delle principali motivazioni
del progetto.

### 4.3 Struttura originale

| Campo | Descrizione |
|---|---|
| Question ID | Identificativo della Q&A (non univoco, sezione 4.4) |
| Submitted on | Data di presentazione |
| Answered on | Data della risposta |
| Regulation Reference | Riferimento normativo (può contenere più riferimenti) |
| QA Topic | Argomento ufficiale |
| Article | Articolo normativo (testo libero) |
| Template | Template di riferimento (può contenerne più di uno) |
| Question | Domanda |
| Background of the question | Contesto della domanda |
| EIOPA Answer | Risposta ufficiale |

L'archivio Excel non espone un campo relativo allo stato ufficiale
della Q&A. Lo stato "respinta" è però in larga parte ricavabile dal
testo della risposta (sezione 4.4). Il recupero dello stato ufficiale
completo, ad esempio dal motore di ricerca EIOPA, resta da valutare
separatamente.

### 4.4 Evidenze dall'analisi della fonte

Analisi eseguita il 21/12/2026 sul file iniziale.

**Identificativi**

- 17 Question ID compaiono su più righe (34 righe in totale). Alcuni
  sono collisioni tra fonti diverse: l'ID `16` compare sia per le
  Guidelines on submission of information to NCAs (Preparatory phase)
  sia per le Guidelines on system of governance; l'ID `1106` sia per il
  2015/35 sia per il 2015/2450, con date diverse.
- 2 righe sono duplicati esatti.
- 254 ID sono stringhe non normalizzate, soprattutto DORA, in formati
  diversi: `3633 - DORA 301`, `3506 - DORA287`, `Dora 262 - 3419`,
  `1760 - Scope of the IDD in relation to captives and reinsurance
  undertakings`.

**Date**

- 1.280 risposte risultano date nel 2019, concentrate su pochi giorni
  tra settembre e ottobre; 1.142 di esse erano state presentate tra il
  2013 e il 2018. La distribuzione suggerisce una migrazione di massa
  nello strumento Q&A attuale: per questi record "Answered on" non va
  considerata la data effettiva della risposta. L'ipotesi è da
  confermare.

**Stato**

- 384 risposte contengono "rejected" (377 prima di togliere i caratteri
  invisibili); 287 iniziano con la formula standard "This question has
  been rejected because…". La pipeline ne classifica 380 come respinte e
  1 come respinta in parte; le altre 3 citano il rifiuto di un'altra Q&A
  o usano la parola in un altro senso.
  Le motivazioni più frequenti: fuori dall'ambito del Q&A, già trattata
  in un'altra Q&A, già chiarita nella normativa.
- 40 risposte sono vuote.

**Riferimenti**

- 356 Q&A citano altre Q&A per ID, spesso nelle risposte respinte
  ("answered in Q&A …"): una prima base deterministica per le Q&A
  correlate.
- Il campo Template è valorizzato in 1.240 righe; 296 contengono più
  template separati da virgola, inclusi template ECB (`SE.`) e FICOD
  (`FC.`).
- 1.193 righe citano un template nel testo; in 154 di queste il campo
  Template è vuoto.
- 871 righe citano codici di riga o colonna (`R0010`, `C0370`).
- Circa 78 righe hanno più regolamenti nello stesso campo.
- Article è testo libero, con intervalli e paragrafi
  (`83(4), 209 to 215, 116(5)(6); 117(3)`), vuoto in 766 righe.
- Poche righe contengono frammenti simili a HTML (5 risposte, 1 domanda):
  sono esempi XBRL scritti da EIOPA e vanno conservati come testo.

**Distribuzione dei topic mancanti**

| Riferimento normativo | Q&A | Senza QA Topic |
|---|---:|---:|
| 2015/2450 (ITS reporting, abrogato) | 844 | 643 (76%) |
| Guidelines Preparatory phase | 205 | 205 (100%) |
| 2015/2452 (ITS SFCR, abrogato) | 45 | 40 (89%) |
| 2015/35 | 442 | 147 (33%) |
| 2023/894 (ITS reporting in vigore) | 376 | 6 (1,6%) |
| Altri riferimenti | 900 | 235 (26%) |
| **Totale** | **2.812** | **1.276 (45,4%)** |

- 593 Q&A senza topic hanno comunque il campo Template valorizzato.
- Il topic ufficiale più frequente, "Reporting Templates" (552 Q&A),
  è troppo generico per essere usato da solo come macroargomento.

**Conseguenze sul progetto**

- La chiave dei record non può essere il solo Question ID (sezione 9.1).
- La mancanza di topic riguarda soprattutto normativa abrogata; sulla
  normativa in vigore il problema è minore di quanto indichi il 45,4%.
- Il template è il segnale di classificazione più forte per le Q&A
  di reporting (sezione 8).

---

## 5. Architettura logica

Il progetto sarà articolato nei seguenti moduli:

| Modulo | Responsabilità |
|---|---|
| Acquisition | Acquisizione delle fonti e snapshot con hash |
| Normalization | Pulizia, normalizzazione, parsing degli identificativi |
| Metadata Extraction | Estrazione dei riferimenti tecnici e delle Q&A citate |
| Status | Rilevamento delle Q&A respinte e dell'applicabilità |
| Classification | Catalogazione tematica |
| Enrichment | Arricchimento informativo |
| Storage | Conservazione dei dati e delle versioni |
| Monitoring | Rilevazione delle variazioni tra snapshot |
| Export | Generazione dei dataset di consultazione |
| Web Explorer | Interfaccia utente |
| Quality Assurance | Controlli e test |

Il backend di elaborazione sarà sviluppato in Python.

L'interfaccia di consultazione sarà sviluppata in HTML, CSS e
JavaScript, con un'architettura statica che non richiede un server
applicativo. La ricerca lessicale riprende l'implementazione BM25 di
`web/js/search.js` del progetto RAG QRT.

---

## 6. Architettura funzionale

Il seguente schema rappresenta i cinque livelli del progetto.

| Livello | Input | Output |
|---|---|---|
| Acquisizione | Archivio EIOPA | Snapshot del file originale |
| Elaborazione | Snapshot | Dataset normalizzato |
| Catalogazione | Dataset normalizzato | Dataset arricchito |
| Distribuzione | Dataset arricchito | JSON, Excel, Parquet, indici |
| Consultazione | Dataset distribuito | Explorer, Monitor e futura RAG |

La pipeline dovrà essere indipendente dall'interfaccia utente,
consentendo di riutilizzare gli stessi dati in applicazioni differenti.

---

## 7. Modello di catalogazione

La catalogazione dovrà essere **multidimensionale e multietichetta**.

Una singola Q&A potrà appartenere contemporaneamente a più categorie
e contenere più riferimenti normativi o tecnici.

### 7.1 Famiglia normativa

- Solvency II Directive
- Delegated Regulation
- Reporting ITS
- Disclosure ITS
- EIOPA Guidelines
- Taxonomy and XBRL
- DORA
- Insurance Distribution
- Financial Conglomerates
- Other

La famiglia normativa si ricava in modo deterministico dai 102 valori
di Regulation Reference, tramite un file di mappatura.

### 7.2 Pilastro Solvency II

- Pillar I
- Pillar II
- Pillar III
- Cross-pillar
- Not applicable
- Undefined

Il pilastro non è classificato in modo autonomo: è derivato dal
macroargomento tramite la configurazione della tassonomia.

### 7.3 Macroargomenti

| Macroargomento | Sottoargomenti indicativi |
|---|---|
| Balance Sheet | Assets, Liabilities, Valuation |
| Investments | CIC, ISIN, Funds, Look-through |
| Technical Provisions | Best Estimate, Risk Margin, Recoverables |
| Own Funds | Tiering, Eligibility, Ancillary Own Funds |
| SCR | Standard Formula, Internal Models |
| Market Risk | Equity, Spread, Interest Rate, Currency |
| Underwriting Risk | Life, Non-Life, Health |
| Counterparty Default Risk | Type 1, Type 2 |
| MCR | Calculation, Absolute Floor |
| Group Solvency | Consolidation, Method 1, Method 2 |
| Reporting | QRT, Scope, Frequency |
| Disclosure | SFCR, Public Templates |
| Governance | ORSA, Risk Management |
| Data Quality | Validations, Filing Rules |
| Taxonomy | DPM, XBRL |
| Risk Free Rates | VA, MA, Extrapolation |
| Regulatory Changes | Solvency II Review, Transition |
| Other | Argomenti non classificati |

La tassonomia sarà definita attraverso file di configurazione
modificabili indipendentemente dal codice Python. La prima versione
sarà costruita partendo da questa tabella e dai 111 topic ufficiali.

### 7.4 Riferimenti tecnici

Il sistema dovrà individuare automaticamente:

- Codici QRT, inclusi i template ECB (`SE.`) e FICOD (`FC.`).
- Varianti dei template.
- Codici riga.
- Codici colonna.
- Riferimenti a celle, solo con associazione esplicita.
- Articoli normativi, anche con intervalli e paragrafi.
- Regolamenti.
- Q&A citate.
- Regole di validazione.
- Versioni della tassonomia.
- Ambito individuale o di gruppo.
- Frequenza annuale o trimestrale, ove identificabile.

### 7.5 Dimensione temporale e applicabilità

Dovranno essere conservate le informazioni relative a:

- Data di presentazione.
- Data di risposta, con segnalazione dei record della migrazione 2019
  per i quali la data non è affidabile.
- Data di acquisizione.
- Data di prima rilevazione.
- Data dell'ultima modifica.
- Versione normativa richiamata.
- Applicabilità: normativa in vigore, abrogata o da verificare.

Sono da segnalare come riferite a normativa abrogata almeno le Q&A sul
2015/2450 (sostituito dal 2023/894), sul 2015/2452 (sostituito dal
2023/895) e sulle Guidelines della fase preparatoria. Lo stato di
applicabilità di ciascun riferimento è definito in un file di
configurazione, non nel codice.

Le Q&A storiche non dovranno essere eliminate automaticamente.

---

## 8. Motore di classificazione

La classificazione procede per livelli successivi. Ogni etichetta
conserva il metodo che l'ha prodotta e un punteggio; quando i livelli
sono in disaccordo o il punteggio è basso, il record è segnalato con
`review_required`.

### 8.1 Classificazione mediante metadati ufficiali

Utilizzo prioritario dei campi:

- Regulation Reference, mappato sulla famiglia normativa.
- QA Topic, mappato sui macroargomenti tramite una tabella dei 111
  valori ufficiali.
- Article.
- Template.

Le informazioni ufficiali dovranno essere conservate come tali,
anche quando la classificazione derivata introduce ulteriori categorie.

I topic ufficiali mappati costituiscono anche etichette già disponibili
per misurare gli altri livelli di classificazione.

### 8.1 bis Classificazione mediante articoli

Mappatura configurabile degli intervalli di articoli del Regolamento
2015/35 (indice verificato su legislation.gov.uk) e della Direttiva
2009/138 (prima bozza da verificare) → macroargomenti. Si applica solo
quando la Q&A richiama uno solo dei due atti.

I sotto-moduli dell'SCR (Market Risk, Underwriting Risk, Counterparty
Default Risk) hanno l'SCR come padre: assegnare un sotto-modulo aggiunge
l'SCR tra gli argomenti secondari.

Anche le regole di validazione (BV, EV) e le versioni della tassonomia
trovate nel testo sono evidenze, rispettivamente per Data Quality e
Taxonomy.

### 8.2 Classificazione mediante template

Mappatura configurabile template → macroargomento (ad esempio
S.06.02 → Investments, S.23.01 → Own Funds, S.25 → SCR,
S.12 e S.17 → Technical Provisions).

Si applica sia al campo Template sia ai template estratti dal testo.
È il livello che copre la maggior parte delle Q&A di reporting prive
di topic (593 hanno il campo Template valorizzato).

Il topic generico "Reporting Templates" viene specializzato tramite
questo livello.

### 8.3 Estrazione mediante espressioni regolari

Estrazione deterministica dei riferimenti tecnici dal testo.

| Tipologia | Esempio |
|---|---|
| Template | S.06.02 |
| Template | SE.06.02 |
| Riga | R0010 |
| Colonna | C0370 |
| Articolo | Article 230 |
| Regolamento | 2023/894 |
| Q&A citata | Q&A 2345 |
| Tassonomia | 2.10.0 |

L'estrazione dovrà essere effettuata separatamente sui campi:

- Question.
- Background of the question.
- EIOPA Answer.

Dovrà essere possibile risalire al passaggio originale dal quale
è stato estratto il riferimento.

La presenza di più righe e colonne nella stessa Q&A non dovrà
comportare automaticamente la creazione di tutte le possibili
combinazioni di celle.

I formati dei codici di template e cella seguono quelli del modulo
`qrt_rag.codes`.

### 8.4 Classificazione mediante dizionari

Utilizzo di dizionari configurabili contenenti:

- Parole chiave.
- Sinonimi.
- Acronimi.
- Espressioni normative.
- Terminologia assicurativa.

Le Q&A sono pubblicate solo in inglese: la classificazione usa
dizionari inglesi. Il dizionario italiano serve a tradurre le ricerche
degli utenti nell'Explorer, non a classificare.

### 8.5 Classificazione semantica

Introduzione successiva di modelli di embedding per:

- Identificare categorie semanticamente pertinenti.
- Classificare Q&A prive di metadati tematici.
- Individuare Q&A correlate.
- Supportare la ricerca in linguaggio naturale.

I primi modelli candidati saranno quelli già sperimentati nel
progetto RAG QRT:

- `multilingual-e5-small`
- `BAAI/bge-m3`

La scelta definitiva dipenderà da accuratezza, dimensioni,
prestazioni e requisiti infrastrutturali. Il livello semantico si
introduce solo dopo aver misurato la baseline deterministica sul set
di validazione.

### 8.6 Classificazione mediante LLM

L'impiego di un modello generativo costituisce un'evoluzione opzionale.

Potrà essere utilizzato per:

- Titoli sintetici.
- Riassunti.
- Traduzioni.
- Classificazioni complesse.
- Estrazione di concetti impliciti.

La fase iniziale non dovrà dipendere dalla disponibilità di API AI.

---

## 9. Modello dati

Il dataset elaborato dovrà conservare tutti i campi ufficiali
e introdurre attributi aggiuntivi.

### 9.1 Identità, fonte e stato

| Campo | Descrizione |
|---|---|
| `record_key` | Chiave interna stabile del record (vedi sotto) |
| `qa_id_raw` | Question ID come riportato nella fonte |
| `qa_id` | Identificativo numerico normalizzato |
| `qa_id_secondary` | Eventuale secondo identificativo (es. numero DORA) |
| `id_collision` | Q&A con ID condiviso da altri record |
| `source_url` | URL ufficiale, se verificabile |
| `source_file` | Snapshot di origine |
| `source_hash` | Impronta del contenuto originale normalizzato |
| `official_status` | Stato ufficiale, se acquisito |
| `status_detected` | Stato ricavato dal testo (answered, rejected, empty) |
| `rejection_reason` | Motivazione standard del rifiuto, se presente |
| `applicability` | In vigore, abrogata o da verificare |
| `answer_date_reliable` | Falso per i record della migrazione 2019 |

La `record_key` è il `qa_id` normalizzato quando è univoco nello
snapshot; in caso di collisione è il `qa_id` seguito da un hash breve
della domanda (`16-3f2a1c`); i duplicati esatti ricevono `-2`. Il
confronto tra snapshot usa prima la chiave e poi la coppia ID + domanda,
così una nuova collisione non fa apparire una Q&A come rimossa e nuova.

### 9.2 Classificazione

| Campo | Descrizione |
|---|---|
| `regulation_family` | Famiglia normativa |
| `pillar` | Pilastro (derivato) |
| `primary_topic` | Argomento principale |
| `secondary_topics` | Argomenti secondari |
| `subtopics` | Sottoargomenti |
| `keywords` | Parole chiave |
| `scope` | Ambito |

### 9.3 Riferimenti tecnici

| Campo | Descrizione |
|---|---|
| `templates_official` | Template del campo ufficiale, separati |
| `templates_detected` | Template individuati nel testo |
| `rows_detected` | Righe individuate |
| `columns_detected` | Colonne individuate |
| `cells_detected` | Celle individuate con associazione esplicita |
| `articles_detected` | Articoli richiamati |
| `regulations_detected` | Regolamenti richiamati |
| `cited_qa_ids` | Q&A citate nel testo |
| `validation_rules` | Regole di validazione |
| `taxonomy_versions` | Versioni della tassonomia |
| `evidence` | Campo e passaggio di origine di ciascun riferimento |

### 9.4 Arricchimento

| Campo | Descrizione |
|---|---|
| `derived_title` | Titolo sintetico non ufficiale |
| `summary_en` | Sintesi inglese |
| `summary_it` | Sintesi italiana |
| `related_qa_ids` | Q&A correlate (citate o, in seguito, semantiche) |
| `classification_method` | Metodo utilizzato |
| `classification_score` | Punteggio del classificatore |
| `review_required` | Necessità di verifica |

### 9.5 Monitoraggio

| Campo | Descrizione |
|---|---|
| `first_seen` | Prima acquisizione |
| `last_seen` | Ultima rilevazione |
| `last_modified` | Ultima variazione rilevata |
| `record_version` | Versione del record |
| `change_type` | Tipologia di variazione |
| `pipeline_version` | Versione del processo |
| `classification_version` | Versione delle regole di classificazione |

I campi multivalore dovranno essere rappresentati mediante liste
nel formato JSON.

---

## 10. Interfaccia web

L'interfaccia dovrà essere semplice, moderna, responsive e orientata
alla consultazione di contenuti normativi.

### 10.1 Dashboard

La pagina iniziale dovrà presentare:

- Numero complessivo di Q&A.
- Numero di Q&A Solvency II.
- Numero di Q&A per riferimento normativo.
- Numero di Q&A respinte e su normativa abrogata.
- Distribuzione per macroargomento.
- Distribuzione temporale, con indicazione dei record della
  migrazione 2019.
- Ultimo aggiornamento e versione dei dati.
- Nuove Q&A rispetto all'aggiornamento precedente.
- Q&A modificate.

### 10.2 Explorer

La sezione principale sarà dedicata alla consultazione dell'archivio.

Dovrà consentire:

- Ricerca testuale (BM25).
- Ricerca per Question ID, anche nei formati non normalizzati.
- Ricerca per template QRT e per cella.
- Ricerca per articolo.
- Filtri multipli combinabili.
- Ordinamento dei risultati.
- Paginazione.
- Esportazione delle selezioni.

### 10.3 Filtri

| Filtro | Modalità |
|---|---|
| Riferimento normativo | Selezione multipla |
| Famiglia normativa | Selezione multipla |
| Macroargomento | Selezione multipla |
| Sottoargomento | Selezione multipla |
| Template | Ricerca e selezione |
| Pilastro | Selezione multipla |
| Ambito | Selezione |
| Anno | Intervallo |
| Stato (con risposta, respinta, senza risposta) | Selezione multipla |
| Applicabilità (in vigore, abrogata) | Selezione |
| Q&A modificate | Attivabile |
| Classificazione da verificare | Attivabile |

Per impostazione predefinita le Q&A respinte restano visibili ma
chiaramente contrassegnate.

### 10.4 Scheda della singola Q&A

Ogni scheda dovrà contenere:

- Identificativo ufficiale, come riportato nella fonte.
- Titolo sintetico, quando disponibile.
- Data della risposta, con avviso se non affidabile.
- Riferimento normativo e applicabilità.
- Stato rilevato.
- Categorie assegnate, con il metodo di classificazione.
- Template e riferimenti tecnici.
- Domanda originale.
- Background originale.
- Risposta originale EIOPA.
- Eventuale sintesi italiana.
- Collegamento alla fonte.
- Q&A citate e correlate.
- Storico delle modifiche.

Le informazioni originali dovranno essere chiaramente distinguibili
da quelle generate o derivate.

### 10.5 Monitor

Una sezione dedicata dovrà consentire di consultare:

- Ultime Q&A pubblicate.
- Nuove risposte.
- Risposte modificate.
- Variazioni dei metadati.
- Record non più presenti nell'archivio.
- Modifiche tra due aggiornamenti.

Il Monitor funziona confrontando due snapshot dell'Excel, anche
scaricati manualmente, senza attendere l'automazione del download.

### 10.6 Anteprima concettuale

L'interfaccia sarà organizzata in tre sezioni principali:

1. Dashboard.
2. Q&A Explorer.
3. Q&A Monitor.

La dashboard mostrerà gli indicatori dell'archivio iniziale:

- 2.812 Q&A totali.
- 376 Q&A relative agli ITS 2023/894.
- 1.276 Q&A senza topic ufficiale.
- 377 Q&A con risposta di rifiuto.

L'Explorer presenterà una barra di ricerca, filtri combinabili
e schede espandibili per la consultazione delle singole Q&A.

L'anteprima concettuale non costituisce un'interfaccia già
implementata o collegata all'archivio completo.

---

## 11. Processo di aggiornamento

### 11.1 Frequenza

Frequenza iniziale proposta: settimanale.

Nella prima release l'aggiornamento è manuale: si scarica l'Excel e si
avvia la pipeline. L'automazione è prevista in un blocco successivo
(sezione 18).

### 11.2 Sequenza operativa

1. Download dell'archivio ufficiale.
2. Verifica dell'integrità del file.
3. Verifica delle colonne attese.
4. Verifica e normalizzazione degli identificativi.
5. Normalizzazione dei contenuti.
6. Confronto con la versione precedente.
7. Individuazione dei record nuovi o modificati.
8. Catalogazione incrementale.
9. Applicazione degli override manuali.
10. Aggiornamento degli indici.
11. Generazione dei dataset di distribuzione.
12. Produzione del report di aggiornamento.
13. Pubblicazione della nuova versione.

### 11.3 Gestione delle variazioni

| Evento | Azione |
|---|---|
| Nuova Q&A | Inserimento e classificazione |
| Risposta modificata | Creazione nuova versione |
| Metadati modificati | Aggiornamento e riclassificazione |
| Record non più presente | Segnalazione e conservazione dello storico |
| Record invariato | Nessuna elaborazione |
| Nuova collisione di ID | Segnalazione nel report |
| Regole di classificazione modificate | Riclassificazione dei record interessati |
| Download fallito | Conservazione dell'ultima versione valida |
| Struttura della fonte modificata | Blocco e segnalazione |

L'identificazione delle variazioni avviene mediante la `record_key`
(non il solo Question ID) e l'hash del contenuto.

L'hash è calcolato sul testo normalizzato (spazi, a capo, caratteri
invisibili), così che le sole modifiche di formattazione non risultino
come risposte modificate.

La pubblicazione dovrà avvenire soltanto dopo il completamento positivo
dei controlli.

---

## 12. Struttura del repository

```text
EIOPA_QA_EXPLORER/
│
├── README.md
├── PROJECT_CONTEXT.md
├── CHANGELOG.md
├── requirements.txt
├── .gitignore
│
├── config/
│   ├── settings.json
│   ├── taxonomy.json
│   ├── regulations.json          # famiglia normativa e applicabilità
│   ├── topic_mapping.json        # 111 topic ufficiali → macroargomenti
│   ├── template_mapping.json     # template → macroargomenti
│   ├── status_rules.json         # formule di rifiuto
│   ├── keywords_en.json
│   ├── query_synonyms_it.json    # solo per la ricerca
│   └── extraction_rules.json
│
├── data/
│   ├── raw/                      # snapshot con data e hash
│   ├── processed/
│   ├── history/
│   ├── indexes/
│   ├── validation/
│   └── overrides/
│
├── eiopa_qa/
│   ├── __init__.py
│   ├── acquire.py
│   ├── ids.py
│   ├── normalize.py
│   ├── extract.py
│   ├── status.py
│   ├── classify.py
│   ├── overrides.py
│   ├── compare.py
│   ├── export.py
│   ├── validate.py
│   ├── evaluation.py
│   └── pipeline.py
│
├── web/
│   ├── index.html
│   ├── css/
│   │   └── style.css
│   ├── js/
│   │   ├── app.js
│   │   ├── search.js
│   │   ├── filters.js
│   │   ├── dashboard.js
│   │   ├── explorer.js
│   │   └── monitor.js
│   └── assets/
│       └── data/
│
├── scripts/
│   ├── run_pipeline.py
│   ├── compare_snapshots.py
│   └── build_validation_sample.py
│
├── tests/
│   ├── fixtures/                 # righe reali: collisioni, ID DORA, multi-template, respinte
│   ├── test_ids.py
│   ├── test_normalization.py
│   ├── test_extraction.py
│   ├── test_status.py
│   ├── test_classification.py
│   ├── test_compare.py
│   └── test_export.py
│
├── reports/
│
└── docs/
    ├── data_dictionary.md
    ├── taxonomy_guide.md
    ├── update_process.md
    └── user_guide.md
```

La struttura rappresenta l'architettura della prima release. La
release 0.1.0 aggiunge `config/article_mapping.json`, i moduli
`search.py` (ricerca BM25 identica al browser) e `sampling.py` (campione
di validazione), `pyproject.toml` e `LICENSE`; lo schema aggiornato è nel
README del repository. I moduli per embedding, arricchimento e download
automatico si aggiungono nei blocchi successivi.

---

## 13. Stack tecnologico

| Componente | Tecnologia proposta |
|---|---|
| Linguaggio di elaborazione | Python |
| Lettura Excel | Pandas / OpenPyXL |
| Download | Requests (blocco successivo) |
| Estrazione riferimenti | Regex |
| Configurazioni | JSON |
| Hash dei contenuti | hashlib / SHA-256 |
| Storage | Snapshot grezzi + Parquet/JSON elaborati |
| Formato di distribuzione | JSON |
| Esportazione analitica | Excel / Parquet |
| Frontend | HTML / CSS / JavaScript |
| Grafici | Chart.js, opzionale, distribuito localmente |
| Ricerca lessicale | BM25, ripreso da RAG QRT |
| Ricerca semantica futura | Sentence Transformers / transformers.js |
| Test | Pytest |
| Versionamento | Git |

SQLite è rinviato: con circa 2.800 record lo storico si ricostruisce
confrontando gli snapshot. Sarà introdotto solo se gli override e lo
storico delle versioni diventeranno troppo complessi da gestire su file.

Nel repository sono versionati gli snapshot grezzi, lo storico delle
variazioni, lo stato di monitoraggio, i report e il file dati del web.
I dataset elaborati (JSON, Parquet, Excel, circa 20 MB) sono rigenerati
a ogni esecuzione e non sono versionati: se mancano, lo snapshot
precedente viene ricostruito dal suo file in `data/raw/`.

Il frontend accede al dataset JSON esportato dalla pipeline.

Le dipendenze dovranno essere versionate e, ove possibile, distribuite
localmente senza ricorrere a CDN esterne.

---

## 14. Controllo qualità

Il progetto dovrà prevedere un processo di valutazione della qualità
dei dati e della classificazione.

### 14.1 Dataset pilota

Il pilota è diviso in due, perché i due sottoinsiemi verificano
problemi diversi:

| Obiettivo | Sottoinsieme | Motivo |
|---|---|---|
| Estrazione dei riferimenti ed Explorer | 376 Q&A sul Regolamento 2023/894 | Normativa in vigore, coerente con RAG QRT; template valorizzato nel 92% circa |
| Classificazione tematica | Q&A sul Regolamento 2015/2450 | Il 76% è senza topic: è dove il problema c'è davvero |

Sul 2023/894 il topic manca solo nell'1,6% dei casi, quindi non è
adatto a misurare la classificazione delle Q&A senza topic.

### 14.2 Dataset di validazione

Si prevede la costruzione di un campione iniziale di 100-150 Q&A,
estratto in modo stratificato da uno script riproducibile e
classificato manualmente, includendo:

- Q&A con metadati completi.
- Q&A prive di QA Topic.
- Q&A con riferimenti a più template.
- Q&A con riferimenti a celle.
- Q&A con più argomenti.
- Q&A storiche e su normativa abrogata.
- Q&A respinte.
- Q&A con ID non normalizzati o in collisione.
- Q&A con classificazione ambigua.

Una parte del campione dovrà essere mantenuta indipendente dalle
attività di ottimizzazione.

In aggiunta, le Q&A con topic ufficiale mappato sui macroargomenti
forniscono un insieme di etichette già disponibili per una prima
misura dei livelli 8.2 e 8.4, nascondendo il topic al classificatore.

### 14.3 Metriche

| Metrica | Obiettivo iniziale proposto |
|---|---:|
| Conservazione dei record originali | 100% |
| Conservazione dei testi ufficiali | 100% |
| Integrità e univocità delle chiavi di record | 100% |
| Precisione estrazione template | >= 98% |
| Recall estrazione template | >= 95% |
| Precisione rilevamento Q&A respinte | >= 98% |
| Precisione classificazione macroargomenti | >= 90% |
| Corretta rilevazione delle modifiche | 100% sui test |
| Record senza classificazione | Da minimizzare |
| Errori di aggiornamento non segnalati | 0 |

Gli obiettivi rappresentano criteri iniziali di accettazione,
non risultati già conseguiti.

Le classificazioni incerte dovranno essere segnalate piuttosto
che forzate.

### 14.4 Correzioni manuali

Dovrà essere previsto un meccanismo di override per:

- Aggiungere categorie.
- Rimuovere categorie errate.
- Correggere associazioni tecniche.
- Correggere lo stato o l'applicabilità.
- Confermare classificazioni.
- Segnalare problematiche normative.

Le correzioni manuali dovranno essere conservate separatamente,
riferite alla `record_key`, e sopravvivere ai successivi aggiornamenti.

---

## 15. Sicurezza e governance

Nella fase iniziale il progetto utilizzerà esclusivamente
documentazione pubblica.

Non dovranno essere utilizzati:

- Dati aziendali.
- Informazioni riservate.
- Documenti interni.
- Informazioni relative a clienti.
- Dati di portafoglio.
- Credenziali aziendali non destinate al progetto.

Dovranno inoltre essere rispettati i seguenti criteri:

- Nessuna credenziale nel repository.
- Nessuna telemetria esterna non autorizzata.
- Nessuna trasmissione delle ricerche degli utenti a servizi esterni
  non approvati.
- Sanitizzazione dei contenuti prima della visualizzazione HTML.
- Controllo delle dipendenze software.
- Verifica delle condizioni di riutilizzo delle fonti EIOPA prima di
  pubblicare i dati in un repository o in uno Space pubblico.
- Utilizzo di ambienti autorizzati per eventuali sviluppi aziendali.
- Autorizzazione preventiva per integrazioni AI aziendali.

L'eventuale distribuzione all'interno dell'azienda sarà oggetto
di valutazione con gli uffici competenti.

---

## 16. Interpretazione normativa delle Q&A

Le Q&A EIOPA non dovranno essere considerate equivalenti a
disposizioni normative vincolanti.

Il sistema dovrà:

- Conservare la risposta originale.
- Evidenziare il riferimento normativo.
- Mostrare la data di pubblicazione, segnalando quando non è
  affidabile.
- Distinguere tra testo ufficiale e contenuto derivato.
- Segnalare i riferimenti a normativa abrogata.
- Evitare deduzioni automatiche definitive sulla validità giuridica.
- Evitare di presentare Q&A respinte come risposte normative
  definitive: lo stato "respinta" è sempre visibile nella scheda e
  nei risultati.

L'utente dovrà poter verificare direttamente la fonte ufficiale.

---

## 17. Integrazione futura con RAG QRT

Il progetto RAG QRT esistente dovrà rimanere invariato durante
le prime fasi di sviluppo.

L'integrazione futura avverrà mediante un'interfaccia dati
standardizzata.

EIOPA Q&A Explorer dovrà poter produrre:

- Dataset normalizzati.
- Dataset arricchiti.
- Chunk documentali (una Q&A per chunk).
- Metadati normativi.
- Embedding.
- Indici di ricerca.
- Riferimenti alle fonti.

Il progetto RAG potrà successivamente acquisire questi output
senza dover implementare nuovamente il processo di catalogazione.

Le Q&A costituiranno una collezione documentale distinta dalle
istruzioni LOG.

L'integrazione dovrà mantenere la tracciabilità della tipologia
di fonte e della relativa applicabilità normativa.

Il punto di collegamento è la chiave template + codice cella, nello
stesso formato usato dal modulo `alignment` di RAG QRT.

---

## 18. Piano di lavoro

La roadmap per versioni della v0.1 è sostituita da blocchi di lavoro.
Il primo blocco raccoglie tutto ciò che è deterministico e non dipende
da servizi esterni né da annotazioni manuali.

| Blocco | Contenuto | Dipende da |
|---|---|---|
| **1. Prima release** | Acquisizione manuale con snapshot, normalizzazione e chiave di record, stato e applicabilità, estrazione dei riferimenti, classificazione da topic ufficiali, template e dizionari, override, confronto tra snapshot, export JSON/Excel/Parquet, Dashboard, Explorer e Monitor, test, README e dizionario dei dati, script per il campione di validazione | Nessuna dipendenza esterna |
| **2. Validazione** | Annotazione manuale del campione, misura delle metriche, revisione della tassonomia e delle mappature | Blocco 1; annotazione a cura dell'autore |
| **3. Semantica e RAG** | Embedding (`e5-small` riusando l'impianto di RAG QRT), Q&A correlate semantiche, ricerca in linguaggio naturale, export compatibile con `qrt_rag` | Blocchi 1 e 2 (baseline misurata) |
| **4. Automazione** | Download automatico, aggiornamento pianificato (es. GitHub Actions), pubblicazione | Verifica URL, condizioni di riutilizzo, scelta dell'hosting |
| **5. Arricchimento AI** | Titoli, sintesi, traduzioni tramite AI autorizzata | Autorizzazioni aziendali |

---

## 19. Perimetro della prima release

La prima release dovrà garantire:

- Acquisizione manuale dell'Excel EIOPA con snapshot datato e hash.
- Normalizzazione dell'intero archivio, inclusi ID non normalizzati
  e collisioni.
- Rilevamento delle Q&A respinte e delle risposte vuote.
- Segnalazione della normativa abrogata e delle date non affidabili.
- Classificazione basata su metadati ufficiali, template e dizionari.
- Estrazione automatica di template, righe, colonne, articoli,
  regolamenti e Q&A citate, con il passaggio di origine.
- Override manuali.
- Confronto tra due snapshot.
- Esportazione JSON, Excel e Parquet.
- Interfaccia HTML con Dashboard, Explorer e Monitor.
- Filtri per normativa, argomento, template, anno, stato e
  applicabilità.
- Visualizzazione di domanda, background e risposta originali.
- Test automatici su casi reali.

Non sarà necessario includere nella prima release:

- LLM.
- API Copilot.
- Ricerca semantica.
- Traduzioni automatiche.
- Download automatico.
- Hosting aziendale definitivo.
- Integrazione nella RAG.

---

## 20. Visione finale

EIOPA Q&A Explorer dovrà evolvere in una piattaforma autonoma di
consultazione e monitoraggio delle Q&A EIOPA.

Il progetto sarà articolato in tre componenti principali:

| Componente | Finalità |
|---|---|
| **Q&A Catalog** | Catalogazione e arricchimento |
| **Q&A Explorer** | Consultazione interattiva |
| **Q&A Monitor** | Monitoraggio delle pubblicazioni e delle modifiche |

L'intero sistema rappresenterà una futura fonte informativa
strutturata per il progetto RAG QRT e per eventuali ulteriori
strumenti di supporto alla consultazione normativa Solvency II.

---

## 21. Decisioni progettuali

| Decisione | Stato |
|---|---|
| Progetto autonomo rispetto alla RAG QRT | Definito |
| Utilizzo esclusivo di fonti pubbliche | Definito |
| Backend Python | Definito |
| Frontend HTML/CSS/JavaScript statico | Definito |
| Catalogazione multidimensionale | Definito |
| Conservazione delle fonti originali | Definito |
| Aggiornamento incrementale | Definito |
| Utilizzo AI non obbligatorio | Definito |
| Chiave di record composta, non il solo Question ID | Definito (imposto dai dati) |
| Stato "respinta" ricavato dal testo | Definito |
| Segnalazione di normativa abrogata e date non affidabili | Definito |
| Formato dei codici compatibile con `qrt_rag.codes` | Definito |
| Pilastro dal riferimento normativo quando lo definisce, altrimenti dal macroargomento | Definito |
| Dizionario italiano solo per la ricerca | Definito |
| Pilota diviso tra 2023/894 (estrazione) e 2015/2450 (classificazione) | Proposto (blocco 2) |
| Prima release unica secondo il blocco 1 | Completato |
| SQLite come storage | Rinviato |
| Ricerca lessicale BM25 identica in Python e nel browser | Definito (test di parità) |
| Gerarchia SCR → sotto-moduli e mappa degli articoli | Definito |
| Tassonomia definitiva | Prima bozza in `config/`, da rivedere nel blocco 2 |
| Regola per le collisioni di ID | Definito (ID + hash della domanda) |
| Visibilità del repository | Pubblico, con i dati EIOPA e le avvertenze richieste dalle note legali |
| Dataset elaborati nel repository | Non versionati (rigenerati) |
| Modello di embedding | Da valutare (blocco 3) |
| Frequenza di aggiornamento | Da confermare |
| Infrastruttura di distribuzione | Da valutare (blocco 4) |
| Integrazione API | Sviluppo futuro |
| Integrazione RAG | Sviluppo futuro |

---

## 22. Stato attuale e prossimi passi

Stato al 21/12/2026: **blocco 1 completato**, release 0.1.0 eseguita e
verificata sul file iniziale.

| Componente | Stato |
|---|---|
| Pipeline Python (`eiopa_qa`) | Completa: snapshot, normalizzazione, stato, estrazione, classificazione, override, confronto, export, report |
| Interfaccia web | Dashboard, Explorer, Monitor, Informazioni; inglese e italiano; tema chiaro e scuro; funziona aprendo il file, senza server |
| Test | 69 test pytest, compresa la parità della ricerca Python / rank_bm25 / browser sull'archivio completo |
| Verifica visiva | Pagine aperte in un browser headless senza errori JavaScript; Monitor provato con un secondo snapshot simulato |
| Campione di validazione | `data/validation/validation_sample.xlsx`: 150 Q&A stratificate, 50 di test |

Risultati sul primo snapshot:

| Indicatore | Valore |
|---|---:|
| Q&A elaborate | 2.812 (tutti i controlli critici superati) |
| Senza topic ufficiale | 1.276, di cui 1.268 classificate in automatico |
| Respinte rilevate | 380 + 1 in parte |
| Su normativa abrogata | 1.109 |
| Date della migrazione 2019 | 1.140 |
| Da verificare | 119 |
| Con template nel testo | 1.207 |
| Con celle esplicite | 221 |
| Con Q&A citate | 403 (391 collegate) |

Qualità della classificazione, **misura di sviluppo** (le regole sono
state scritte guardando questo archivio, quindi non è un test
indipendente): sulle 799 Q&A con un topic ufficiale specifico,
riclassificate senza usarlo, l'argomento principale coincide con quello
ufficiale (o ne è un sotto-modulo) nell'81,4% dei casi; almeno un
argomento assegnato coincide nell'87,7%.

| Configurazione | Principale | Almeno uno |
|---|---:|---:|
| Prima versione, metrica senza gerarchia | 59,4% | 61,2% |
| Stessa logica, metrica con gerarchia SCR | 72,0% | 72,5% |
| + articoli | 80,5% | 83,1% |
| + regole di validazione e tassonomia (finale) | 81,4% | 87,7% |

Punti deboli noti: Direttiva 2009/138 (57,7%: molte Q&A classificate
solo da parole chiave, segnalate come da verificare); ITS di reporting
sull'argomento principale (44,8%) perché le Q&A sulle validazioni
ricevono come principale l'argomento del template e Data Quality come
secondario (83,6% almeno uno).

Aggiornamento del 21/12/2026 (release 0.1.1, inizio blocco 2):

- Repository pubblicato: github.com/mat126/eiopa-qa-explorer.
- Due snapshot reali: 18/12 (2.812 Q&A) e 21/12 (+3 nuove Q&A, nessuna
  modificata o rimossa). Monitor verificato sul caso reale.
- Deduplica degli snapshot sul contenuto e script `check_source.py`.
- Guida di annotazione (`docs/annotation_guide.md`) e script di
  valutazione con intervalli di Wilson.
- Annotate da Claude le 100 Q&A `dev`; le 50 `test` restano da annotare
  alla cieca a cura di Matteo, insieme a circa 20 `dev` per misurare
  l'accordo tra annotatori.

Prima misura sul dev (etichette di Claude, quindi non indipendente):

| Misura | Valore |
|---|---:|
| Template, precisione / richiamo | 99,1% / 99,1% |
| Celle, precisione / richiamo | 70,6% / 97,3% |
| Argomento principale corretto | 66% (IC 95% 56-75%) |
| Argomento principale tra quelli veri | 89% |
| Stato | 98% |

Le cause principali degli errori sull'argomento principale: le Q&A
sulle validazioni prendono come principale l'argomento del template; il
topic ufficiale "SCR" prevale sul sotto-modulo; il solo riferimento
normativo assegna "Reporting" senza segnalare il caso come da
verificare; le domande sulla meccanica del reporting (S.01.01,
esenzioni) prendono l'argomento del template. Gli errori sulle celle
nascono dagli intervalli (`C0010/R0010-R0120`).

Prossimi passi:

1. Matteo conferma o modifica le regole della guida di annotazione.
2. Revisione delle regole sul dev (validazioni, sotto-moduli SCR,
   intervalli di celle, stato "respinta in parte", meccanica del
   reporting).
3. Annotazione delle 50 Q&A `test` da parte di Matteo, poi misura finale
   una sola volta.

## 23. Punti da verificare

| Punto | Come verificarlo |
|---|---|
| Stabilità dell'URL di download dell'Excel | Scaricare il file in giorni diversi e confrontare struttura e hash |
| Esistenza di una pagina pubblica per singola Q&A (`source_url`) | Motore di ricerca ufficiale EIOPA |
| Stato ufficiale delle Q&A oltre a "respinta" | Motore di ricerca ufficiale EIOPA |
| Ipotesi della migrazione 2019 | Confronto con alcune Q&A sul motore di ricerca o con archivi precedenti |
| Condizioni di riutilizzo dei contenuti EIOPA | **Verificato** il 21/12/2026: riproduzione consentita citando la fonte; per elaborazioni servono due avvertenze (materiale scaricato dal sito EIOPA; EIOPA non approva la pubblicazione); vietato il logo. Applicato in README, web e export |
| Applicabilità di ciascun riferimento normativo | Revisione manuale dei 102 valori di Regulation Reference |
| Policy aziendale su strumenti esterni e hosting | Uffici competenti |

---

**Fine del documento programmatico - versione 0.3**
