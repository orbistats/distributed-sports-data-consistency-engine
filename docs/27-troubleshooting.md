# 27. Troubleshooting

| Symptom | Likely cause | Fix |
|---|---|---|
| `ModuleNotFoundError: consistency_engine` | Wrong directory | Run from the repository root |
| `HTTP 401` | Key missing or wrong | Check `ORBISTATS_KEY` |
| `HTTP 403` | `sourceName` not enabled | Remove it or ask Orbistats |
| Every row rejected | Shape differs from assumption | Inspect the `rejected` table |
| Nothing fetched | Cursor at head, or coverage | Check account sports and leagues |
| `database is locked` | Long external transaction | Close SQLite browsers |
| `SessionUnsatisfied` | Fresh replicas unreachable | Restore them; show cached value |
| Lower score accepted | Newer version | See warnings; corrections are allowed |
