-- Take the inflation figures into the database, after src/agree.py has let them in. Run it as often as you like.
-- The whole list every time, because the Bureau sometimes works out old months again.
BEGIN;
DELETE FROM inflation;

-- INCLUDE NULLS, so that a month without a figure is not left out in silence.
-- LEFT JOIN, so that a heading which nobody has explained yet gives a blank basket.
-- The table refuses a blank, says in which column it is, and then nothing is changed.
INSERT INTO inflation
SELECT make_date(u.tyear, u.tmonth, 1), s.basket, s.compared_with, u.percent
FROM (FROM 'work/cbn_inflation.parquet'
      UNPIVOT INCLUDE NULLS (percent FOR published_as IN (COLUMNS(* EXCLUDE (id, tyear, tmonth, period))))) AS u
LEFT JOIN inflation_series AS s ON s.published_as = u.published_as;

COMMIT;
