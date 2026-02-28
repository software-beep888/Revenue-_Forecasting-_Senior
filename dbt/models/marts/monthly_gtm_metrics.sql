with leads as (
    select * from {{ ref('stg_gtm_leads') }}
),
monthly as (
    select
        date_trunc('month', date) as month,
        count(*) as total_leads,
        count(case when lead_to_trial_days is not null then 1 end) as trials,
        count(case when is_paid_conversion then 1 end) as paid_conversions,
        sum(case when is_paid_conversion then acv else 0 end) as total_acv,
        avg(lead_to_trial_days) as avg_days_to_trial,
        avg(trial_to_paid_days) as avg_days_to_paid
    from leads
    group by 1
)
select
    month,
    total_leads,
    trials,
    paid_conversions,
    total_acv,
    round(100.0 * trials / nullif(total_leads,0), 2) as lead_to_trial_rate,
    round(100.0 * paid_conversions / nullif(trials,0), 2) as trial_to_paid_rate,
    round(avg_days_to_trial, 1) as avg_days_to_trial,
    round(avg_days_to_paid, 1) as avg_days_to_paid
from monthly
order by month desc