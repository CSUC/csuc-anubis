# Polítiques Anubis per projecte

Cada fitxer YAML d'aquesta carpeta defineix un conjunt de regles (bots, thresholds,
configuració) optimitzat per a un tipus de projecte concret. L'objectiu és reutilitzar
la mateixa imatge d'Anubis per a qualsevol servei, seleccionant la política adequada
mitjançant la variable d'entorn `POLICY_FNAME`.

## Polítiques disponibles

| Fitxer | Projecte objectiu | Característiques principals |
|---|---|---|
| `dspace.yaml` | DSpace 7 (Angular + REST API) | ALLOW /server/api, OAI-PMH, SWORD, Signposting; CHALLENGE rutes pesades (browse/search) |
| `nextjs-generic.yaml` | Next.js / SPA genèric | ALLOW /_next/*, /api/*; sense regles específiques DSpace |

## Com funciona

1. El `Dockerfile` copia `policies/` a `/etc/anubis/policies/` dins la imatge.
2. Al `deployment.yaml`, cada contenidor Anubis rep la variable `POLICY_FNAME`
   amb la ruta del fitxer de política corresponent.
3. Si `ANUBIS_POLICY_FILE` **no s'especifica** (o és buit), Anubis usa la
   **política built-in** per defecte (la compilada dins el binari).
4. Cada projecte **tria explícitament** la seva política al `config.yaml`
   de l'entorn, a nivell d'instància.

## Exemple config.yaml

```yaml
instances:
  # Projecte DSpace → política específica DSpace
  upf:
    ANUBIS_POLICY_FILE: /etc/anubis/policies/dspace.yaml

  # Projecte Next.js → política específica Next.js
  prc:
    ANUBIS_POLICY_FILE: /etc/anubis/policies/nextjs-generic.yaml

  # Projecte sense política personalitzada → Anubis usa la built-in
  demo:
    HOST: demo.example.com
```

## Crear una política nova

1. Copiar `dspace.yaml` o `nextjs-generic.yaml` com a plantilla.
2. Ajustar les regles `bots:` (imports `(data)/` i regles inline).
3. Ajustar `thresholds:` segons la tolerància desitjada.
4. Desar el fitxer a `policies/<projecte>.yaml`.
5. Reconstruir la imatge Anubis (`docker build`).
6. Configurar `ANUBIS_POLICY_FILE` a la instància corresponent.

## Imports disponibles `(data)/`

Els imports `(data)/...` fan referència als fitxers compilats dins el binari
d'Anubis (carpeta `data/` del codi font). Alguns útils:

- `(data)/bots/_deny-pathological.yaml` — bots maliclosos
- `(data)/bots/seo-scrapers-aggressive.yaml` — SEO scrapers agressius
- `(data)/meta/ai-block-aggressive.yaml` — bloqueig total IA/LLM
- `(data)/meta/ai-block-moderate.yaml` — bloqueig moderat IA
- `(data)/crawlers/_allow-good.yaml` — cercadors legítims (Google, Bing...)
- `(data)/crawlers/academic-bots.yaml` — bots acadèmics
- `(data)/common/keep-internet-working.yaml` — .well-known, favicon, robots.txt
- `policies/dspace.yaml` — política DSpace 7 completa (rutes incloses inline per un sol `POLICY_FNAME`)
- `(data)/common/dspace-routes.yaml` — mateixes rutes, importades per `botPolicies.yaml` (cal mantenir-lo alineat amb `dspace.yaml`)

## Better Stack Uptime (regió EU) i `remote_addresses`

El fitxer `(data)/services/better-stack-uptime-eu.yaml` allowlista les IPs del clúster **eu**
segons la documentació i el JSON oficial de Better Stack (enllaços dins el propi YAML).

### Per què veig HTTP 200 però el cos és el challenge d’Anubis?

Anubis avalua les regles de `bots:` en ordre i **atura** en la primera coincidència amb acció
`ALLOW`, `DENY` o `CHALLENGE`. La regla Better Stack porta `remote_addresses`; internament
això comprova el valor de la capçalera **`X-Real-Ip`** de la petició que processa Anubis.

- Amb **`USE_REMOTE_ADDRESS=true`** (flag `--use-remote-address`), el middleware `RemoteXRealIP`
  assigna `X-Real-Ip` des de l’adreça TCP del darrer salt (p. ex. Ingress, pod intern),
  **després** de derivar-la del `X-Forwarded-For`. Si aquesta IP no és la del probe de Better Stack,
  la regla d’allowlist **no coincideix** i la petició pot acabar en `CHALLENGE` (cos HTML del
  challenge amb codi 200 si la política defineix `status_codes.CHALLENGE: 200`).

- En desplegaments darrere d’un **proxy de confiança**, el patró habitual és **`USE_REMOTE_ADDRESS=false`**
  (valor per defecte del binari) perquè `X-Forwarded-For` / capçaleres del edge omplen `X-Real-Ip`
  amb el client real (el probe). Cal que el proxy que parla amb Anubis enviï una cadena XFF
  coherent (o `X-Real-IP` ja resolta); si el vostre CDN usa una altra capçalera, Anubis admet
  **`--custom-real-ip-header`** (equivalent env segons la imatge).

- **`XFF_STRIP_PRIVATE`** (per defecte cert): treu segments privats de la cadena abans de
  triar l’adreça; això és el desitjat quan la cadena reflecteix salts interns fins al client públic.

### Com verificar-ho als logs i mètriques

- Als logs estructurats, el context inclou **`check_result.rule`** i **`check_result`** amb acció
  `ALLOW` vs `CHALLENGE` (vegeu comentaris a `policies/dspace.yaml`).
- Amb `level: debug` hi ha més traça per petició (més volum).
- Endpoint **`/metrics`**: comptador `anubis_policy_results{action="ALLOW|CHALLENGE|...",rule="..."}`.

### Manteniment de la llista d’IPs

Better Stack indica que les IPs poden canviar sense preavís; recomana refrescar allowlists
(per exemple amb cron) i preferir el **User-Agent** al firewall. Aquí es manté allowlist per IP
alineada amb `https://uptime.betterstack.com/ips-by-cluster.json` (clau `"eu"`).

### Canvis recents (política)

- **2026-04-17**: Reordenat la importació de Better Stack com a primer `ALLOW` a `dspace.yaml`,
  `nextjs-generic.yaml` i `data/botPolicies.yaml`; comentaris i fonts al servei `better-stack-uptime-eu.yaml`.
