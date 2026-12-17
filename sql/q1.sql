-- Подбор свободных ячеек для размещения паллеты
-- по температурному режиму и допустимой нагрузке
SELECT c.address, z.name AS zone, c.tier,
       c.max_weight_kg AS max_kg,
       round(s.pallet_qty * s.unit_weight_kg + 25, 1) AS pallet_kg
FROM receipt r
JOIN receipt_line rl ON rl.receipt_id = r.receipt_id
JOIN sku s ON s.sku_id = rl.sku_id
JOIN zone z ON z.temp_mode = s.temp_mode AND z.zone_type = 'хранение'
JOIN cell c ON c.zone_id = z.zone_id AND NOT c.is_blocked
WHERE r.receipt_no = 'ПР-2612-0001'
  AND c.max_weight_kg >= s.pallet_qty * s.unit_weight_kg + 25
  AND NOT EXISTS (SELECT 1 FROM pallet p WHERE p.cell_id = c.cell_id
                  AND p.status IN ('на хранении', 'карантин'))
ORDER BY c.tier, c.address;
