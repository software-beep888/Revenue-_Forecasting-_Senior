select
    client_id,
    subscription_tier,
    monthly_rev,
    client_since_days,
    last_login_days_ago,
    support_interactions,
    feature_usage_score,
    payment_status,
    contract_renewal_days
from {{ source('raw', 'raw_client_activity') }}