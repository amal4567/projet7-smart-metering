-- Même fenêtre que kappa_streaming.sql, sans le filtre sur le maximum.
SET 'execution.checkpointing.interval' = '1 s';
SET 'parallelism.default' = '1';
CREATE TABLE conso_source (
    ts STRING, puissance_kw DOUBLE, tension DOUBLE, intensite DOUBLE,
    event_time AS TO_TIMESTAMP(ts, 'yyyy-MM-dd HH:mm:ss'),
    WATERMARK FOR event_time AS event_time - INTERVAL '5' SECOND
) WITH (
    'connector' = 'kafka', 'topic' = 'conso',
    'properties.bootstrap.servers' = 'kafka-smartmeter:19093',
    'properties.group.id' = 'comparaison-1h',
    'scan.startup.mode' = 'earliest-offset', 'format' = 'json'
);
CREATE TABLE stats (
    window_start TIMESTAMP(3), window_end TIMESTAMP(3),
    moyenne_kw DOUBLE, maximum_kw DOUBLE, nombre_mesures BIGINT
) WITH (
    'connector' = 'kafka', 'topic' = 'stats_horaires',
    'properties.bootstrap.servers' = 'kafka-smartmeter:19093',
    'format' = 'json'
);
INSERT INTO stats
SELECT window_start, window_end, AVG(puissance_kw), MAX(puissance_kw), COUNT(*)
FROM TABLE(TUMBLE(TABLE conso_source, DESCRIPTOR(event_time), INTERVAL '1' HOUR))
GROUP BY window_start, window_end;
