-- ==========================================
-- 1. ОЧИСТКА БАЗЫ 
-- ==========================================
-- DROP TABLE IF EXISTS translator_languages_caa_a_17_24 CASCADE;
-- DROP TABLE IF EXISTS orders_caa_a_17_24 CASCADE;
-- DROP TABLE IF EXISTS translators_caa_a_17_24 CASCADE;
-- DROP TABLE IF EXISTS users_caa_a_17_24 CASCADE;
-- DROP TABLE IF EXISTS clients_caa_a_17_24 CASCADE;
-- DROP TABLE IF EXISTS order_statuses_caa_a_17_24 CASCADE;
-- DROP TABLE IF EXISTS languages_caa_a_17_24 CASCADE;

-- DROP VIEW IF EXISTS full_orders_view_caa_a_17_24 CASCADE;
-- DROP SEQUENCE IF EXISTS order_number_seq_caa_a_17_24 CASCADE;

-- DROP PROCEDURE IF EXISTS add_order_proc_caa_a_17_24(INT, VARCHAR, VARCHAR, INT, INT, INT, INT, BOOLEAN, DATE, INT);
-- DROP PROCEDURE IF EXISTS update_order_proc_caa_a_17_24(INT, INT, VARCHAR, INT, INT, DATE);
-- DROP PROCEDURE IF EXISTS delete_order_proc_caa_a_17_24(INT);

-- DROP FUNCTION IF EXISTS calculate_deadline_caa_a_17_24(DATE, INTEGER, BOOLEAN) CASCADE;
-- DROP FUNCTION IF EXISTS get_translator_orders_caa_a_17_24(INTEGER) CASCADE;
-- DROP FUNCTION IF EXISTS capitalize_lang_trigger_caa_a_17_24() CASCADE;
-- DROP FUNCTION IF EXISTS protect_status_trigger_caa_a_17_24() CASCADE;
-- DROP FUNCTION IF EXISTS lower_email_trigger_caa_a_17_24() CASCADE;
-- DROP FUNCTION IF EXISTS protect_admin_trigger_caa_a_17_24() CASCADE;
-- DROP FUNCTION IF EXISTS check_rate_trigger_caa_a_17_24() CASCADE;
-- DROP FUNCTION IF EXISTS check_dup_lang_trigger_caa_a_17_24() CASCADE;
-- DROP FUNCTION IF EXISTS recalc_cost_trigger_caa_a_17_24() CASCADE;

-- ==========================================
-- 2. СОЗДАНИЕ ТАБЛИЦ И ИНДЕКСОВ
-- ==========================================

-- Справочник языков
CREATE TABLE languages_caa_a_17_24 (
    id_caa_a_17_24 SERIAL PRIMARY KEY, 
    name_caa_a_17_24 VARCHAR(50) UNIQUE NOT NULL
);

-- Справочник статусов
CREATE TABLE order_statuses_caa_a_17_24 (
    id_caa_a_17_24 SERIAL PRIMARY KEY, 
    name_caa_a_17_24 VARCHAR(50) UNIQUE NOT NULL
);

-- Клиенты
CREATE TABLE clients_caa_a_17_24 (
    id_caa_a_17_24 SERIAL PRIMARY KEY,
    client_name_caa_a_17_24 VARCHAR(150) NOT NULL,
    company_name_caa_a_17_24 VARCHAR(150) DEFAULT '-',
    client_phone_caa_a_17_24 VARCHAR(30),
    client_email_caa_a_17_24 VARCHAR(50) UNIQUE NOT NULL
);
CREATE INDEX idx_clients_email_caa_a_17_24 ON clients_caa_a_17_24(client_email_caa_a_17_24);

-- Пользователи
CREATE TABLE users_caa_a_17_24 (
    id_caa_a_17_24 SERIAL PRIMARY KEY,
    username_caa_a_17_24 VARCHAR(50) UNIQUE NOT NULL,
    password_hash_caa_a_17_24 VARCHAR(255) NOT NULL,
    role_caa_a_17_24 VARCHAR(10) NOT NULL CHECK (role_caa_a_17_24 IN ('admin', 'client')),
    created_at_caa_a_17_24 DATE DEFAULT CURRENT_DATE,
    client_id_caa_a_17_24 INTEGER REFERENCES clients_caa_a_17_24(id_caa_a_17_24) ON DELETE CASCADE
);

