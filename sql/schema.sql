-- Схема БД информационной системы управления междугородними перевозками
CREATE TABLE client (
    client_id      SERIAL PRIMARY KEY,
    name           VARCHAR(200) NOT NULL,
    inn            VARCHAR(12)  NOT NULL UNIQUE
                   CHECK (inn ~ '^[0-9]{10}([0-9]{2})?$'),
    kpp            VARCHAR(9),
    contact_person VARCHAR(150) NOT NULL,
    phone          VARCHAR(20)  NOT NULL,
    email          VARCHAR(100) NOT NULL
);
COMMENT ON TABLE client IS 'Грузоотправители (заказчики перевозок)';

CREATE TABLE location (
    location_id SERIAL PRIMARY KEY,
    city        VARCHAR(100) NOT NULL,
    region      VARCHAR(100) NOT NULL,
    address     VARCHAR(255) NOT NULL,
    latitude    NUMERIC(9,6),
    longitude   NUMERIC(9,6)
);
COMMENT ON TABLE location IS 'Пункты погрузки и выгрузки';

CREATE TABLE body_type (
    body_type_id SERIAL PRIMARY KEY,
    name         VARCHAR(50) NOT NULL UNIQUE
);
COMMENT ON TABLE body_type IS
    'Справочник типов кузова (тент, рефрижератор, изотерм)';

CREATE TABLE cargo_order (
    order_id            SERIAL PRIMARY KEY,
    order_number        VARCHAR(20)  NOT NULL UNIQUE,
    client_id           INTEGER      NOT NULL REFERENCES client(client_id),
    created_at          TIMESTAMPTZ  NOT NULL DEFAULT now(),
    load_location_id    INTEGER NOT NULL REFERENCES location(location_id),
    unload_location_id  INTEGER NOT NULL REFERENCES location(location_id),
    body_type_id        INTEGER NOT NULL
                        REFERENCES body_type(body_type_id),
    load_date           DATE         NOT NULL,
    deliver_by          TIMESTAMPTZ  NOT NULL,
    cargo_name          VARCHAR(200) NOT NULL,
    weight_kg           NUMERIC(9,2) NOT NULL CHECK (weight_kg > 0),
    volume_m3           NUMERIC(6,2) CHECK (volume_m3 > 0),
    price               NUMERIC(12,2) CHECK (price >= 0),
    status              VARCHAR(20)  NOT NULL DEFAULT 'новая'
        CHECK (status IN ('новая','согласована','запланирована',
                          'в пути','доставлена','закрыта','отменена')),
    CONSTRAINT chk_points CHECK (load_location_id <> unload_location_id)
);
COMMENT ON TABLE cargo_order IS 'Заявки грузоотправителей на перевозку';
CREATE INDEX idx_order_status ON cargo_order(status);
CREATE INDEX idx_order_client ON cargo_order(client_id);

CREATE TABLE vehicle (
    vehicle_id   SERIAL PRIMARY KEY,
    reg_number   VARCHAR(12) NOT NULL UNIQUE,
    model        VARCHAR(100) NOT NULL,
    year_made    SMALLINT CHECK (year_made BETWEEN 1990 AND 2100),
    tachograph   VARCHAR(30) NOT NULL,
    is_active    BOOLEAN NOT NULL DEFAULT TRUE
);
COMMENT ON TABLE vehicle IS 'Седельные тягачи собственного парка';

CREATE TABLE trailer (
    trailer_id   SERIAL PRIMARY KEY,
    reg_number   VARCHAR(12) NOT NULL UNIQUE,
    body_type_id INTEGER NOT NULL REFERENCES body_type(body_type_id),
    capacity_kg  NUMERIC(9,2) NOT NULL CHECK (capacity_kg > 0),
    volume_m3    NUMERIC(6,2) NOT NULL CHECK (volume_m3 > 0),
    is_active    BOOLEAN NOT NULL DEFAULT TRUE
);
COMMENT ON TABLE trailer IS 'Полуприцепы собственного парка';

CREATE TABLE driver (
    driver_id      SERIAL PRIMARY KEY,
    full_name      VARCHAR(150) NOT NULL,
    license_number VARCHAR(20)  NOT NULL UNIQUE,
    license_until  DATE         NOT NULL,
    phone          VARCHAR(20)  NOT NULL,
    is_active      BOOLEAN NOT NULL DEFAULT TRUE
);
COMMENT ON TABLE driver IS 'Водители-экспедиторы';

CREATE TABLE carrier (
    carrier_id SERIAL PRIMARY KEY,
    name       VARCHAR(200) NOT NULL,
    inn        VARCHAR(12)  NOT NULL UNIQUE,
    phone      VARCHAR(20)  NOT NULL,
    checked_at DATE,
    rating     NUMERIC(3,2) CHECK (rating BETWEEN 0 AND 5)
);
COMMENT ON TABLE carrier IS 'Привлечённые перевозчики';

