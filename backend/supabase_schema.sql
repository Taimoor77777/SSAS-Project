-- Run this once in Supabase: SQL Editor → New query → Run.
-- Enables PostgREST joins used in Python (scores → sessions).

create table if not exists public.students (
    id text primary key,
    name text not null,
    email text,
    baseline text,
    created_at timestamptz not null default now()
);

create table if not exists public.sessions (
    session_id text primary key,
    date text not null,
    type text,
    notes text
);

create table if not exists public.scores (
    score_id bigint generated always as identity primary key,
    student_id text references public.students (id) on delete cascade,
    session_id text references public.sessions (session_id) on delete cascade,
    raw_remark text,
    signals text,
    communication double precision,
    teamwork double precision,
    adaptability double precision,
    leadership double precision,
    emotional_intelligence double precision,
    critical_thinking double precision,
    creative_thinking double precision,
    overall double precision,
    scored_at timestamptz not null default now()
);

alter table public.students enable row level security;
alter table public.sessions enable row level security;
alter table public.scores enable row level security;

-- Backend uses the service role key and bypasses RLS. If you use the anon key
-- from a browser, add policies here instead.
