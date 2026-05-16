CREATE TABLE IF NOT EXISTS market_data(
    id serial primary key,
    symbol varchar(20),
    interval varchar(10),

    open_price double precision,
    high_price double precision,
    low_price double precision,
    close_price double precision,

    volume double precision,

    open_time bigint,
    close_time bigint,

    created_at timestamp default current_timestamp   
)