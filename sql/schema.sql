-- Схема БД информационной системы управления складом
-- ответственного хранения (WMS)
CREATE TABLE client (
    client_id      SERIAL PRIMARY KEY,
    name           VARCHAR(200) NOT NULL,
    inn            VARCHAR(12)  NOT NULL UNIQUE
                   CHECK (inn ~ '^[0-9]{10}([0-9]{2})?$'),
    contract_no    VARCHAR(30)  NOT NULL UNIQUE,
    contract_date  DATE         NOT NULL,
    contact_person VARCHAR(150) NOT NULL,
    phone          VARCHAR(20)  NOT NULL,
    email          VARCHAR(100) NOT NULL
);
COMMENT ON TABLE client IS 'Поклажедатели (клиенты по договору хранения)';

CREATE TABLE tariff (
    tariff_id      SERIAL PRIMARY KEY,
    client_id      INTEGER NOT NULL REFERENCES client(client_id),
    service        VARCHAR(20) NOT NULL
        CHECK (service IN ('хранение','приёмка','отгрузка','маркировка')),
    unit           VARCHAR(20) NOT NULL
        CHECK (unit IN ('паллето-сутки','паллета','короб','штука')),
    price          NUMERIC(10,2) NOT NULL CHECK (price >= 0),
    valid_from     DATE NOT NULL,
    valid_to       DATE,
    CONSTRAINT chk_period CHECK (valid_to IS NULL OR valid_to > valid_from)
);
COMMENT ON TABLE tariff IS 'Тарифы клиента на складские услуги';

CREATE TABLE sku (
    sku_id         SERIAL PRIMARY KEY,
    client_id      INTEGER NOT NULL REFERENCES client(client_id),
    article        VARCHAR(40)  NOT NULL,
    name           VARCHAR(200) NOT NULL,
    barcode        VARCHAR(14),
    temp_mode      VARCHAR(10) NOT NULL DEFAULT 'обычный'
        CHECK (temp_mode IN ('обычный','холод','заморозка')),
    pallet_qty     INTEGER NOT NULL CHECK (pallet_qty > 0),
    unit_weight_kg NUMERIC(8,3) NOT NULL CHECK (unit_weight_kg > 0),
    shelf_days     INTEGER CHECK (shelf_days > 0),
    is_marked      BOOLEAN NOT NULL DEFAULT FALSE,
    UNIQUE (client_id, article)
);
COMMENT ON TABLE sku IS 'Номенклатура товаров клиента';

CREATE TABLE zone (
    zone_id        SERIAL PRIMARY KEY,
    code           VARCHAR(10)  NOT NULL UNIQUE,
    name           VARCHAR(100) NOT NULL,
    temp_mode      VARCHAR(10)  NOT NULL
        CHECK (temp_mode IN ('обычный','холод','заморозка')),
    zone_type      VARCHAR(15)  NOT NULL
        CHECK (zone_type IN ('хранение','приёмка','отгрузка','карантин'))
);
COMMENT ON TABLE zone IS 'Зоны склада';

CREATE TABLE cell (
    cell_id        SERIAL PRIMARY KEY,
    zone_id        INTEGER NOT NULL REFERENCES zone(zone_id),
    address        VARCHAR(15) NOT NULL UNIQUE,
    tier           SMALLINT NOT NULL CHECK (tier BETWEEN 0 AND 8),
    max_weight_kg  NUMERIC(7,1) NOT NULL CHECK (max_weight_kg > 0),
    is_blocked     BOOLEAN NOT NULL DEFAULT FALSE
);
COMMENT ON TABLE cell IS 'Ячейки адресного хранения (ряд-секция-ярус)';

CREATE TABLE employee (
    employee_id    SERIAL PRIMARY KEY,
    full_name      VARCHAR(150) NOT NULL,
    position       VARCHAR(60)  NOT NULL,
    badge_no       VARCHAR(10)  NOT NULL UNIQUE,
    is_active      BOOLEAN NOT NULL DEFAULT TRUE
);
COMMENT ON TABLE employee IS 'Сотрудники склада';

CREATE TABLE receipt (
    receipt_id     SERIAL PRIMARY KEY,
    receipt_no     VARCHAR(20) NOT NULL UNIQUE,
    client_id      INTEGER NOT NULL REFERENCES client(client_id),
    planned_at     TIMESTAMPTZ NOT NULL,
    arrived_at     TIMESTAMPTZ,
    accepted_at    TIMESTAMPTZ,
    vehicle_no     VARCHAR(12),
    accepted_by    INTEGER REFERENCES employee(employee_id),
    status         VARCHAR(25) NOT NULL DEFAULT 'ожидается'
        CHECK (status IN ('ожидается','на разгрузке','принята',
                          'принята с расхождениями','отменена')),
    CONSTRAINT chk_accept CHECK (accepted_at IS NULL
                                 OR accepted_at >= arrived_at)
);
COMMENT ON TABLE receipt IS 'Заявки на приёмку (уведомления о поставке)';

