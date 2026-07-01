select tmdb_id, title, worldwide_revenue, vote_count
from {{ ref('fact_box_office') }}
where worldwide_revenue = 0
  and vote_count > 1000
  and release_date < current_date - interval '1 year'