-- Переводчики
CREATE TABLE translators_caa_a_17_24 (
    id_caa_a_17_24 SERIAL PRIMARY KEY,
    full_name_caa_a_17_24 VARCHAR(150) NOT NULL,
    rate_per_page_caa_a_17_24 NUMERIC(10, 2) NOT NULL
);

-- Связь Многие-ко-многим
CREATE TABLE translator_languages_caa_a_17_24 (
    translator_id_caa_a_17_24 INTEGER REFERENCES translators_caa_a_17_24(id_caa_a_17_24) ON DELETE CASCADE,
    language_id_caa_a_17_24 INTEGER REFERENCES languages_caa_a_17_24(id_caa_a_17_24) ON DELETE CASCADE,
    PRIMARY KEY (translator_id_caa_a_17_24, language_id_caa_a_17_24)
);

-- Заказы
CREATE TABLE orders_caa_a_17_24 (
    id_caa_a_17_24 SERIAL PRIMARY KEY,
    client_id_caa_a_17_24 INTEGER REFERENCES clients_caa_a_17_24(id_caa_a_17_24) NOT NULL,
    translator_id_caa_a_17_24 INTEGER REFERENCES translators_caa_a_17_24(id_caa_a_17_24),
    order_number_caa_a_17_24 VARCHAR(20) UNIQUE NOT NULL,
    title_caa_a_17_24 VARCHAR(200) NOT NULL,
    source_language_id_caa_a_17_24 INTEGER REFERENCES languages_caa_a_17_24(id_caa_a_17_24) NOT NULL,
    target_language_id_caa_a_17_24 INTEGER REFERENCES languages_caa_a_17_24(id_caa_a_17_24) NOT NULL,
    volume_caa_a_17_24 INTEGER NOT NULL CHECK (volume_caa_a_17_24 > 0),
    status_id_caa_a_17_24 INTEGER REFERENCES order_statuses_caa_a_17_24(id_caa_a_17_24) NOT NULL,
    is_urgent_caa_a_17_24 BOOLEAN DEFAULT FALSE,
    total_cost_caa_a_17_24 NUMERIC(10, 2) DEFAULT 0.00,
    order_date_caa_a_17_24 DATE DEFAULT CURRENT_DATE,
    due_date_caa_a_17_24 DATE
);
CREATE INDEX idx_orders_client_caa_a_17_24 ON orders_caa_a_17_24(client_id_caa_a_17_24);
CREATE INDEX idx_orders_translator_caa_a_17_24 ON orders_caa_a_17_24(translator_id_caa_a_17_24);
CREATE INDEX idx_orders_date_caa_a_17_24 ON orders_caa_a_17_24(order_date_caa_a_17_24);

-- ==========================================
-- 3. ФУНКЦИИ
-- ==========================================
-- Расчёт дедлайна
CREATE OR REPLACE FUNCTION calculate_deadline_caa_a_17_24(start_date DATE, vol INTEGER, urgent BOOLEAN)
RETURNS DATE AS $$
DECLARE
    days_needed INTEGER;
    curr_date DATE := start_date;
    added INTEGER := 0;
    pages_per_day INTEGER := 10;
BEGIN
    IF urgent = TRUE THEN pages_per_day := 20; END IF;

    days_needed := vol / pages_per_day;
    IF vol % pages_per_day > 0 THEN days_needed := days_needed + 1; END IF;

    WHILE added < days_needed LOOP
        curr_date := curr_date + 1;
        IF EXTRACT(ISODOW FROM curr_date) < 6 THEN added := added + 1; END IF;
    END LOOP;

    RETURN curr_date;
END;
$$ LANGUAGE plpgsql;

