# Business Automation Lab

**Problem / Problema:** incoming requests have incomplete fields, duplicates and routing errors. / Solicitudes incompletas, duplicadas y mal clasificadas.

`JSON intake → validation → SQLite deduplication → queue → human review`

Run: `python workflow.py`. Expected: A1 accepted once, A1 duplicate once, A2 rejected. To use your own synthetic JSON array and persistent database: `python workflow.py input.json demo.sqlite`.

The optional [n8n workflow](n8n-demo.json) is a manual-trigger, in-memory routing demonstration. Import it into n8n and run manually; it does not persist state like the Python implementation. It has not been validated in a live n8n instance. No external messages are sent.

Acceptance: invalid events rejected, repeat requests not processed again, conflicting IDs reported. Production gaps: authentication, access control, retry policies, observability, retention and transactional outbox. / Brechas: autenticación, reintentos, monitoreo y seguridad.

[Portfolio](https://github.com/jslponcev-ui/engineering-portfolio).
