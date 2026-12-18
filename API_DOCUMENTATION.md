# Job Portal API Documentation

Generated from `app.url_map` (the authoritative route list), not from reading
the source by eye — grep/regex over decorators misses stacked routes and
extra decorators like `@limiter.limit`. Regenerate after adding/removing
routes with:

```bash
python3 -c "
import api
for rule in sorted(api.app.url_map.iter_rules(), key=lambda r: r.rule):
    methods = sorted(m for m in rule.methods if m not in ('HEAD', 'OPTIONS'))
    print(rule.rule, methods, rule.endpoint)
"
```

## Authentication

All `/api/*` routes require a signed-in session (`before_request` gate in
`api.py`) except the ones listed as exempt below. Session cookies are
HttpOnly + `SameSite=Lax`, 7-day lifetime, refreshed each request.

State-changing requests (`POST`/`PUT`/`DELETE`) also require a valid
`X-CSRF-Token` header matching the session's token from
`GET /api/auth/csrf-token`.

| Method | Path | Auth required | Notes |
|---|---|---|---|
| POST | `/api/auth/google` | No | Verifies a Google ID token, starts the session |
| GET | `/api/auth/config` | No | Returns the Google OAuth client ID |
| GET | `/api/auth/me` | No | Reports the signed-in user, if any (never 401s) |
| GET | `/api/auth/csrf-token` | Yes | Issues/returns this session's CSRF token |
| POST | `/api/auth/logout` | Yes | Clears the session |
| GET | `/api/check-admin` | Yes | Whether the signed-in user is an admin |

## Jobs

| Method | Path | Notes |
|---|---|---|
| GET | `/api/jobs` | Jobs from the per-user DB cache (`?limit=`) |
| POST | `/api/fetch` | Triggers a live fetch across all scrapers into the DB |
| GET | `/api/jobs/domain-live/<domain>` | Fetches fresh from all scrapers, filters by domain, no DB write |
| GET | `/api/jobs/domain-search/<domain>` | Filters the DB-cached jobs by domain |
| POST | `/api/jobs/skills-match` | Fetches fresh from all scrapers, filters by skill keywords |
| POST | `/api/match-resume` | Uploads a resume, extracts skills, returns matched jobs |
| POST | `/api/ats-score` | Resume ATS scoring via the external CUTM AI Gateway. Not called by the current frontend, but has full test coverage (`tests/test_api_endpoints.py`, `tests/test_resume_extraction.py`) — treat as a supported, separately-consumed endpoint, not dead code |
| GET | `/api/export` | Export jobs |
| DELETE | `/api/clear-jobs` | Clear the signed-in user's cached jobs |

## Opportunities (consultancy/research listings)

Separate feature from Jobs — serves a hardcoded `OPPORTUNITIES` list to
`list-opportunities.html`, not the main job portal.

| Method | Path |
|---|---|
| GET | `/api/opportunities` |
| GET | `/api/opportunities/<int:opp_id>` |

## Accelerators

Startup accelerator/incubator directory (Y Combinator, 500 Global, etc.),
an alternative-career-path feature alongside Jobs. Added in this project's
Phase 2 work; backed by the `accelerators` and `user_accelerators` tables.

| Method | Path | Auth | Notes |
|---|---|---|---|
| GET | `/api/accelerators` | Yes | List, filterable by `?tier=` and `?india=` |
| GET | `/api/accelerators/<int:id>` | Yes | Single accelerator |
| POST | `/api/accelerators/bookmark` | Yes | Bookmark for the signed-in user |
| POST | `/api/accelerators/unbookmark` | Yes | Remove bookmark |
| GET | `/api/my-accelerators` | Yes | Signed-in user's bookmarks |
| POST | `/api/admin/accelerators` | Admin | Add/update an accelerator |

## Resources & Hackathons

| Method | Path |
|---|---|
| GET | `/api/resources` |
| POST | `/api/resources/fetch` |
| GET | `/api/hackathons` |
| POST | `/api/hackathons/fetch` |

## Domain Projects, Students & Groups

Used by the `domain-projects.html` page and admin dashboard for
project-based student group management.

| Method | Path |
|---|---|
| GET | `/api/domain-projects` |
| GET, POST | `/api/projects` |
| DELETE, PUT | `/api/projects/<int:project_id>` |
| POST | `/api/projects/bulk-delete` |
| POST | `/api/projects/bulk-upload` |
| GET, POST | `/api/students` |
| DELETE, PUT | `/api/students/<reg_no>` |
| POST | `/api/students/bulk-delete` |
| POST | `/api/students/bulk-upload` |
| GET | `/api/groups/<group_id>` |
| POST | `/api/groups/<group_id>/join` |
| POST | `/api/groups/create` |
| POST | `/api/groups/bulk-upload` |
| GET | `/api/my-groups` |
| GET | `/api/admin/groups` |

## Admin

| Method | Path |
|---|---|
| GET | `/api/admin/users` |
| GET | `/api/admin/user-updates` |
| POST | `/api/admin/promote/<email>` |
| POST | `/api/admin/demote/<email>` |
| GET | `/api/admin/locations` |
| GET | `/api/admin/location-stats/<location>` |
| GET | `/api/admin/location-users/<location>` |
| GET | `/api/admin/location-engagement/<location>` |

## Analytics, Health & Diagnostics

| Method | Path |
|---|---|
| GET | `/api/health` |
| GET | `/api/analytics` |
| GET | `/api/stats` |
| GET | `/api/db-info` |
| GET | `/api/cache-info` |
| DELETE | `/api/cache-clear` |
| GET | `/api/scheduler-status` |
| GET | `/api/sources` |
| GET | `/api/sources/status` |
| POST | `/api/log-event` |
| POST | `/api/test-alert` |

## Pages (non-API, HTML)

| Method | Path | Notes |
|---|---|---|
| GET | `/` | Job portal; redirects to `/login` if not signed in |
| GET | `/admin` | Admin dashboard; redirects non-admins to `/` |
| GET | `/login` | Sign-in page |
| GET | `/domain-projects.html` | Requires sign-in |
| GET | `/list-opportunities.html` | Requires sign-in |
| GET | `/USER_GUIDE.html` | |
| GET | `/templates/students.csv`, `/templates/projects.csv`, `/templates/groups.csv` | Bulk-upload CSV templates |

## Known redundancy that was investigated and kept, not removed

A prior cleanup pass considered removing `/api/ats-score`, `/api/opportunities`,
and `/api/fetch` as "duplicates" of `/api/match-resume` and `/api/jobs`. All
three turned out to be real, separately-consumed features on inspection:
`/api/opportunities` serves a different page with different data,
`/api/ats-score` has dedicated test coverage, and `/api/fetch` is the live
"Fetch Overall Jobs" button in `index.html`. None were removed. `/api/scrape`,
also on that list, never existed at all. Don't repeat the removal without
re-verifying frontend usage and test coverage per-endpoint first.
