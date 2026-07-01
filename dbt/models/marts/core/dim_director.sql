{{
    config(
        materialized='table',
        schema='mart'
    )
}}

select
    row_number() over (order by coalesce(director, '')) as director_sk,
    coalesce(director, '') as director,
    count(*) as movie_count,
    avg(coalesce(revenue, 0)) as avg_revenue,
    current_timestamp as loaded_at,
    tmdb_id
from {{ ref('stg_movies') }}
where director is not null
group by director, tmdb_id
order by avg_revenue desc
