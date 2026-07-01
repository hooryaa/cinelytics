{{
    config(
        materialized='ephemeral'
    )
}}

select
    tmdb_id,
    imdb_id,
    title,
    release_date,
    budget,
    revenue,
    vote_average,
    vote_count,
    popularity,
    case when budget > 0 then round((revenue::numeric - budget) / budget * 100, 2) else null end as roi_pct,
    case when budget > 0 then round(budget * 0.5)::bigint else null end as marketing_budget_est,
    case when budget > 0 then round(budget * 1.5)::bigint else null end as total_cost_est
from {{ ref('stg_movies') }}
where title is not null
