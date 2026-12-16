-- Additive backend phase. Existing account data and course tables are preserved.
set local lock_timeout = '5s';

create table cv_documents (
  user_id uuid primary key references users(id) on delete cascade,
  id uuid not null unique default gen_random_uuid(),
  content_hash text not null,
  media_type text not null check (media_type in ('application/pdf','application/vnd.openxmlformats-officedocument.wordprocessingml.document')),
  byte_size integer not null check (byte_size between 1 and 5242880),
  status text not null check (status in ('processing','ready','failed')),
  encrypted_text text,
  professional_facts jsonb not null default '{}',
  error_category text,
  uploaded_at timestamptz not null default clock_timestamp(),
  processed_at timestamptz
);
alter table feedback_events add column notes text check (length(notes)<=1000);
alter table feedback_events add column vacancy_context jsonb not null default '{}';
alter table feedback_events drop constraint feedback_events_reason_check;
alter table feedback_events add constraint feedback_events_reason_check check (reason in
 ('not_my_field','not_eligible','hours','pay','not_interested','other','position','industry','location','workplace','experience'));

create table search_runs (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references users(id) on delete cascade,
  context_version bigint not null,
  status text not null default 'processing' check (status in ('processing','completed','partial','failed')),
  result_count integer not null default 0,
  metadata jsonb not null default '{}',
  created_at timestamptz not null default clock_timestamp(),
  completed_at timestamptz
);
create index search_runs_user_idx on search_runs(user_id,created_at desc);
create table recommendation_results (
  user_id uuid not null references users(id) on delete cascade,
  opportunity_id uuid not null references opportunities(id) on delete cascade,
  context_version bigint not null,
  revision integer not null,
  result jsonb not null,
  evaluated_at timestamptz not null default clock_timestamp(),
  primary key(user_id,opportunity_id,context_version,revision)
);
create index recommendation_opportunity_idx on recommendation_results(opportunity_id);
create table vacancy_summaries (
  opportunity_id uuid not null references opportunities(id) on delete cascade,
  revision integer not null,
  language text not null check (language in ('ka','en')),
  status text not null check (status in ('pending','ready','deferred','failed')),
  result jsonb,
  error_category text,
  updated_at timestamptz not null default clock_timestamp(),
  primary key(opportunity_id,revision,language)
);
alter table jobs drop constraint jobs_kind_check;
alter table jobs add constraint jobs_kind_check check (kind in ('collect','extract','rank','notify','email','maintenance','summary'));
alter table sources add column use_default_interval boolean not null default false;
-- Only migrate the historical default; retain individually customized intervals.
update sources set use_default_interval=true, interval_seconds=7200,
 next_fetch_at=least(next_fetch_at,clock_timestamp()+interval '2 hours') where interval_seconds=21600;
alter table sources alter column interval_seconds set default 7200;
alter table opportunity_evidence add column availability text not null default 'unknown'
    check (availability in ('unknown','reachable','unavailable'));
alter table opportunity_evidence add column availability_checked_at timestamptz;
create index opportunity_evidence_opportunity_idx on opportunity_evidence(opportunity_id);
create index notifications_opportunity_idx on notifications(opportunity_id);
create index email_outbox_user_idx on email_outbox(user_id,created_at desc);
create index runtime_runs_user_idx on runtime_runs(user_id,created_at desc);
