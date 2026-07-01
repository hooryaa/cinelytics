{% snapshot movies_financials %}
{{
  config(
    target_schema='snapshots',
    unique_key='tmdb_id',
    strategy='check',
    check_cols=['budget','revenue']
  )
}}

select
  (raw_payload->>'tmdb_id')::bigint as tmdb_id,
  (raw_payload->>'title')::text as title,
  NULLIF(raw_payload->>'budget','')::bigint as budget,
  NULLIF(raw_payload->>'revenue','')::bigint as revenue,
  current_timestamp as snapshot_at
from {{ source('raw','movies') }}

{% endsnapshot %}
