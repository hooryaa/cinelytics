{{
    config(
        materialized='table',
        schema='mart'
    )
}}

select
    row_number() over (order by tmdb_id) as movie_sk,
    tmdb_id,
    imdb_id,
    title,
    original_title,
    release_date,
    runtime,
    language,
    original_language,
    director,
    current_timestamp as loaded_at
from {{ ref('stg_movies') }}
where tmdb_id is not null
