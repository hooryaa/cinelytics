{{
    config(
        materialized='table',
        schema='mart'
    )
}}

with studios as (
    select tmdb_id, unnest(coalesce(production_companies, array[]::text[])) as studio
    from {{ ref('stg_movies') }}
    where production_companies is not null
)

select
    row_number() over (order by studio) as studio_sk,
    studio as studio_name,
    count(distinct tmdb_id) as movie_count,
    sum(coalesce(revenue, 0)) as total_revenue,
    current_timestamp as loaded_at,
    tmdb_id
from studios
group by studio, tmdb_id
order by total_revenue desc
