{{
    config(
        materialized='table',
        schema='mart'
    )
}}

with distinct_dates as (
    select distinct release_date
    from {{ ref('stg_movies') }}
    where release_date is not null
)

select
    row_number() over (order by release_date) as date_key,
    release_date as full_date,
    extract(isodow from release_date)::smallint as day_of_week,
    extract(month from release_date)::smallint as month_number,
    initcap(to_char(release_date, 'Month')) as month_name,
    extract(quarter from release_date)::smallint as quarter,
    extract(year from release_date)::smallint as year,
    (extract(dow from release_date)::int in (0, 6))::boolean as is_weekend,
    case
        when extract(month from release_date) in (12, 1, 2) then 'Winter'
        when extract(month from release_date) in (3, 4, 5) then 'Spring'
        when extract(month from release_date) in (6, 7, 8) then 'Summer'
        else 'Fall'
    end as season,
    (extract(year from release_date)::int / 10)::int * 10 as decade,
    extract(year from release_date)::int - case when extract(month from release_date) >= 7 then 0 else 1 end as fiscal_year
from distinct_dates
order by release_date
