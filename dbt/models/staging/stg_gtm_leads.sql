select
    date,
    lead_id,
    lead_source,
    lead_to_trial_days,
    trial_to_paid_days,
    is_paid_conversion,
    acv,
    marketing_channel,
    sales_owner,
    deal_stage
from {{ source('raw', 'raw_gtm_leads') }}