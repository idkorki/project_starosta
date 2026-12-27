-- Рейсы в пути с риском нарушения срока доставки (ETA позже срока)
SELECT o.order_number AS заявка, c.name AS клиент,
       d.full_name AS водитель,
       to_char(o.deliver_by,'DD.MM HH24:MI') AS срок,
       to_char(tr.eta,'DD.MM HH24:MI')        AS прогноз,
       tr.eta - o.deliver_by                  AS опоздание
FROM trip tr
JOIN cargo_order o ON o.order_id = tr.order_id
JOIN client c      ON c.client_id = o.client_id
LEFT JOIN driver d ON d.driver_id = tr.driver_id
WHERE tr.status = 'в пути' AND tr.eta > o.deliver_by
ORDER BY опоздание DESC;