CREATE TABLE receipt_line (
    receipt_id     INTEGER NOT NULL
                   REFERENCES receipt(receipt_id) ON DELETE CASCADE,
    sku_id         INTEGER NOT NULL REFERENCES sku(sku_id),
    qty_planned    INTEGER NOT NULL CHECK (qty_planned > 0),
    qty_accepted   INTEGER CHECK (qty_accepted >= 0),
    PRIMARY KEY (receipt_id, sku_id)
);
COMMENT ON TABLE receipt_line IS 'Строки заявки на приёмку';

CREATE TABLE pallet (
    pallet_id      SERIAL PRIMARY KEY,
    sscc           CHAR(18) NOT NULL UNIQUE,
    receipt_id     INTEGER NOT NULL REFERENCES receipt(receipt_id),
    sku_id         INTEGER NOT NULL REFERENCES sku(sku_id),
    cell_id        INTEGER REFERENCES cell(cell_id),
    qty            INTEGER NOT NULL CHECK (qty >= 0),
    batch          VARCHAR(20),
    best_before    DATE,
    placed_at      TIMESTAMPTZ,
    shipped_at     TIMESTAMPTZ,
    status         VARCHAR(15) NOT NULL DEFAULT 'на приёмке'
        CHECK (status IN ('на приёмке','на хранении','в отборе',
                          'отгружена','карантин'))
);
COMMENT ON TABLE pallet IS 'Грузовые места (паллеты) с кодом SSCC';
CREATE UNIQUE INDEX uq_cell_busy ON pallet(cell_id)
    WHERE status IN ('на хранении','карантин');

CREATE TABLE shipment (
    shipment_id    SERIAL PRIMARY KEY,
    shipment_no    VARCHAR(20) NOT NULL UNIQUE,
    client_id      INTEGER NOT NULL REFERENCES client(client_id),
    consignee      VARCHAR(200) NOT NULL,
    created_at     TIMESTAMPTZ NOT NULL DEFAULT now(),
    ship_by        TIMESTAMPTZ NOT NULL,
    shipped_at     TIMESTAMPTZ,
    status         VARCHAR(20) NOT NULL DEFAULT 'новая'
        CHECK (status IN ('новая','в отборе','собрана',
                          'отгружена','отменена'))
);
COMMENT ON TABLE shipment IS 'Заявки на отгрузку (возврат товара)';

CREATE TABLE shipment_line (
    shipment_id    INTEGER NOT NULL
                   REFERENCES shipment(shipment_id) ON DELETE CASCADE,
    sku_id         INTEGER NOT NULL REFERENCES sku(sku_id),
    qty_ordered    INTEGER NOT NULL CHECK (qty_ordered > 0),
    qty_picked     INTEGER NOT NULL DEFAULT 0 CHECK (qty_picked >= 0),
    PRIMARY KEY (shipment_id, sku_id)
);
COMMENT ON TABLE shipment_line IS 'Строки заявки на отгрузку';

CREATE TABLE movement (
    movement_id    BIGSERIAL PRIMARY KEY,
    pallet_id      INTEGER NOT NULL REFERENCES pallet(pallet_id),
    op_type        VARCHAR(15) NOT NULL
        CHECK (op_type IN ('приёмка','размещение','перемещение',
                           'отбор','отгрузка','инвентаризация')),
    from_cell_id   INTEGER REFERENCES cell(cell_id),
    to_cell_id     INTEGER REFERENCES cell(cell_id),
    qty            INTEGER NOT NULL,
    shipment_id    INTEGER REFERENCES shipment(shipment_id),
    employee_id    INTEGER NOT NULL REFERENCES employee(employee_id),
    op_time        TIMESTAMPTZ NOT NULL DEFAULT now()
);
COMMENT ON TABLE movement IS 'Журнал складских операций (сканирование ТСД)';
CREATE INDEX idx_mov_pallet ON movement(pallet_id, op_time);

CREATE TABLE invoice (
    invoice_id     SERIAL PRIMARY KEY,
    invoice_no     VARCHAR(20) NOT NULL UNIQUE,
    client_id      INTEGER NOT NULL REFERENCES client(client_id),
    period_start   DATE NOT NULL,
    period_end     DATE NOT NULL,
    amount         NUMERIC(12,2) NOT NULL CHECK (amount >= 0),
    issued_at      DATE NOT NULL,
    paid_at        DATE,
    UNIQUE (client_id, period_start),
    CONSTRAINT chk_inv_period CHECK (period_end >= period_start)
);
COMMENT ON TABLE invoice IS 'Счета и УПД за складские услуги за период';

CREATE INDEX idx_pallet_sku ON pallet(sku_id, status);
CREATE INDEX idx_receipt_status ON receipt(status);
CREATE INDEX idx_shipment_status ON shipment(status);
