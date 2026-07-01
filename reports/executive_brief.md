# Executive Brief

Generated: 2026-06-28T18:18:19.313536

Total insights: 9

---

### Analyzer DataQualityAnalyzer failed
**Category:** system  
**Severity:** WARNING  
**Confidence:** 0.0%  

column f.tmdb_id does not exist
LINE 1: ...t.fact_box_office f LEFT JOIN mart.dim_movie m ON f.tmdb_id ...
                                                             ^
HINT:  Perhaps you meant to reference the column "m.tmdb_id".


**Why it matters:**
Analyzer failure may hide insights.

**Supporting metrics:**

---

### Analyzer RevenueAnalyzer failed
**Category:** system  
**Severity:** WARNING  
**Confidence:** 0.0%  

column f.tmdb_id does not exist
LINE 1: ...t.fact_box_office f LEFT JOIN mart.dim_movie m ON f.tmdb_id ...
                                                             ^
HINT:  Perhaps you meant to reference the column "m.tmdb_id".


**Why it matters:**
Analyzer failure may hide insights.

**Supporting metrics:**

---

### Analyzer StudiosAnalyzer failed
**Category:** system  
**Severity:** WARNING  
**Confidence:** 0.0%  

relation "mart.dim_studio" does not exist
LINE 1: ...s, f.worldwide_revenue as revenue, s.tmdb_id FROM mart.dim_s...
                                                             ^


**Why it matters:**
Analyzer failure may hide insights.

**Supporting metrics:**

---

### Analyzer DirectorsAnalyzer failed
**Category:** system  
**Severity:** WARNING  
**Confidence:** 0.0%  

relation "mart.dim_director" does not exist
LINE 1: ...r, f.worldwide_revenue as revenue, d.tmdb_id FROM mart.dim_d...
                                                             ^


**Why it matters:**
Analyzer failure may hide insights.

**Supporting metrics:**

---

### Analyzer GenresAnalyzer failed
**Category:** system  
**Severity:** WARNING  
**Confidence:** 0.0%  

relation "mart.fact_movie_genre" does not exist
LINE 1: SELECT genre as genres FROM mart.fact_movie_genre
                                    ^


**Why it matters:**
Analyzer failure may hide insights.

**Supporting metrics:**

---

### Analyzer RatingsAnalyzer failed
**Category:** system  
**Severity:** WARNING  
**Confidence:** 0.0%  

column f.tmdb_id does not exist
LINE 1: ...t.fact_box_office f LEFT JOIN mart.dim_movie m ON f.tmdb_id ...
                                                             ^
HINT:  Perhaps you meant to reference the column "m.tmdb_id".


**Why it matters:**
Analyzer failure may hide insights.

**Supporting metrics:**

---

### Analyzer TrendAnalyzer failed
**Category:** system  
**Severity:** WARNING  
**Confidence:** 0.0%  

column f.release_date does not exist
LINE 1: SELECT EXTRACT(YEAR FROM f.release_date) as release_year, f....
                                 ^


**Why it matters:**
Analyzer failure may hide insights.

**Supporting metrics:**

---

### Analyzer CorrelationAnalyzer failed
**Category:** system  
**Severity:** WARNING  
**Confidence:** 0.0%  

column f.tmdb_id does not exist
LINE 1: ...t.fact_box_office f LEFT JOIN mart.dim_movie m ON f.tmdb_id ...
                                                             ^
HINT:  Perhaps you meant to reference the column "m.tmdb_id".


**Why it matters:**
Analyzer failure may hide insights.

**Supporting metrics:**

---

### Analyzer AnomalyAnalyzer failed
**Category:** system  
**Severity:** WARNING  
**Confidence:** 0.0%  

column f.tmdb_id does not exist
LINE 1: ...t.fact_box_office f LEFT JOIN mart.dim_movie m ON f.tmdb_id ...
                                                             ^
HINT:  Perhaps you meant to reference the column "m.tmdb_id".


**Why it matters:**
Analyzer failure may hide insights.

**Supporting metrics:**

---