-- Заказы переводчика
CREATE OR REPLACE FUNCTION get_translator_orders_caa_a_17_24(t_id INTEGER)
RETURNS TABLE (order_num VARCHAR, doc_title VARCHAR, order_status VARCHAR, cost NUMERIC) AS $$
BEGIN
    RETURN QUERY 
    SELECT o.order_number_caa_a_17_24, o.title_caa_a_17_24, s.name_caa_a_17_24, o.total_cost_caa_a_17_24
    FROM orders_caa_a_17_24 o
    JOIN order_statuses_caa_a_17_24 s ON o.status_id_caa_a_17_24 = s.id_caa_a_17_24
    WHERE o.translator_id_caa_a_17_24 = t_id;
END;
$$ LANGUAGE plpgsql;

-- ==========================================
-- 4. ПРЕДСТАВЛЕНИЕ (VIEW)
-- ==========================================
CREATE OR REPLACE VIEW full_orders_view_caa_a_17_24 AS
SELECT 
    o.id_caa_a_17_24 AS id, 
    o.order_number_caa_a_17_24 AS order_number, 
    c.client_name_caa_a_17_24 AS client_name, 
    c.company_name_caa_a_17_24 AS company_name,
    o.title_caa_a_17_24 AS title, 
    sl.name_caa_a_17_24 AS src_lang, 
    tl.name_caa_a_17_24 AS tgt_lang, 
    o.volume_caa_a_17_24 AS volume, 
    o.total_cost_caa_a_17_24 AS total_cost, 
    o.is_urgent_caa_a_17_24 AS is_urgent, 
    os.name_caa_a_17_24 AS status, 
    o.status_id_caa_a_17_24 AS status_id,
    t.full_name_caa_a_17_24 AS translator_name,
    o.translator_id_caa_a_17_24 AS translator_id,
    o.order_date_caa_a_17_24 AS order_date,
    o.due_date_caa_a_17_24 AS due_date
FROM orders_caa_a_17_24 o
JOIN clients_caa_a_17_24 c ON o.client_id_caa_a_17_24 = c.id_caa_a_17_24
JOIN languages_caa_a_17_24 sl ON o.source_language_id_caa_a_17_24 = sl.id_caa_a_17_24
JOIN languages_caa_a_17_24 tl ON o.target_language_id_caa_a_17_24 = tl.id_caa_a_17_24
JOIN order_statuses_caa_a_17_24 os ON o.status_id_caa_a_17_24 = os.id_caa_a_17_24
LEFT JOIN translators_caa_a_17_24 t ON o.translator_id_caa_a_17_24 = t.id_caa_a_17_24;

-- ==========================================
-- 5. ПРОЦЕДУРЫ
-- ==========================================
-- Добавление заказа
CREATE OR REPLACE PROCEDURE add_order_proc_caa_a_17_24(
    p_client_id INT, p_number VARCHAR, p_title VARCHAR, p_src_lang INT, p_tgt_lang INT, 
    p_volume INT, p_status INT, p_urgent BOOLEAN, p_due_date DATE, p_trans_id INT
) LANGUAGE plpgsql AS $$
BEGIN
    INSERT INTO orders_caa_a_17_24 (
        client_id_caa_a_17_24, order_number_caa_a_17_24, title_caa_a_17_24, 
        source_language_id_caa_a_17_24, target_language_id_caa_a_17_24, volume_caa_a_17_24, 
        status_id_caa_a_17_24, is_urgent_caa_a_17_24, due_date_caa_a_17_24, translator_id_caa_a_17_24
    ) VALUES (p_client_id, p_number, p_title, p_src_lang, p_tgt_lang, p_volume, p_status, p_urgent, p_due_date, p_trans_id);
END;
$$;

-- Обновление заказа
CREATE OR REPLACE PROCEDURE update_order_proc_caa_a_17_24(
    p_order_id INT, p_status INT, p_title VARCHAR, p_volume INT, p_trans_id INT, p_due_date DATE
) LANGUAGE plpgsql AS $$
BEGIN
    UPDATE orders_caa_a_17_24 
    SET status_id_caa_a_17_24 = p_status, 
        title_caa_a_17_24 = p_title, 
        volume_caa_a_17_24 = p_volume, 
        translator_id_caa_a_17_24 = p_trans_id,
        due_date_caa_a_17_24 = p_due_date
    WHERE id_caa_a_17_24 = p_order_id;
