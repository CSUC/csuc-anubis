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
