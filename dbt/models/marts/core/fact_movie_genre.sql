{{
    config(
        materialized='table',
        schema='mart'
    )
}}

with movie_genres as (
    select tmdb_id, genre
    from {{ ref('stg_movies') }}
    cross join unnest(genres) as genre
    where genres is not null
)

select
    mg.tmdb_id,
    mg.genre,
    fb.worldwide_revenue
from movie_genres mg
left join {{ ref('fact_box_office') }} fb on mg.tmdb_id = fb.tmdb_id
