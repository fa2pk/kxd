select
  day,
  count(*) as events_count,
  uniqExact(user_id) as active_users
from {{ ref('stg_user_events') }}
group by day
