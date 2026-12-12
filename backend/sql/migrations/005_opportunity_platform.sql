-- Additive platform storage. Apply through scripts.migrate after inspecting target.
-- Legacy card decisions/completions remain authoritative for the course metric.
begin;
set local lock_timeout = '5s';

create table if not exists users (
  id uuid primary key default gen_random_uuid(),
  email text unique,
  email_verified boolean not null default false,
  password_hash text,
  google_sub text unique,
  created_at timestamptz not null default clock_timestamp(),
  context_version bigint not null default 1,
  preferences jsonb not null default '{}',
  inferred jsonb not null default '[]',
  notification_preferences jsonb not null default '{}',
  onboarding_complete boolean not null default false,
  last_ranked_version bigint,
  last_notified_at timestamptz,
  unsubscribe_hash text not null unique,
  check (password_hash is not null or google_sub is not null)
);
create table if not exists account_sessions (
  token_hash text primary key,
  user_id uuid not null references users(id) on delete cascade,
  created_at timestamptz not null default clock_timestamp(),
  expires_at timestamptz not null
);
create index if not exists account_sessions_user_idx on account_sessions(user_id);
create table if not exists account_challenges (
  token_hash text primary key,
  user_id uuid references users(id) on delete cascade,
  purpose text not null check (purpose in ('verify_email','reset_password','google_login','gmail_sender')),
  payload jsonb not null default '{}',
  expires_at timestamptz not null,
  created_at timestamptz not null default clock_timestamp()
);
create table if not exists auth_limits (
  key_hash text primary key,
  window_start timestamptz not null default clock_timestamp(),
  attempts int not null default 1
);
-- No historical browser IDs are reassigned or merged automatically.
create table if not exists account_metric_identities (
  user_id uuid primary key references users(id) on delete cascade,
  anonymous_id text not null unique,
  created_at timestamptz not null default clock_timestamp()
);

