-- Показатели работы склада за ноябрь 2026 г.
SELECT
  (SELECT count(*) FROM receipt WHERE accepted_at >= '2026-11-01'
     AND accepted_at < '2026-12-01') AS receipts,
  (SELECT round(avg(extract(epoch FROM accepted_at - arrived_at)/60))
     FROM receipt WHERE accepted_at >= '2026-11-01'
     AND accepted_at < '2026-12-01') AS avg_accept_min,
  (SELECT round(100.0 * count(*) FILTER (WHERE shipped_at <= ship_by)
     / count(*), 1) FROM shipment WHERE status = 'отгружена')
     AS on_time_pct,
  (SELECT round(100.0 * count(*) FILTER (WHERE EXISTS (
       SELECT 1 FROM pallet p WHERE p.cell_id = c.cell_id
       AND p.status IN ('на хранении','карантин'))) / count(*), 1)
     FROM cell c JOIN zone z USING (zone_id)
     WHERE z.zone_type = 'хранение') AS cells_used_pct;
