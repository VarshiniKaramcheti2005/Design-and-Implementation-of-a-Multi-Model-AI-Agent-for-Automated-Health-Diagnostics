-- Minimal schema for storing report runs.
-- Run in Supabase SQL editor.

create table if not exists reports (
  id uuid primary key default gen_random_uuid(),
  user_id uuid,
  created_at timestamp with time zone default now(),
  filename text,
  mime_type text,
  storage_path text,
  meta jsonb
);

create table if not exists extractions (
  id uuid primary key default gen_random_uuid(),
  report_id uuid references reports(id) on delete cascade,
  created_at timestamp with time zone default now(),
  parameters jsonb,
  issues jsonb,
  raw_text_preview text
);

create table if not exists model_outputs (
  id uuid primary key default gen_random_uuid(),
  report_id uuid references reports(id) on delete cascade,
  created_at timestamp with time zone default now(),
  model1 jsonb,
  model2 jsonb,
  model3 jsonb,
  synthesis jsonb,
  llm_repair jsonb
);
