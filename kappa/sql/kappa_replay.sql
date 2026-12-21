-- KAPPA REPLAY - Reprocessing from earliest offset
-- New threshold: 6 kW
-- Output topic: alertes_rejeu

CREATE TABLE conso_rejeu (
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
    'properties.group.id' = 'kappa-rejeu-6kw-v2',
    'scan.startup.mode' = 'earliest-offset',
    'format' = 'json'
);

CREATE TABLE conso_rejeu_1h (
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
    'properties.group.id' = 'kappa-rejeu-1h-6kw-v2',
    'scan.startup.mode' = 'earliest-offset',
    'format' = 'json'
);

CREATE TABLE alertes_rejeu_sink (
    window_start TIMESTAMP(3),
    window_end TIMESTAMP(3),
    moyenne_kw DOUBLE,
    maximum_kw DOUBLE,
    nombre_mesures BIGINT,
    type_fenetre STRING,
    seuil_kw DOUBLE
) WITH (
    'connector' = 'kafka',
    'topic' = 'alertes_rejeu',
    'properties.bootstrap.servers' = 'kafka-smartmeter:19093',
    'format' = 'json'
);

-- Replay: 5-minute windows, threshold 6 kW
INSERT INTO alertes_rejeu_sink
SELECT window_start, window_end, moyenne_kw, maximum_kw,
       nombre_mesures, '5 minutes' AS type_fenetre, 6.0 AS seuil_kw
FROM (
    SELECT window_start, window_end,
           AVG(puissance_kw) AS moyenne_kw,
           MAX(puissance_kw) AS maximum_kw,
           COUNT(*) AS nombre_mesures
    FROM TABLE(
        TUMBLE(TABLE conso_rejeu, DESCRIPTOR(event_time), INTERVAL '5' MINUTES)
    )
    GROUP BY window_start, window_end
)
WHERE maximum_kw >= 6.0;

-- Replay: 1-hour windows, threshold 6 kW
INSERT INTO alertes_rejeu_sink
SELECT window_start, window_end, moyenne_kw, maximum_kw,
       nombre_mesures, '1 hour' AS type_fenetre, 6.0 AS seuil_kw
FROM (
    SELECT window_start, window_end,
           AVG(puissance_kw) AS moyenne_kw,
           MAX(puissance_kw) AS maximum_kw,
           COUNT(*) AS nombre_mesures
    FROM TABLE(
        TUMBLE(TABLE conso_rejeu_1h, DESCRIPTOR(event_time), INTERVAL '1' HOUR)
    )
    GROUP BY window_start, window_end
)
WHERE maximum_kw >= 6.0;