END;
$$;

-- Удаление заказа
CREATE OR REPLACE PROCEDURE delete_order_proc_caa_a_17_24(p_order_id INT) 
LANGUAGE plpgsql AS $$
BEGIN
    DELETE FROM orders_caa_a_17_24 WHERE id_caa_a_17_24 = p_order_id;
END;
$$;

-- ==========================================
-- 6. ТРИГГЕРЫ
-- ==========================================
-- Нормализация языка
CREATE OR REPLACE FUNCTION capitalize_lang_trigger_caa_a_17_24()
RETURNS TRIGGER AS $$
BEGIN
    NEW.name_caa_a_17_24 := INITCAP(NEW.name_caa_a_17_24);
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;
DROP TRIGGER IF EXISTS trg_capitalize_lang ON languages_caa_a_17_24;
CREATE TRIGGER trg_capitalize_lang BEFORE INSERT OR UPDATE ON languages_caa_a_17_24 FOR EACH ROW EXECUTE FUNCTION capitalize_lang_trigger_caa_a_17_24();

-- Зпрет на удаление статуса
CREATE OR REPLACE FUNCTION protect_status_trigger_caa_a_17_24()
RETURNS TRIGGER AS $$
BEGIN
    IF OLD.name_caa_a_17_24 IN ('Завершен', 'Задерживается', 'Новый') THEN
        RAISE EXCEPTION 'Нельзя удалить системный статус: %', OLD.name_caa_a_17_24;
    END IF;
    RETURN OLD;
END;
$$ LANGUAGE plpgsql;
DROP TRIGGER IF EXISTS trg_protect_status ON order_statuses_caa_a_17_24;
CREATE TRIGGER trg_protect_status BEFORE DELETE ON order_statuses_caa_a_17_24 FOR EACH ROW EXECUTE FUNCTION protect_status_trigger_caa_a_17_24();

-- Нормализация почты
CREATE OR REPLACE FUNCTION lower_email_trigger_caa_a_17_24()
RETURNS TRIGGER AS $$
BEGIN
    NEW.client_email_caa_a_17_24 := LOWER(NEW.client_email_caa_a_17_24);
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;
DROP TRIGGER IF EXISTS trg_lower_email ON clients_caa_a_17_24;
CREATE TRIGGER trg_lower_email BEFORE INSERT OR UPDATE ON clients_caa_a_17_24 FOR EACH ROW EXECUTE FUNCTION lower_email_trigger_caa_a_17_24();

-- Защита от изменении имени админа
CREATE OR REPLACE FUNCTION protect_admin_trigger_caa_a_17_24()
RETURNS TRIGGER AS $$
BEGIN
    IF OLD.username_caa_a_17_24 = 'admin' AND NEW.username_caa_a_17_24 != 'admin' THEN
        RAISE EXCEPTION 'Нельзя переименовать главного администратора!';
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;
DROP TRIGGER IF EXISTS trg_protect_admin ON users_caa_a_17_24;
CREATE TRIGGER trg_protect_admin BEFORE UPDATE ON users_caa_a_17_24 FOR EACH ROW EXECUTE FUNCTION protect_admin_trigger_caa_a_17_24();

-- Защита от отрицательной ставки переводчика
CREATE OR REPLACE FUNCTION check_rate_trigger_caa_a_17_24()
RETURNS TRIGGER AS $$
BEGIN
    IF NEW.rate_per_page_caa_a_17_24 < 0 THEN
        RAISE EXCEPTION 'Ставка переводчика не может быть отрицательной!';
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;
DROP TRIGGER IF EXISTS trg_check_rate ON translators_caa_a_17_24;
CREATE TRIGGER trg_check_rate BEFORE INSERT OR UPDATE ON translators_caa_a_17_24 FOR EACH ROW EXECUTE FUNCTION check_rate_trigger_caa_a_17_24();

