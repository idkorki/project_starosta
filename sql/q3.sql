-- KPI отдела логистики за ноябрь 2026 г.
SELECT count(*)                                         AS рейсов_завершено,
       round(100.0 * count(*) FILTER
             (WHERE tr.actual_arrival <= o.deliver_by)
             / count(*), 1)                             AS доля_в_срок_проц,
       sum(tr.distance_km)                              AS пробег_км,
       sum(o.price)                                     AS выручка_руб,
       round(avg(o.price / tr.distance_km), 2)          AS ставка_руб_км
FROM trip tr
JOIN cargo_order o ON o.order_id = tr.order_id
WHERE tr.status = 'завершён'
  AND tr.actual_arrival >= '2026-11-01'
  AND tr.actual_arrival <  '2026-12-01';