create table if not exists sources (
  id text primary key,
  name text not null,
  url text not null,
  official_url text not null,
  connector text not null,
  categories jsonb not null,
  allowed_hosts jsonb not null,
  enabled boolean not null default false,
  status text not null default 'unchecked' check (status in ('unchecked','ok','partial','blocked','unsupported','error','disabled')),
  interval_seconds int not null default 21600 check (interval_seconds >= 3600),
  next_fetch_at timestamptz not null default clock_timestamp(),
  last_success_at timestamptz,
  last_attempt_at timestamptz,
  last_error text,
  failures int not null default 0,
  cursor jsonb not null default '{}',
  etag text,
  last_modified text,
  fetched_count int not null default 0
);
create table if not exists opportunities (
  id uuid primary key default gen_random_uuid(),
  canonical_url text not null unique,
  category text not null check (category in ('job','internship','course','hackathon')),
  data jsonb not null,
  content_hash text not null,
  status text not null default 'draft' check (status in ('draft','published','review','expired','rejected')),
  authority text not null default 'review' check (authority in ('structured_source','curator','review')),
  first_seen_at timestamptz not null default clock_timestamp(),
  last_seen_at timestamptz not null default clock_timestamp(),
  updated_at timestamptz not null default clock_timestamp(),
  deadline date,
  published_date date,
  approved_at timestamptz,
  revision int not null default 1
);
create index if not exists opportunities_feed_idx on opportunities(status,category,last_seen_at desc);
create table if not exists opportunity_evidence (
  id uuid primary key default gen_random_uuid(),
  opportunity_id uuid not null references opportunities(id) on delete cascade,
  source_id text not null references sources(id),
  external_id text not null,
  url text not null,
  content_hash text not null,
  text text not null,
  parsing_version text not null,
  fetched_at timestamptz not null default clock_timestamp(),
  first_seen_at timestamptz not null default clock_timestamp(),
  last_seen_at timestamptz not null default clock_timestamp(),
  unique (source_id,external_id)
);
create table if not exists feedback_events (
  id uuid primary key,
  user_id uuid not null references users(id) on delete cascade,
  opportunity_id uuid not null references opportunities(id),
  action text not null check (action in ('save','unsave','dismiss','restore','open_original','helpful','not_helpful')),
  reason text check (reason in ('not_my_field','not_eligible','hours','pay','not_interested','other')),
  occurred_at timestamptz not null default clock_timestamp(),
  context_version bigint not null
);
create index if not exists feedback_user_idx on feedback_events(user_id,occurred_at desc);
create table if not exists user_opportunities (
  user_id uuid not null references users(id) on delete cascade,
  opportunity_id uuid not null references opportunities(id),
  saved boolean not null default false,
  dismissed boolean not null default false,
  opened_at timestamptz,
  updated_at timestamptz not null default clock_timestamp(),
  primary key (user_id,opportunity_id)
);
create table if not exists jobs (
  id uuid primary key default gen_random_uuid(),
  kind text not null check (kind in ('collect','extract','rank','notify','email','maintenance')),
  dedupe_key text not null unique,
  payload jsonb not null default '{}',
  state text not null default 'pending' check (state in ('pending','running','succeeded','failed','deferred')),
  run_after timestamptz not null default clock_timestamp(),
  lease_until timestamptz,
  lease_owner uuid,
  attempts int not null default 0,
  checkpoint jsonb not null default '{}',
  last_error text,
  created_at timestamptz not null default clock_timestamp(),
  finished_at timestamptz
);
create index if not exists jobs_due_idx on jobs(state,run_after);
create table if not exists worker_heartbeats (
  id text primary key,
  last_started_at timestamptz,
  last_success_at timestamptz,
  next_scan_at timestamptz,
  last_error text
);
create table if not exists ai_cache (
  cache_key text primary key,
  role text not null,
  prompt_version text not null,
  model text not null,
  result jsonb not null,
  created_at timestamptz not null default clock_timestamp()
);
create table if not exists ai_usage (
  day date primary key,
  requests int not null default 0,
  reserved_tokens int not null default 0,
  actual_tokens int not null default 0,
  blocked_until timestamptz,
  last_request_at timestamptz
);
create table if not exists runtime_runs (
  id uuid primary key default gen_random_uuid(),
  job_id uuid references jobs(id),
  source_id text,
  opportunity_id uuid references opportunities(id) on delete set null,
  user_id uuid references users(id) on delete cascade,
  context_version bigint,
  role text not null,
  prompt_version text,
  model text,
  status text not null,
  usage_tokens int,
  error_category text,
  created_at timestamptz not null default clock_timestamp()
);
create table if not exists notifications (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references users(id) on delete cascade,
  opportunity_id uuid not null references opportunities(id),
  title text not null,
  body text not null,
  score int not null,
  read_at timestamptz,
  created_at timestamptz not null default clock_timestamp(),
  unique (user_id,opportunity_id)
);
create table if not exists email_outbox (
  id uuid primary key default gen_random_uuid(),
  user_id uuid references users(id) on delete cascade,
  notification_id uuid references notifications(id) on delete cascade,
  purpose text not null check (purpose in ('match','verify_email','reset_password','test')),
  dedupe_key text not null unique,
  payload jsonb not null default '{}',
  state text not null default 'pending' check (state in ('pending','sending','accepted','uncertain','failed','cancelled')),
  provider_id text,
  attempts int not null default 0,
  last_error text,
  next_attempt_at timestamptz not null default clock_timestamp(),
  accepted_at timestamptz,
  created_at timestamptz not null default clock_timestamp()
);
create index if not exists email_outbox_due_idx on email_outbox(state,next_attempt_at);
create table if not exists provider_connections (
  id text primary key,
  encrypted_refresh_token text not null,
  scopes text not null,
  state text not null default 'connected',
  updated_at timestamptz not null default clock_timestamp()
);
create table if not exists admin_audit (
  id uuid primary key default gen_random_uuid(),
  action text not null,
  object_id text not null,
  created_at timestamptz not null default clock_timestamp()
);
commit;
