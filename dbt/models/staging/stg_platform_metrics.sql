select
    date,
    platform_uptime,
    page_load_time_ms,
    api_response_time_ms,
    active_users,
    support_tickets,
    feature_adoption_rate
from {{ source('raw', 'raw_platform_metrics') }}