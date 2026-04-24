# Proxy de seguretat per a repositoris DSpace — CSUC

Servei de protecció contra bots que actua com a reverse proxy davant dels repositoris DSpace del CSUC. Presenta un challenge de Proof-of-Work (PoW) als navegadors sospitosos per filtrar tràfic automatitzat, mentre permet el pas directe als bots acadèmics legítims.

Basat en [Anubis](https://github.com/TecharoHQ/anubis) (MIT License).

## Com funciona

1. Una petició arriba al proxy.
2. El sistema avalua la petició amb un conjunt de regles (User-Agent, ruta, pes acumulat).
3. Segons el resultat:
   - **ALLOW** — la petició passa directament al backend DSpace sense cap intervenció.
   - **CHALLENGE** — es presenta una pàgina de verificació on el navegador ha de resoldre un càlcul criptogràfic (Proof-of-Work). Un cop resolt, es genera una cookie JWT i les peticions posteriors passen sense repetir el challenge.
   - **DENY** — la petició es rebutja.

```
Usuari/Bot ──► Proxy de seguretat ──► DSpace (XMLUI / REST)
                     │
                     ├─ Bot legítim (Scholar, CrossRef...) → ALLOW
                     ├─ Navegador real → CHALLENGE (PoW) → cookie JWT → ALLOW
                     ├─ Bot d'IA / scraper → DENY
                     └─ OAI-PMH (/oai/*) → ALLOW (sempre)
```

## Bots acadèmics permesos

Aquests bots passen directament sense cap challenge:

| Bot | Funció |
|-----|--------|
| Google Scholar | Indexació acadèmica |
| CrossRef | Referències creuades de publicacions |
| Unpaywall | Accés obert |
| CORE | Agregador de repositoris d'accés obert |
| Semantic Scholar | Indexació acadèmica (Allen Institute for AI) |
| OpenAIRE | Infraestructura europea d'accés obert |
| BASE | Bielefeld Academic Search Engine |
| RECOLECTA / Rebiun | Recol·lector espanyol |
| Dimensions | Digital Science |

A més, es permeten els cercadors generals: Google, Bing, DuckDuckGo, Apple, Internet Archive, Kagi, Marginalia, Mojeek, Yandex, Common Crawl i Wikimedia.

L'endpoint **OAI-PMH** (`/oai/*`) està exclòs del challenge, ja que els harvesters no executen JavaScript.

## Polítiques de protecció

Les regles es configuren a `data/botPolicies.yaml`. El sistema funciona amb un model de **pes acumulat**:

| Threshold | Pes | Acció | Dificultat |
|-----------|-----|-------|------------|
| Sense sospita | ≤ 0 | ALLOW | — |
| Sospita lleu | 1–9 | Meta-refresh | 1 |
| Sospita moderada | 10–19 | PoW fast | 4 |
| PoW reforçat | 20–29 | PoW fast | 4 |
| Sospita extrema | ≥ 30 | PoW fast | 6 |

Els bots d'IA/LLM es bloquegen agressivament per defecte.

## Construcció de la imatge Docker

```bash
docker build -t anubis-csuc:latest .
```

La imatge resultant és lleugera (`debian:bookworm-slim`) i només conté el binari compilat.

## Execució local (demo)

```bash
# Backend de prova
docker run -d --name backend-demo -p 9090:80 nginx:alpine

# Proxy de seguretat
docker run -d --name anubis-demo \
  -p 8080:8923 \
  -e BIND=:8923 \
  -e TARGET=http://host.docker.internal:9090 \
  -e DIFFICULTY=4 \
  anubis-csuc:latest
```

Accedir a `http://localhost:8080` per veure el challenge en acció.

## Desplegament a Kubernetes

El servei es desplega com un pod independent que fa de reverse proxy davant de cada repositori DSpace. Exemple bàsic de Deployment:

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: security-proxy
spec:
  replicas: 1
  selector:
    matchLabels:
      app: security-proxy
  template:
    metadata:
      labels:
        app: security-proxy
    spec:
      containers:
        - name: proxy
          image: anubis-csuc:latest
          ports:
            - containerPort: 8923
          env:
            - name: BIND
              value: ":8923"
            - name: TARGET
              value: "http://dspace-service:8080"
            - name: DIFFICULTY
              value: "4"
```

## Personalitzacions aplicades

- Eliminades totes les imatges de les pàgines de challenge.
- Fons canviat a `#333` amb paleta institucional blava.
- Peu de pàgina: "Protegit per CSUC — Consorci de Serveis Universitaris de Catalunya".
- Eliminades totes les referències a projectes externs en textos visibles.
- Afegida localització en català (`ca`).
- Actualitzats els 26 idiomes per eliminar referències a projectes externs.
- Tipografia del sistema (sense fonts externes).

## Estructura dels fitxers de configuració

```
data/
├── botPolicies.yaml              # Configuració principal de polítiques
├── bots/                         # Regles de bloqueig de bots
├── crawlers/
│   ├── _allow-good.yaml          # Cercadors generals permesos
│   └── academic-bots.yaml        # Bots acadèmics permesos (CSUC)
├── common/
│   ├── keep-internet-working.yaml
│   ├── dspace-routes.yaml         # Agregador DSpace 6+7 (importa els tres fitxers següents)
│   ├── dspace-routes-d7-api.yaml
│   ├── dspace-routes-d6-legacy.yaml
│   └── dspace-routes-d7-ui-challenge.yaml
└── meta/
    └── ai-block-aggressive.yaml  # Bloqueig de bots d'IA
```

## Llicència

MIT License — vegeu el fitxer [LICENSE](LICENSE).
