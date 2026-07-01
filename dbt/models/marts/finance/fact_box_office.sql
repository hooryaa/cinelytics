{{
    config(
        materialized='incremental',
        schema='mart',
        unique_key='tmdb_id',
        on_schema_change='sync_all_columns'
    )
}}

with source_data as (
    select * from {{ ref('int_movie_financials') }}
), dim_movie as (
    select tmdb_id, movie_sk from {{ ref('dim_movie') }}
), dim_date as (
    select full_date, date_key from {{ ref('dim_date') }}
)

select
    dm.movie_sk,
    s.tmdb_id,
    s.imdb_id,
    s.title,
    dd.date_key as release_date_key,
    s.release_date,
    s.budget as production_budget,
    s.revenue as worldwide_revenue,
    s.marketing_budget_est,
    s.total_cost_est,
    (s.revenue - s.total_cost_est) as gross_profit,
    case when s.total_cost_est > 0 then round((s.revenue - s.total_cost_est)::numeric / s.total_cost_est * 100, 2) else null end as roi_pct,
    s.vote_average,
    s.vote_count,
    s.popularity as popularity_score,
    current_timestamp as loaded_at,
    'dbt' as source_system
from source_data s
left join dim_movie dm on s.tmdb_id = dm.tmdb_id
left join dim_date dd on s.release_date = dd.full_date

{% if is_incremental() %}
where s.tmdb_id not in (select tmdb_id from {{ this }})
{% endif %}
