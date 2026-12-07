# Business Automation Lab

**Automated intake, validation and routing | Automatización de solicitudes comerciales**

[![Tests](https://github.com/jslponcev-ui/business-automation-lab/actions/workflows/tests.yml/badge.svg)](https://github.com/jslponcev-ui/business-automation-lab/actions/workflows/tests.yml)

This practice lab models an operations team receiving sales, support and billing requests. It uses synthetic data only. It is not a client deployment.

## Architecture

```mermaid
flowchart LR
 A[n8n manual trigger] --> B[HTTP request with retry]
 B --> C[Python intake API]
 C --> D[(SQLite)]
 C --> E[n8n summary]
 E --> F[Human review queue]
```

The API validates records, normalizes contact addresses, deduplicates request IDs across executions, flags conflicting IDs and routes accepted records for human review. No email is sent.

## Run the integration

Requirements: Docker with Compose, and Bash for the automated demo. Run from the repository root:

```bash
docker compose up -d intake
docker compose run --rm n8n import:workflow --input=/fixtures/n8n-intake.json
docker compose run --rm n8n execute --id=BusinessIntake01
docker compose run --rm n8n execute --id=BusinessIntake01
```

Alternatively, run `bash demo.sh` in a fresh demo environment. It also asserts the persisted SQLite records. The first run on an empty database should accept 2, mark 1 duplicate and reject 1. The second should accept 0, mark 3 duplicates and reject 1. To inspect the workflow visually, start the editor with `docker compose up -d n8n` and visit http://localhost:5678. Set up a disposable local owner account if prompted. Do not expose the editor or API publicly.

`docker compose down` stops services; `docker compose down -v` also removes local lab data. Use the latter only for disposable fixtures. The n8n image defaults to the moving stable tag; set N8N_VERSION to an approved explicit release for repeatable deployments.

## Tests and artifacts

- `python -m unittest discover -v`: workflow and HTTP API tests.
- [n8n-intake.json](n8n-intake.json): API-backed workflow with retry and summary.
- [n8n-demo.json](n8n-demo.json): small, independent in-memory exercise.
- [GitHub Actions](https://github.com/jslponcev-ui/business-automation-lab/actions): actual execution status for Python and Docker/n8n. A configured job is not evidence of a successful run until CI confirms it. [Verified n8n integration run](https://github.com/jslponcev-ui/business-automation-lab/actions/runs/47734288355): both the Python regression suite and Docker/n8n job passed.

## Español

El laboratorio recibe solicitudes comerciales ficticias, valida los campos, descarta duplicados incluso entre ejecuciones, detecta identificadores en conflicto y prepara una cola para revisión humana. El flujo de n8n llama a una API HTTP y genera un resumen.

Para practicar, sigue los comandos anteriores; compara los resultados de la primera ejecución con el reenvío de la misma carga. No utiliza cuentas de clientes ni envía mensajes. La demostración es asistida por IA y debe practicarse antes de presentarla en una entrevista.

## Limitations

Local synthetic-data lab, not a production service. Missing production requirements include authentication, TLS, secret management, role-based access, concurrency and load validation, retention rules, observability and real CRM integration. Time-savings claims require a measured manual baseline; none are claimed here.

[Main portfolio](https://github.com/jslponcev-ui/engineering-portfolio) · [n8n CLI docs](https://docs.n8n.io/hosting/cli-commands/)
