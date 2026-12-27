-- Заявки, готовые к выставлению счёта: ЭТрН подписана, счёта нет
SELECT o.order_number AS заявка, c.name AS клиент, o.price AS сумма,
       d.doc_number AS этрн,
       to_char(d.consignee_signed_at,'DD.MM.YYYY') AS подписана
FROM cargo_order o
JOIN client c        ON c.client_id = o.client_id
JOIN trip tr         ON tr.order_id = o.order_id
JOIN transport_doc d ON d.trip_id = tr.trip_id
LEFT JOIN invoice i  ON i.order_id = o.order_id
WHERE d.status = 'подписан' AND i.invoice_id IS NULL
ORDER BY d.consignee_signed_at;
