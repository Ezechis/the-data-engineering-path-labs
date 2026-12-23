-- The Part 1 challenge: the tailor's order book (synthetic).

-- Block 1: make the two tables and fill them
CREATE TABLE customers (
  customer_no VARCHAR PRIMARY KEY,
  name VARCHAR NOT NULL
);
INSERT INTO customers VALUES
('C01','Mrs Okafor'), ('C02','Mr Eze'),
('C03','Mrs Bello'), ('C04','Ms Usman');
CREATE TABLE orders (
  order_no VARCHAR PRIMARY KEY,
  customer_no VARCHAR NOT NULL REFERENCES customers(customer_no),
  outfits INTEGER NOT NULL CHECK (outfits > 0),
  state VARCHAR NOT NULL
);
INSERT INTO orders VALUES
('A01','C01',3,'Ready'), ('A02','C02',1,'Waiting'),
('A03','C01',2,'Ready'), ('A04','C03',1,'Ready'),
('A05','C04',2,'Collected');

-- Block 2: the assistant's two lists
SELECT order_no, customer_no, outfits FROM orders
WHERE state = 'Ready' ORDER BY order_no;

SELECT DISTINCT customer_no FROM orders
WHERE state = 'Ready' ORDER BY customer_no;

-- Block 3: the correction, once the collection book confirms it
UPDATE orders SET state = 'Collected'
WHERE order_no = 'A04' AND state = 'Ready';
