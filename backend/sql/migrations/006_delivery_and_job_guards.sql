-- Additive delivery timestamps and queue-level concurrency invariants.
begin;
set local lock_timeout = '5s';
alter table email_outbox add column if not exists sending_started_at timestamptz;
create unique index if not exists jobs_one_active_collection
  on jobs ((payload->>'source_id'))
  where kind='collect' and state in ('pending','running','deferred');
create unique index if not exists jobs_one_active_delivery
  on jobs ((payload->>'outbox_id'))
  where kind='email' and state in ('pending','running','deferred');
commit;