-- Защита от добавления одинаковых языков переводчику
CREATE OR REPLACE FUNCTION check_dup_lang_trigger_caa_a_17_24()
RETURNS TRIGGER AS $$
BEGIN
    IF EXISTS (
        SELECT 1 FROM translator_languages_caa_a_17_24 
        WHERE translator_id_caa_a_17_24 = NEW.translator_id_caa_a_17_24 
          AND language_id_caa_a_17_24 = NEW.language_id_caa_a_17_24
    ) THEN
        RAISE EXCEPTION 'Этот переводчик уже владеет данным языком!';
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;
DROP TRIGGER IF EXISTS trg_check_dup_lang ON translator_languages_caa_a_17_24;
CREATE TRIGGER trg_check_dup_lang BEFORE INSERT ON translator_languages_caa_a_17_24 FOR EACH ROW EXECUTE FUNCTION check_dup_lang_trigger_caa_a_17_24();

-- Расчёт стоимости заказа
CREATE OR REPLACE FUNCTION recalc_cost_trigger_caa_a_17_24()
RETURNS TRIGGER AS $$
DECLARE
    v_rate NUMERIC;
    v_coeff NUMERIC := 1.0;
BEGIN
    IF NEW.is_urgent_caa_a_17_24 = TRUE THEN v_coeff := 1.5; END IF;

    IF NEW.translator_id_caa_a_17_24 IS NOT NULL THEN
        SELECT rate_per_page_caa_a_17_24 INTO v_rate FROM translators_caa_a_17_24 WHERE id_caa_a_17_24 = NEW.translator_id_caa_a_17_24;
    ELSE
        v_rate := 500.0; 
    END IF;

    NEW.total_cost_caa_a_17_24 := v_rate * NEW.volume_caa_a_17_24 * v_coeff;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;
DROP TRIGGER IF EXISTS trg_recalc_cost ON orders_caa_a_17_24;
CREATE TRIGGER trg_recalc_cost
BEFORE INSERT OR UPDATE OF volume_caa_a_17_24, is_urgent_caa_a_17_24, translator_id_caa_a_17_24
ON orders_caa_a_17_24 FOR EACH ROW EXECUTE FUNCTION recalc_cost_trigger_caa_a_17_24();


-- ==========================================
-- 7. ЗАПОЛНЕНИЕ ДАННЫМИ
-- ==========================================
CREATE SEQUENCE IF NOT EXISTS order_number_seq_caa_a_17_24 START 1;

INSERT INTO languages_caa_a_17_24 (name_caa_a_17_24) VALUES ('Русский'), ('Английский'), ('Китайский'), ('Немецкий');
INSERT INTO order_statuses_caa_a_17_24 (name_caa_a_17_24) VALUES ('Новый'), ('В работе'), ('Завершен'), ('Задерживается');

INSERT INTO translators_caa_a_17_24 (full_name_caa_a_17_24, rate_per_page_caa_a_17_24) VALUES 
('Иванова Ольга', 500.00), ('Дмитров Артём', 600.00), ('Кларк Амелия', 1200.00),
('Капралов Алексей', 800.00), ('Титов Андрей', 700.00), ('Вульф Бен', 1200.00), ('Шень Цинтан', 1500.00);

INSERT INTO translator_languages_caa_a_17_24 (translator_id_caa_a_17_24, language_id_caa_a_17_24) VALUES 
(1, 1), (1, 2), (2, 1), (3, 2), (3, 4), (4, 3), (5, 2), (6, 4), (7, 3);

INSERT INTO users_caa_a_17_24 (username_caa_a_17_24, password_hash_caa_a_17_24, role_caa_a_17_24) 
VALUES ('admin', 'scrypt:32768:8:1$Uo6v9Qz2lR4bS8N4$8f7a6b5c4d3e2f1a0b9c8d7e6f5a4b3c2d1e0f9a8b7c6d5e4f3a2b1c0d9e8f7a6b5c4d3e2f1a0b9c8d7e6f5a4b3c2d1e0f9a8b7c6d5e4f3a2b1c0d', 'admin');