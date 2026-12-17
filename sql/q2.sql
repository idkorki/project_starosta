-- Подбор паллет к отгрузке по правилу FEFO
SELECT sh.shipment_no, s.article, p.sscc, c.address, p.batch,
       p.best_before, p.qty,
       sum(p.qty) OVER (PARTITION BY s.sku_id
                        ORDER BY p.best_before, p.pallet_id) AS cum_qty,
       sl.qty_ordered
FROM shipment sh
JOIN shipment_line sl ON sl.shipment_id = sh.shipment_id
JOIN sku s ON s.sku_id = sl.sku_id
JOIN pallet p ON p.sku_id = s.sku_id AND p.status = 'на хранении'
JOIN cell c ON c.cell_id = p.cell_id
WHERE sh.shipment_no = 'ОТ-2612-0005'
ORDER BY s.article, p.best_before;
