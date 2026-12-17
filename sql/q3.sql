-- Начисление платы за хранение за ноябрь 2026 г.
WITH pd AS (
  SELECT s.client_id,
         greatest(0, least(coalesce(p.shipped_at::date, DATE '2026-12-01'),
                           DATE '2026-12-01')
                     - greatest(p.placed_at::date, DATE '2026-11-01'))
           AS days
  FROM pallet p JOIN sku s ON s.sku_id = p.sku_id
  WHERE p.placed_at IS NOT NULL)
SELECT cl.name AS client, sum(pd.days) AS pallet_days,
       t.price AS tariff, sum(pd.days) * t.price AS amount_rub
FROM pd
JOIN client cl ON cl.client_id = pd.client_id
JOIN tariff t ON t.client_id = cl.client_id AND t.service = 'хранение'
GROUP BY cl.name, t.price
ORDER BY amount_rub DESC;
