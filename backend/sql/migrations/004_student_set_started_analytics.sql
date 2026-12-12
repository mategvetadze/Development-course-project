-- Allow the durable outbox to deliver the first successful student set start.
begin;
set local lock_timeout = '5s';
alter table analytics_outbox drop constraint analytics_outbox_event_check;
alter table analytics_outbox add constraint analytics_outbox_event_check check (event in
  ('curator_publishes_card_set', 'student_starts_card_set', 'student_decides_card', 'student_completes_card_set')
);
commit;
