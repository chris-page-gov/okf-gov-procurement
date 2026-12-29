# A static check of the fork's classification code

**Reviewed fork commit:** [`2bada8b`](https://github.com/chris-page-gov/lg-transparency-spend/tree/2bada8b63e5f4abaf8610e3544000bf19118ae0c)
**Method:** hash-pinned source is read as text. No PHP, SQL, importer, network
request or live WCC data is executed or accessed. Reproduce with
`uv run --locked python scripts/audit_fork_classifiers.py --check` and inspect
the [machine report](../../bundle/fork-classifier-audit.json).

The fork has three FTS notice paths with local LGAM regex classifiers. The
[fetch path](https://github.com/chris-page-gov/lg-transparency-spend/blob/2bada8b63e5f4abaf8610e3544000bf19118ae0c/contracts/fetch_contracts.php),
[import path](https://github.com/chris-page-gov/lg-transparency-spend/blob/2bada8b63e5f4abaf8610e3544000bf19118ae0c/contracts/import_fts.php)
and [refresh path](https://github.com/chris-page-gov/lg-transparency-spend/blob/2bada8b63e5f4abaf8610e3544000bf19118ae0c/contracts/refresh_fts.php)
each gate some rules on the same six CPV divisions: `30`, `32`, `48`, `64`,
`72` and `73`. Their rule tables contain **46, 34 and 32 distinct layer/sub-layer
keys** respectively. The import table omits 12 fetch keys; the refresh table
omits 14. Pattern text and first-match order also differ. Shared CPV gates do
not make the classifiers equivalent.

```mermaid
flowchart LR
    N[FTS notice: CPV and description] --> F[Fetch: 46 local rules]
    N --> I[Import: 34 local rules]
    N --> R[Refresh: 32 local rules]
    F --> O[Derived local LGAM label]
    I --> O
    R --> O
    O --> Q[Fixture-based parity review needed]
```

The [pinned schema](https://github.com/chris-page-gov/lg-transparency-spend/blob/2bada8b63e5f4abaf8610e3544000bf19118ae0c/db/schema.sql)
also separates `ct_contracts.cpv_division` from
`ct_transparency_spend.category`, a nullable `varchar(200)` field. The latter
is a council-supplied category string, not a project-defined procurement code
list. `validation_status` and the service-keyword `ruling` are small internal
quality-control enums; they are not product classifications.

## Review action

Freeze a representative, permitted notice fixture and run it through all
three real paths in an isolated test environment. Record each path's rule
version, first matching pattern, output and no-match cases. Decide whether to
consolidate the rule table, then evaluate any proposed GDS LGAM mapping with
its steward. The static differences are a risk to comparability, not proof
that any particular notice has been classified differently in production.
