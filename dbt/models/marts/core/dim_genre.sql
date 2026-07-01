{{
    config(
        materialized='table',
        schema='mart'
    )
}}

with genres as (
    select tmdb_id, unnest(coalesce(genres, array[]::text[])) as genre
    from {{ ref('stg_movies') }}
    where genres is not null
)

select
    row_number() over (order by genre) as genre_sk,
    genre as genre_name,
    count(distinct tmdb_id) as movie_count,
    current_timestamp as loaded_at
from genres
group by genre
order by movie_count desc
