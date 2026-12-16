BEGIN;

CREATE TEMP TABLE seed_hotels (
    city text,
    name text,
    address text,
    base_price numeric(12, 2)
) ON COMMIT DROP;

INSERT INTO seed_hotels (city, name, address, base_price) VALUES
    ('Москва',          'Тестовый отель 1', 'ул. Тестовая, 1', 4000),
    ('Москва',          'Тестовый отель 2', 'ул. Тестовая, 2', 6000),
    ('Волгоград',       'Тестовый отель 1', 'ул. Тестовая, 1', 1500),
    ('Волгоград',       'Тестовый отель 2', 'ул. Тестовая, 2', 2500),
    ('Санкт-Петербург', 'Тестовый отель 1', 'ул. Тестовая, 1', 3000),
    ('Санкт-Петербург', 'Тестовый отель 2', 'ул. Тестовая, 2', 5000);

INSERT INTO cities (name)
SELECT DISTINCT s.city
FROM seed_hotels s
WHERE NOT EXISTS (SELECT 1 FROM cities WHERE name = s.city);

INSERT INTO hotels (city_id, name, address, description)
SELECT c.id, s.name, s.address, 'Тестовый отель в городе ' || s.city
FROM seed_hotels s
JOIN (SELECT name, min(id) AS id FROM cities GROUP BY name) c ON c.name = s.city
WHERE NOT EXISTS (
    SELECT 1 FROM hotels h
    WHERE h.city_id = c.id AND h.name = s.name AND h.address = s.address
);

INSERT INTO rooms (hotel_id, number, price_per_night)
SELECT h.id, r.number, s.base_price + r.extra
FROM seed_hotels s
JOIN (SELECT name, min(id) AS id FROM cities GROUP BY name) c ON c.name = s.city
JOIN hotels h ON h.city_id = c.id AND h.name = s.name AND h.address = s.address
CROSS JOIN (VALUES
    ('Тестовый номер 1', 0),
    ('Тестовый номер 2', 500),
    ('Тестовый номер 3', 1500)
) AS r(number, extra)
ON CONFLICT (hotel_id, number) DO NOTHING;

INSERT INTO users (email, first_name, last_name, role, password_hash) VALUES
    ('user@example.com', 'Тестовый', 'Пользователь', 'user',
     '$argon2id$v=19$m=65536,t=3,p=4$Tb66o9VrjEzqI/aWghe4HA$df5qP4S6v643GE3Ho8iOpucFvKtCRXa1x3gufGfuuIw'),
    ('user2@example.com', 'Анна', 'Смирнова', 'user',
     '$argon2id$v=19$m=65536,t=3,p=4$1BSTu1x067MJQUrXj5qT+A$wnLyI9Ol0GXRDXd2E82GSitT3J973adzr+DXI9sJnAs'),
    ('admin@example.com', 'Тестовый', 'Администратор', 'admin',
     '$argon2id$v=19$m=65536,t=3,p=4$VVSugTUo54r3XTdg2HAnlw$jpQu8nl5ZcEtsTAaXYidA42HbcTRb2t7ZrWSPLbdXtg')
ON CONFLICT (email) DO NOTHING;

WITH seed_bookings (email, city, hotel, room_number, check_in, check_out, status) AS (
    VALUES
        ('user@example.com',  'Москва',    'Тестовый отель 1', 'Тестовый номер 1',
         CURRENT_DATE + 3, CURRENT_DATE + 6, 'confirmed'),
        ('user@example.com',  'Волгоград', 'Тестовый отель 2', 'Тестовый номер 1',
         CURRENT_DATE + 10, CURRENT_DATE + 12, 'pending'),
        ('user2@example.com', 'Москва',    'Тестовый отель 1', 'Тестовый номер 2',
         CURRENT_DATE + 3, CURRENT_DATE + 7, 'confirmed')
)
INSERT INTO bookings (user_id, room_id, check_in, check_out, price_per_night, status)
SELECT u.id, r.id, b.check_in, b.check_out, r.price_per_night, b.status
FROM seed_bookings b
JOIN users u ON u.email = b.email
JOIN seed_hotels s ON s.city = b.city AND s.name = b.hotel
JOIN (SELECT name, min(id) AS id FROM cities GROUP BY name) c ON c.name = s.city
JOIN hotels h ON h.city_id = c.id AND h.name = s.name AND h.address = s.address
JOIN rooms r ON r.hotel_id = h.id AND r.number = b.room_number
WHERE NOT EXISTS (
    SELECT 1 FROM bookings existing
    WHERE existing.room_id = r.id
      AND (
          existing.user_id = u.id
          OR (
              existing.status IN ('pending', 'confirmed')
              AND existing.check_in < b.check_out
              AND existing.check_out > b.check_in
          )
      )
);

COMMIT;
