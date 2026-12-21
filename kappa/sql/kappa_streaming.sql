-- KAPPA STREAMING - Seuil de detection : 5 kW

CREATE TABLE conso_source (
    ts STRING,
    puissance_kw DOUBLE,
    tension DOUBLE,
    intensite DOUBLE,
    event_time AS TO_TIMESTAMP(ts, 'yyyy-MM-dd HH:mm:ss'),
    WATERMARK FOR event_time AS event_time - INTERVAL '5' SECOND
) WITH (
    'connector' = 'kafka',
    'topic' = 'conso',
    'properties.bootstrap.servers' = 'kafka-smartmeter:19093',
    'properties.group.id' = 'kappa-consumer',
    'scan.startup.mode' = 'earliest-offset',
    'format' = 'json'
);

CREATE TABLE conso_source_1h (
    ts STRING,
    puissance_kw DOUBLE,
    tension DOUBLE,
    intensite DOUBLE,
    event_time AS TO_TIMESTAMP(ts, 'yyyy-MM-dd HH:mm:ss'),
    WATERMARK FOR event_time AS event_time - INTERVAL '5' SECOND
) WITH (
    'connector' = 'kafka',
    'topic' = 'conso',
    'properties.bootstrap.servers' = 'kafka-smartmeter:19093',
    'properties.group.id' = 'kappa-consumer-1h',
    'scan.startup.mode' = 'earliest-offset',
    'format' = 'json'
);

CREATE TABLE alertes_sink (
    window_start TIMESTAMP(3),
    window_end TIMESTAMP(3),
    moyenne_kw DOUBLE,
    maximum_kw DOUBLE,
    nombre_mesures BIGINT,
    type_fenetre STRING,
    seuil_kw DOUBLE
) WITH (
    'connector' = 'kafka',
    'topic' = 'alertes',
    'properties.bootstrap.servers' = 'kafka-smartmeter:19093',
    'format' = 'json'
);

-- Fenetre de 5 minutes
INSERT INTO alertes_sink
SELECT window_start, window_end, moyenne_kw, maximum_kw,
       nombre_mesures, '5 minutes' AS type_fenetre, 5.0 AS seuil_kw
FROM (
    SELECT window_start, window_end,
           AVG(puissance_kw) AS moyenne_kw,
           MAX(puissance_kw) AS maximum_kw,
           COUNT(*) AS nombre_mesures
    FROM TABLE(
        TUMBLE(TABLE conso_source, DESCRIPTOR(event_time), INTERVAL '5' MINUTES)
    )
    GROUP BY window_start, window_end
)
WHERE maximum_kw >= 5.0;

-- Fenetre de 1 heure
INSERT INTO alertes_sink
SELECT window_start, window_end, moyenne_kw, maximum_kw,
       nombre_mesures, '1 hour' AS type_fenetre, 5.0 AS seuil_kw
FROM (
    SELECT window_start, window_end,
           AVG(puissance_kw) AS moyenne_kw,
           MAX(puissance_kw) AS maximum_kw,
           COUNT(*) AS nombre_mesures
    FROM TABLE(
        TUMBLE(TABLE conso_source_1h, DESCRIPTOR(event_time), INTERVAL '1' HOUR)
    )
    GROUP BY window_start, window_end
)
WHERE maximum_kw >= 5.0;
