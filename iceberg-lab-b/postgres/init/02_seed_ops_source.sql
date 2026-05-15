CREATE TABLE stores (
  store_id INTEGER PRIMARY KEY,
  region TEXT NOT NULL,
  store_name TEXT NOT NULL
);

CREATE TABLE orders (
  order_id BIGINT PRIMARY KEY,
  business_day DATE NOT NULL,
  store_id INTEGER NOT NULL REFERENCES stores(store_id),
  product TEXT NOT NULL,
  qty INTEGER NOT NULL,
  price DOUBLE PRECISION NOT NULL,
  ordered_at TIMESTAMP NOT NULL
);

INSERT INTO stores (store_id, region, store_name) VALUES
  (101, 'seoul', 'Gangnam'),
  (102, 'seoul', 'Jongno'),
  (103, 'busan', 'Haeundae');

INSERT INTO orders (order_id, business_day, store_id, product, qty, price, ordered_at) VALUES
  (1000, DATE '2026-05-10', 101, 'latte',     2, 5.50, TIMESTAMP '2026-05-10 09:00:00'),
  (1001, DATE '2026-05-10', 102, 'americano', 3, 4.20, TIMESTAMP '2026-05-10 09:07:00'),
  (1002, DATE '2026-05-10', 101, 'mocha',     1, 6.10, TIMESTAMP '2026-05-10 09:14:00'),
  (1003, DATE '2026-05-10', 103, 'matcha',    2, 6.80, TIMESTAMP '2026-05-10 09:21:00'),
  (1004, DATE '2026-05-10', 102, 'latte',     1, 5.50, TIMESTAMP '2026-05-10 09:28:00'),
  (1005, DATE '2026-05-10', 103, 'espresso',  4, 3.20, TIMESTAMP '2026-05-10 09:35:00'),

  (2000, DATE '2026-05-11', 101, 'latte',     3, 5.50, TIMESTAMP '2026-05-11 09:00:00'),
  (2001, DATE '2026-05-11', 101, 'americano', 1, 4.20, TIMESTAMP '2026-05-11 09:07:00'),
  (2002, DATE '2026-05-11', 102, 'mocha',     2, 6.10, TIMESTAMP '2026-05-11 09:14:00'),
  (2003, DATE '2026-05-11', 103, 'matcha',    3, 6.80, TIMESTAMP '2026-05-11 09:21:00'),
  (2004, DATE '2026-05-11', 102, 'espresso',  5, 3.20, TIMESTAMP '2026-05-11 09:28:00'),
  (2005, DATE '2026-05-11', 103, 'latte',     2, 5.50, TIMESTAMP '2026-05-11 09:35:00'),

  (3000, DATE '2026-05-12', 101, 'latte',     2, 5.50, TIMESTAMP '2026-05-12 09:00:00'),
  (3001, DATE '2026-05-12', 102, 'americano', 4, 4.20, TIMESTAMP '2026-05-12 09:07:00'),
  (3002, DATE '2026-05-12', 103, 'mocha',     2, 6.10, TIMESTAMP '2026-05-12 09:14:00'),
  (3003, DATE '2026-05-12', 101, 'matcha',    1, 6.80, TIMESTAMP '2026-05-12 09:21:00'),
  (3004, DATE '2026-05-12', 102, 'latte',     3, 5.50, TIMESTAMP '2026-05-12 09:28:00'),
  (3005, DATE '2026-05-12', 103, 'espresso',  6, 3.20, TIMESTAMP '2026-05-12 09:35:00');
