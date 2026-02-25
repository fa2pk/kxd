select
  toDate(event_time) as day,
  event_type,
  source,
  user_id
from dwh.user_events
