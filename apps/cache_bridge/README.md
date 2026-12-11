# apps/cache_bridge — newsd Delivery & Fallback

## Purpose

In Snowberry V2, reader/public report views read from `newsd` first, with Django
serving as the automatic fallback when `newsd` is unreachable or misses.

## Rules

1. Never call `newsd` inside `transaction.atomic()`. Always trigger `rebuild_salary_reports`
   from `transaction.on_commit`.
2. `rebuild_salary_reports` must remain idempotent (safe to run multiple times for the
   same `(user_id, year, month)`).
3. Bulk ORM writes (`bulk_create`, `bulk_update`, `.update()`) emit no signals—always
   queue document rebuilds explicitly after bulk operations.
