-- Подбор свободного собственного транспорта под заявку ЗП-2611-007
SELECT t.reg_number AS полуприцеп, bt.name AS кузов,
       t.capacity_kg AS грузоподъёмность, t.volume_m3 AS объём
FROM cargo_order o
JOIN trailer t   ON t.body_type_id = o.body_type_id
                AND t.capacity_kg >= o.weight_kg
                AND t.volume_m3  >= COALESCE(o.volume_m3, 0)
                AND t.is_active
JOIN body_type bt ON bt.body_type_id = t.body_type_id
WHERE o.order_number = 'ЗП-2611-007'
  AND NOT EXISTS (SELECT 1 FROM trip tr
                  WHERE tr.trailer_id = t.trailer_id
                    AND tr.status NOT IN ('завершён','отменён'))
ORDER BY t.capacity_kg - o.weight_kg;
