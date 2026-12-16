-- Additive presentation/delivery metadata. Existing notifications remain visible.
alter table users add column if not exists locale text not null default 'ka'
    check (locale in ('ka', 'en'));
alter table notifications add column if not exists available_at timestamptz not null default clock_timestamp();
alter table notifications add column if not exists cancelled_at timestamptz;
create index if not exists notifications_delivery_idx
    on notifications(user_id, available_at desc, id) where cancelled_at is null;