CREATE TABLE trip (
    trip_id           SERIAL PRIMARY KEY,
    order_id          INTEGER NOT NULL REFERENCES cargo_order(order_id),
    vehicle_id        INTEGER REFERENCES vehicle(vehicle_id),
    trailer_id        INTEGER REFERENCES trailer(trailer_id),
    driver_id         INTEGER REFERENCES driver(driver_id),
    carrier_id        INTEGER REFERENCES carrier(carrier_id),
    distance_km       NUMERIC(7,1) NOT NULL CHECK (distance_km > 0),
    planned_departure TIMESTAMPTZ NOT NULL,
    planned_arrival   TIMESTAMPTZ NOT NULL,
    actual_departure  TIMESTAMPTZ,
    actual_arrival    TIMESTAMPTZ,
    eta               TIMESTAMPTZ,
    status            VARCHAR(20) NOT NULL DEFAULT 'запланирован'
        CHECK (status IN ('запланирован','на погрузке','в пути',
                          'на выгрузке','завершён','отменён')),
    CONSTRAINT chk_executor CHECK (
        (carrier_id IS NULL AND vehicle_id IS NOT NULL
             AND trailer_id IS NOT NULL AND driver_id IS NOT NULL)
     OR (carrier_id IS NOT NULL AND vehicle_id IS NULL
             AND trailer_id IS NULL AND driver_id IS NULL)),
    CONSTRAINT chk_plan CHECK (planned_arrival > planned_departure)
);
COMMENT ON TABLE trip IS
    'Рейсы: собственный транспорт либо привлечённый перевозчик';
CREATE INDEX idx_trip_order ON trip(order_id);
CREATE INDEX idx_trip_status ON trip(status);

CREATE TABLE waybill (
    waybill_id     SERIAL PRIMARY KEY,
    trip_id        INTEGER NOT NULL UNIQUE REFERENCES trip(trip_id),
    waybill_number VARCHAR(20) NOT NULL UNIQUE,
    issued_at      TIMESTAMPTZ NOT NULL,
    med_check_at   TIMESTAMPTZ,
    tech_check_at  TIMESTAMPTZ,
    odometer_start INTEGER NOT NULL CHECK (odometer_start >= 0),
    odometer_end   INTEGER,
    CONSTRAINT chk_odometer CHECK (odometer_end IS NULL
                                   OR odometer_end >= odometer_start)
);
COMMENT ON TABLE waybill IS 'Электронные путевые листы (ЭПЛ)';

CREATE TABLE transport_doc (
    doc_id             SERIAL PRIMARY KEY,
    trip_id            INTEGER NOT NULL UNIQUE REFERENCES trip(trip_id),
    doc_number         VARCHAR(30) NOT NULL UNIQUE,
    created_at         TIMESTAMPTZ NOT NULL DEFAULT now(),
    shipper_signed_at  TIMESTAMPTZ,
    consignee_signed_at TIMESTAMPTZ,
    status             VARCHAR(20) NOT NULL DEFAULT 'черновик'
        CHECK (status IN ('черновик','отправлен','подписан','аннулирован'))
);
COMMENT ON TABLE transport_doc IS
    'Электронные транспортные накладные (ЭТрН)';

CREATE TABLE trip_event (
    event_id    BIGSERIAL PRIMARY KEY,
    trip_id     INTEGER NOT NULL REFERENCES trip(trip_id) ON DELETE CASCADE,
    event_time  TIMESTAMPTZ NOT NULL DEFAULT now(),
    event_type  VARCHAR(30) NOT NULL
        CHECK (event_type IN ('выезд','прибытие на погрузку','погружен',
              'точка маршрута','отдых','задержка','инцидент',
              'прибытие на выгрузку','выгружен')),
    source      VARCHAR(20) NOT NULL
        CHECK (source IN ('GPS','водитель','логист')),
    comment     TEXT
);
COMMENT ON TABLE trip_event IS 'Журнал событий рейса (статусы, инциденты)';
CREATE INDEX idx_event_trip_time ON trip_event(trip_id, event_time DESC);

CREATE TABLE invoice (
    invoice_id     SERIAL PRIMARY KEY,
    order_id       INTEGER NOT NULL UNIQUE REFERENCES cargo_order(order_id),
    invoice_number VARCHAR(20) NOT NULL UNIQUE,
    amount         NUMERIC(12,2) NOT NULL CHECK (amount > 0),
    issued_at      DATE NOT NULL,
    paid_at        DATE
);
COMMENT ON TABLE invoice IS 'Счета и УПД, выгружаемые в 1С';
