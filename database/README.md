# MathMind AI — Database Setup

## Steps

1. Go to your **Supabase Dashboard → SQL Editor**
2. Run the scripts **in order**:
   - `01_schema.sql` — creates all 6 tables + triggers
   - `02_rls.sql` — enables Row Level Security
   - `03_seed.sql` — inserts 5 badge definitions

## Tables Created

| Table | Purpose |
|-------|---------|
| `profiles` | Student grade + streak (extends auth.users) |
| `sessions` | One row per tutor session |
| `practice_attempts` | Practice problem responses |
| `test_results` | Mini-test scores and pass/fail |
| `badges` | Badge definitions |
| `student_badges` | Badges earned by each student |

## Notes

- **RLS is enabled** — students can only read/write their own data
- **Service role key** used by FastAPI backend bypasses RLS (server-side only — never expose to client)
- **Auto-trigger** creates a `profiles` row (grade=8 default) on every new signup
- Student must update their grade in the app after signup
