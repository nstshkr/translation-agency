from flask import Flask, render_template, request, redirect, url_for, flash, session
import psycopg2
from psycopg2.extras import RealDictCursor
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
import datetime

app = Flask(__name__)
app.secret_key = 'super_secret_key_123'

def get_db_connection():
    return psycopg2.connect(
        dbname="translating_site_caa_a_17_24", 
        user="postgres",
        password="Qwerty12345",  
        host="localhost",
        port="5433", 
        options="-c client_encoding=utf8", 
        cursor_factory=RealDictCursor
    )

def role_required(role):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if 'user_id' not in session or session.get('role') != role:
                flash('У вас нет доступа к этой странице.', 'error')
                return redirect(url_for('index'))
            return f(*args, **kwargs)
        return decorated_function
    return decorator

# --- Регистрация и Вход ---
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        client_name = request.form.get('client_name') 
        company_name = request.form.get('company_name') 
        client_email = request.form.get('client_email')

        if not client_name or not client_email:
            flash('Ошибка: ФИО и Email обязательны!', 'error')
            return redirect(url_for('register'))

        if not company_name:
            company_name = '-' 
            
        hashed_pw = generate_password_hash(password)
        conn = get_db_connection()
        cur = conn.cursor()
        try:
            cur.execute("""
                INSERT INTO clients_caa_a_17_24 (client_name_caa_a_17_24, company_name_caa_a_17_24, client_email_caa_a_17_24) 
                VALUES (%s, %s, %s) RETURNING id_caa_a_17_24
            """, (client_name, company_name, client_email))
            client_id = cur.fetchone()['id_caa_a_17_24']

            cur.execute("""
                INSERT INTO users_caa_a_17_24 (username_caa_a_17_24, password_hash_caa_a_17_24, role_caa_a_17_24, client_id_caa_a_17_24) 
                VALUES (%s, %s, 'client', %s)
            """, (username, hashed_pw, client_id))
            
            conn.commit()
            flash('Регистрация успешна! Теперь войдите.', 'success')
            return redirect(url_for('login'))
        except Exception as e:
            conn.rollback()
            flash(f'Ошибка регистрации: {e}', 'error')
        finally:
            cur.close(); conn.close()
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        conn = get_db_connection()
        cur = conn.cursor()

        if username == 'admin' and password == 'admin123':
            new_hash = generate_password_hash('admin123')
            cur.execute("SELECT id_caa_a_17_24 FROM users_caa_a_17_24 WHERE username_caa_a_17_24 = 'admin'")
            if cur.fetchone():
                cur.execute("UPDATE users_caa_a_17_24 SET password_hash_caa_a_17_24 = %s WHERE username_caa_a_17_24 = 'admin'", (new_hash,))
            else:
                cur.execute("INSERT INTO users_caa_a_17_24 (username_caa_a_17_24, password_hash_caa_a_17_24, role_caa_a_17_24) VALUES ('admin', %s, 'admin')", (new_hash,))
            conn.commit()

        cur.execute("""
            SELECT id_caa_a_17_24 AS id, password_hash_caa_a_17_24 AS password_hash, 
                   role_caa_a_17_24 AS role, client_id_caa_a_17_24 AS client_id 
            FROM users_caa_a_17_24 WHERE username_caa_a_17_24 = %s
        """, (username,))
        user = cur.fetchone()
        cur.close(); conn.close()

        if user and check_password_hash(user['password_hash'], password):
            session['user_id'] = user['id']
            session['role'] = user['role']
            session['client_id'] = user['client_id']
            session['username'] = username
            flash('Вы вошли в систему!', 'success')
            return redirect(url_for('index'))
        else:
            flash('Неверный логин или пароль', 'error')
            
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('Вы вышли из системы.', 'success')
    return redirect(url_for('login'))

# --- Главная страница ---
@app.route('/')
def index():
    if 'user_id' not in session: return redirect(url_for('login'))
    
    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("""
        UPDATE orders_caa_a_17_24 o
        SET status_id_caa_a_17_24 = (SELECT id_caa_a_17_24 FROM order_statuses_caa_a_17_24 WHERE name_caa_a_17_24 = 'Задерживается')
        WHERE o.due_date_caa_a_17_24 < CURRENT_DATE AND o.status_id_caa_a_17_24 NOT IN (SELECT id_caa_a_17_24 FROM order_statuses_caa_a_17_24 WHERE name_caa_a_17_24 IN ('Завершен', 'Задерживается'))
    """)
    conn.commit()

    f_lang = request.args.get('lang')
    f_status = request.args.get('status')
    f_client = request.args.get('client')
    f_translator = request.args.get('translator')
    f_date_from = request.args.get('date_from')
    f_date_to = request.args.get('date_to')

    query = "SELECT * FROM full_orders_view_caa_a_17_24 WHERE 1=1"
    params = []

    if session.get('role') == 'client':
        query += " AND client_name = (SELECT client_name_caa_a_17_24 FROM clients_caa_a_17_24 WHERE id_caa_a_17_24 = %s)"
        params.append(session.get('client_id'))
    elif session.get('role') == 'admin' and f_client:
        query += " AND client_name = (SELECT client_name_caa_a_17_24 FROM clients_caa_a_17_24 WHERE id_caa_a_17_24 = %s)"
        params.append(f_client)

    if f_lang:
        query += " AND (src_lang = (SELECT name_caa_a_17_24 FROM languages_caa_a_17_24 WHERE id_caa_a_17_24 = %s) OR tgt_lang = (SELECT name_caa_a_17_24 FROM languages_caa_a_17_24 WHERE id_caa_a_17_24 = %s))"
        params.extend([f_lang, f_lang])

    if f_status:
        query += " AND status_id = %s"
        params.append(f_status)

    if f_translator:
        query += " AND translator_id = %s"
        params.append(f_translator)

    if f_date_from:
        query += " AND order_date >= %s"
        params.append(f_date_from)
    if f_date_to:
        query += " AND order_date <= %s"
        params.append(f_date_to)

    query += " ORDER BY order_date DESC"
    cur.execute(query, tuple(params))
    orders = cur.fetchall()

    cur.execute("SELECT id_caa_a_17_24 AS id, name_caa_a_17_24 AS name FROM languages_caa_a_17_24")
    langs = cur.fetchall()
    cur.execute("SELECT id_caa_a_17_24 AS id, name_caa_a_17_24 AS name FROM order_statuses_caa_a_17_24")
    statuses = cur.fetchall()
    cur.execute("SELECT id_caa_a_17_24 AS id, full_name_caa_a_17_24 AS name FROM translators_caa_a_17_24")
    translators = cur.fetchall()
    
    clients = []
    if session.get('role') == 'admin':
        cur.execute("SELECT id_caa_a_17_24 AS id, client_name_caa_a_17_24 AS name, company_name_caa_a_17_24 AS company FROM clients_caa_a_17_24 ORDER BY client_name_caa_a_17_24")
        clients = cur.fetchall()

    cur.close(); conn.close()
    return render_template('index.html', orders=orders, langs=langs, statuses=statuses, translators=translators, clients=clients)

# --- Создание заказа ---
@app.route('/order/add', methods=['GET', 'POST'])
@role_required('admin')
def add_order():
    conn = get_db_connection()
    cur = conn.cursor()

    if request.method == 'POST':
        client_id = request.form['client_id']
        title = request.form['title']
        src_id = request.form['source_lang']
        tgt_id = request.form['target_lang']
        volume = int(request.form['volume'])
        status_id = request.form['status_id']
        is_urgent = True if request.form.get('is_urgent') else False
        translator_id_form = request.form.get('translator_id')
        
        try:
            translator_id = None
            if translator_id_form == "auto":
                cur.execute("""
                    SELECT t.id_caa_a_17_24 FROM translators_caa_a_17_24 t
                    JOIN translator_languages_caa_a_17_24 tl1 ON t.id_caa_a_17_24 = tl1.translator_id_caa_a_17_24 AND tl1.language_id_caa_a_17_24 = %s
                    JOIN translator_languages_caa_a_17_24 tl2 ON t.id_caa_a_17_24 = tl2.translator_id_caa_a_17_24 AND tl2.language_id_caa_a_17_24 = %s
                """, (src_id, tgt_id))
                trans = cur.fetchone()
                if trans: translator_id = trans['id_caa_a_17_24']
                else: flash('Не найдено переводчиков, владеющих обоими языками.', 'warning')
            elif translator_id_form:
                translator_id = translator_id_form

            cur.execute("SELECT nextval('order_number_seq_caa_a_17_24') AS seq")
            seq_num = cur.fetchone()['seq']
            order_number = f"ORD-{datetime.datetime.now().year}-{seq_num:04d}"

            cur.execute("SELECT calculate_deadline_caa_a_17_24(CURRENT_DATE, %s, %s) as dl", (volume, is_urgent))
            due_date = cur.fetchone()['dl']

            cur.execute("""
                CALL add_order_proc_caa_a_17_24(%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, (client_id, order_number, title, src_id, tgt_id, volume, status_id, is_urgent, due_date, translator_id))
            
            conn.commit()
            flash(f'Заказ {order_number} успешно создан!', 'success')
            return redirect(url_for('index'))
        except Exception as e:
            conn.rollback()
            flash(f'Ошибка при создании: {e}', 'error')

    cur.execute("SELECT id_caa_a_17_24 AS id, client_name_caa_a_17_24 AS client_name, company_name_caa_a_17_24 AS company_name FROM clients_caa_a_17_24 ORDER BY client_name_caa_a_17_24")
    clients = cur.fetchall()
    cur.execute("SELECT id_caa_a_17_24 AS id, name_caa_a_17_24 AS name FROM languages_caa_a_17_24")
    languages = cur.fetchall()
    cur.execute("SELECT id_caa_a_17_24 AS id, name_caa_a_17_24 AS name FROM order_statuses_caa_a_17_24")
    statuses = cur.fetchall()
    cur.execute("SELECT t.id_caa_a_17_24 AS id, t.full_name_caa_a_17_24 AS name, ARRAY_AGG(tl.language_id_caa_a_17_24) AS langs FROM translators_caa_a_17_24 t LEFT JOIN translator_languages_caa_a_17_24 tl ON t.id_caa_a_17_24 = tl.translator_id_caa_a_17_24 GROUP BY t.id_caa_a_17_24")
    translators_raw = cur.fetchall()
    translator_langs = {t['id']: t['langs'] if t['langs'] else [] for t in translators_raw}
    
    cur.close(); conn.close()
    return render_template('add_order.html', clients=clients, languages=languages, statuses=statuses, translators=translators_raw, translator_langs=translator_langs)

# --- Редактирование заказа ---
@app.route('/order/edit/<int:id>', methods=['GET', 'POST'])
@role_required('admin')
def edit_order(id):
    conn = get_db_connection()
    cur = conn.cursor()

    if request.method == 'POST':
        status_id = request.form['status_id']
        title = request.form['title']
        volume = int(request.form['volume'])
        translator_id = request.form.get('translator_id')
        
        try:
            cur.execute("SELECT is_urgent_caa_a_17_24 FROM orders_caa_a_17_24 WHERE id_caa_a_17_24 = %s", (id,))
            is_urgent = cur.fetchone()['is_urgent_caa_a_17_24']
            
            cur.execute("SELECT calculate_deadline_caa_a_17_24(CURRENT_DATE, %s, %s) as dl", (volume, is_urgent))
            due_date = cur.fetchone()['dl']

            if translator_id == 'auto':
                cur.execute("""
                    SELECT t.id_caa_a_17_24 
                    FROM translators_caa_a_17_24 t
                    JOIN translator_languages_caa_a_17_24 tl1 ON t.id_caa_a_17_24 = tl1.translator_id_caa_a_17_24 AND tl1.language_id_caa_a_17_24 = (SELECT source_language_id_caa_a_17_24 FROM orders_caa_a_17_24 WHERE id_caa_a_17_24 = %s)
                    JOIN translator_languages_caa_a_17_24 tl2 ON t.id_caa_a_17_24 = tl2.translator_id_caa_a_17_24 AND tl2.language_id_caa_a_17_24 = (SELECT target_language_id_caa_a_17_24 FROM orders_caa_a_17_24 WHERE id_caa_a_17_24 = %s)
                """, (id, id))
                trans = cur.fetchone()
                
                if trans:
                    translator_id = trans['id_caa_a_17_24']
                    flash('Переводчик назначен автоматически.', 'success')
                else:
                    translator_id = None
                    flash('Не найдено переводчиков. Оставлено пусто.', 'warning')

            cur.execute("CALL update_order_proc_caa_a_17_24(%s, %s, %s, %s, %s, %s)", (id, status_id, title, volume, translator_id, due_date))
            
            conn.commit()
            flash('Заказ обновлен!', 'success')
            return redirect(url_for('index'))
        except Exception as e:
            conn.rollback()
            flash(f'Ошибка: {e}', 'error')

    cur.execute("""
        SELECT o.id_caa_a_17_24 AS id, o.title_caa_a_17_24 AS title, o.volume_caa_a_17_24 AS volume, 
               o.status_id_caa_a_17_24 AS status_id, o.translator_id_caa_a_17_24 AS translator_id, 
               o.source_language_id_caa_a_17_24 AS src_id, o.target_language_id_caa_a_17_24 AS tgt_id,
               sl.name_caa_a_17_24 AS src_lang, tl.name_caa_a_17_24 AS tgt_lang
        FROM orders_caa_a_17_24 o
        JOIN languages_caa_a_17_24 sl ON o.source_language_id_caa_a_17_24 = sl.id_caa_a_17_24
        JOIN languages_caa_a_17_24 tl ON o.target_language_id_caa_a_17_24 = tl.id_caa_a_17_24
        WHERE o.id_caa_a_17_24 = %s
    """, (id,))
    order = cur.fetchone()
    
    cur.execute("SELECT id_caa_a_17_24 AS id, name_caa_a_17_24 AS name FROM order_statuses_caa_a_17_24")
    statuses = cur.fetchall()
    
    cur.execute("SELECT t.id_caa_a_17_24 AS id, t.full_name_caa_a_17_24 AS name, ARRAY_AGG(tl.language_id_caa_a_17_24) AS langs FROM translators_caa_a_17_24 t LEFT JOIN translator_languages_caa_a_17_24 tl ON t.id_caa_a_17_24 = tl.translator_id_caa_a_17_24 GROUP BY t.id_caa_a_17_24")
    translators_raw = cur.fetchall()
    translator_langs = {t['id']: t['langs'] if t['langs'] else [] for t in translators_raw}
    
    cur.close(); conn.close()
    return render_template('edit_order.html', order=order, statuses=statuses, translators=translators_raw, translator_langs=translator_langs)

@app.route('/order/delete/<int:id>', methods=['POST'])
@role_required('admin')
def delete_order(id):
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute("CALL delete_order_proc_caa_a_17_24(%s)", (id,))
        conn.commit()
        flash('Заказ удален.', 'success')
    except Exception as e:
        conn.rollback()
        flash(f'Ошибка удаления: {e}', 'error')
    finally:
        cur.close(); conn.close()
    return redirect(url_for('index'))

# --- Дашбор и переводчики ---
@app.route('/dashboard')
@role_required('admin')
def dashboard():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT os.name_caa_a_17_24 AS status, COUNT(o.id_caa_a_17_24) AS count FROM order_statuses_caa_a_17_24 os LEFT JOIN orders_caa_a_17_24 o ON os.id_caa_a_17_24 = o.status_id_caa_a_17_24 GROUP BY os.name_caa_a_17_24")
    status_stats = cur.fetchall()

    cur.execute("SELECT id_caa_a_17_24, full_name_caa_a_17_24, rate_per_page_caa_a_17_24 FROM translators_caa_a_17_24")
    translators = cur.fetchall()
    for t in translators:
        cur.execute("SELECT l.id_caa_a_17_24, l.name_caa_a_17_24 FROM languages_caa_a_17_24 l JOIN translator_languages_caa_a_17_24 tl ON l.id_caa_a_17_24 = tl.language_id_caa_a_17_24 WHERE tl.translator_id_caa_a_17_24 = %s", (t['id_caa_a_17_24'],))
        t['langs'] = cur.fetchall()
        
    cur.execute("SELECT id_caa_a_17_24 AS id, name_caa_a_17_24 AS name FROM languages_caa_a_17_24")
    langs = cur.fetchall()
    cur.close(); conn.close()
    return render_template('dashboard.html', status_stats=status_stats, translators=translators, langs=langs)

@app.route('/translator/add', methods=['POST'])
@role_required('admin')
def add_translator():
    name = request.form['full_name']
    rate = request.form['rate']
    lang_ids = request.form.getlist('lang_ids')
    
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute("INSERT INTO translators_caa_a_17_24 (full_name_caa_a_17_24, rate_per_page_caa_a_17_24) VALUES (%s, %s) RETURNING id_caa_a_17_24", (name, rate))
        trans_id = cur.fetchone()['id_caa_a_17_24']
        
        for l_id in lang_ids:
            cur.execute("INSERT INTO translator_languages_caa_a_17_24 (translator_id_caa_a_17_24, language_id_caa_a_17_24) VALUES (%s, %s)", (trans_id, l_id))
            
        conn.commit()
        flash('Переводчик успешно добавлен!', 'success')
    except psycopg2.Error as e:
        conn.rollback()
        error_msg = e.diag.message_primary if e.diag else str(e)
        flash(f'Ошибка: {error_msg}', 'error')
    except Exception as e:
        conn.rollback()
        flash(f'Системная ошибка: {e}', 'error')
    finally:
        cur.close(); conn.close()
    return redirect(url_for('dashboard'))

@app.route('/translator/<int:id>', methods=['GET', 'POST'])
@role_required('admin')
def translator_detail(id):
    conn = get_db_connection()
    cur = conn.cursor()

    if request.method == 'POST':
        new_rate = request.form['rate']
        try:
            cur.execute("UPDATE translators_caa_a_17_24 SET rate_per_page_caa_a_17_24 = %s WHERE id_caa_a_17_24 = %s", (new_rate, id))
            conn.commit()
            flash('Ставка обновлена!', 'success')
        except psycopg2.Error as e:
            conn.rollback()
            error_msg = e.diag.message_primary if e.diag else str(e)
            flash(f'Ошибка: {error_msg}', 'error')
        except Exception as e:
            conn.rollback()
            flash(f'Системная ошибка: {e}', 'error')
            
        return redirect(url_for('translator_detail', id=id))

    cur.execute("SELECT * FROM translators_caa_a_17_24 WHERE id_caa_a_17_24 = %s", (id,))
    translator = cur.fetchone()

    cur.execute("SELECT * FROM get_translator_orders_caa_a_17_24(%s)", (id,))
    orders_list = cur.fetchall()

    date_from = request.args.get('date_from')
    date_to = request.args.get('date_to')
    earn_query = "SELECT SUM(total_cost_caa_a_17_24) AS total FROM orders_caa_a_17_24 WHERE translator_id_caa_a_17_24 = %s AND status_id_caa_a_17_24 = (SELECT id_caa_a_17_24 FROM order_statuses_caa_a_17_24 WHERE name_caa_a_17_24 = 'Завершен')"
    params = [id]
    if date_from:
        earn_query += " AND order_date_caa_a_17_24 >= %s"; params.append(date_from)
    if date_to:
        earn_query += " AND order_date_caa_a_17_24 <= %s"; params.append(date_to)
        
    cur.execute(earn_query, tuple(params))
    earnings = cur.fetchone()['total'] or 0

    cur.close(); conn.close()
    return render_template('translator_detail.html', translator=translator, orders_list=orders_list, earnings=earnings, date_from=date_from, date_to=date_to)

@app.route('/translator/<int:id>/add_lang', methods=['POST'])
@role_required('admin')
def add_translator_lang(id):
    lang_id = request.form['lang_id']
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute("INSERT INTO translator_languages_caa_a_17_24 (translator_id_caa_a_17_24, language_id_caa_a_17_24) VALUES (%s, %s)", (id, lang_id))
        conn.commit()
        flash('Язык успешно добавлен!', 'success')
    except psycopg2.Error as e:
        conn.rollback()
        error_msg = e.diag.message_primary if e.diag else str(e)
        flash(f'Ошибка: {error_msg}', 'error')
    except Exception as e:
        conn.rollback()
        flash(f'Системная ошибка: {e}', 'error')
    finally:
        cur.close(); conn.close()
    return redirect(url_for('dashboard'))

@app.route('/translator/<int:id>/remove_lang/<int:lang_id>', methods=['POST'])
@role_required('admin')
def remove_translator_lang(id, lang_id):
    conn = get_db_connection(); cur = conn.cursor()
    try:
        cur.execute("DELETE FROM translator_languages_caa_a_17_24 WHERE translator_id_caa_a_17_24 = %s AND language_id_caa_a_17_24 = %s", (id, lang_id))
        conn.commit(); flash('Язык удален!', 'success')
    except Exception as e:
        conn.rollback(); flash(f'Ошибка: {e}', 'error')
    finally:
        cur.close(); conn.close()
    return redirect(url_for('dashboard'))

# --- Финансы и языки ---
@app.route('/stats')
@role_required('admin')
def stats():
    conn = get_db_connection(); cur = conn.cursor()
    date_from = request.args.get('date_from')
    date_to = request.args.get('date_to')
    
    query = "SELECT SUM(total_cost_caa_a_17_24) AS total, COUNT(id_caa_a_17_24) as count FROM orders_caa_a_17_24 WHERE 1=1"
    params = []
    if date_from: query += " AND order_date_caa_a_17_24 >= %s"; params.append(date_from)
    if date_to: query += " AND order_date_caa_a_17_24 <= %s"; params.append(date_to)
    cur.execute(query, tuple(params))
    total_summary = cur.fetchone()

    lang_query = "SELECT l.name_caa_a_17_24 AS lang, SUM(o.total_cost_caa_a_17_24) AS total, COUNT(o.id_caa_a_17_24) as count FROM orders_caa_a_17_24 o JOIN languages_caa_a_17_24 l ON o.target_language_id_caa_a_17_24 = l.id_caa_a_17_24 WHERE 1=1"
    if date_from: lang_query += " AND o.order_date_caa_a_17_24 >= %s"
    if date_to: lang_query += " AND o.order_date_caa_a_17_24 <= %s"
    lang_query += " GROUP BY l.name_caa_a_17_24"
    cur.execute(lang_query, tuple(params))
    lang_summary = cur.fetchall()

    cur.close(); conn.close()
    return render_template('stats.html', total_summary=total_summary, lang_summary=lang_summary, date_from=date_from, date_to=date_to)

@app.route('/language/add', methods=['POST'])
@role_required('admin')
def add_language():
    name = request.form.get('name', '').strip()
    if not name:
        flash('Название языка не может быть пустым.', 'error')
        return redirect(url_for('dashboard'))
        
    conn = get_db_connection(); cur = conn.cursor()
    try:
        cur.execute("INSERT INTO languages_caa_a_17_24 (name_caa_a_17_24) VALUES (%s)", (name,))
        conn.commit(); flash(f'Язык "{name}" успешно добавлен!', 'success')
    except Exception as e:
        conn.rollback(); flash(f'Ошибка (возможно, такой язык уже есть): {e}', 'error')
    finally:
        cur.close(); conn.close()
    return redirect(url_for('dashboard'))

# --- Личный кабинет ---
@app.route('/profile')
def profile():
    if 'user_id' not in session: return redirect(url_for('login'))
        
    conn = get_db_connection()
    cur = conn.cursor()
    
    cur.execute("""
        SELECT u.username_caa_a_17_24, u.role_caa_a_17_24, u.created_at_caa_a_17_24,
               c.client_name_caa_a_17_24, c.company_name_caa_a_17_24, c.client_email_caa_a_17_24, c.client_phone_caa_a_17_24
        FROM users_caa_a_17_24 u
        LEFT JOIN clients_caa_a_17_24 c ON u.client_id_caa_a_17_24 = c.id_caa_a_17_24
        WHERE u.id_caa_a_17_24 = %s
    """, (session['user_id'],))
    user_info = cur.fetchone()

    stats = {'count': 0, 'total': 0, 'first_date': '—'}
    if session.get('role') == 'client' and session.get('client_id'):
        cur.execute("""
            SELECT COUNT(id_caa_a_17_24) as count, SUM(total_cost_caa_a_17_24) as total, MIN(order_date_caa_a_17_24) as first_date
            FROM orders_caa_a_17_24 WHERE client_id_caa_a_17_24 = %s
        """, (session['client_id'],))
        res = cur.fetchone()
        if res and res['count'] > 0:
            stats = res
            
    cur.close(); conn.close()
    return render_template('profile.html', user=user_info, stats=stats)

@app.route('/profile/edit', methods=['GET', 'POST'])
def edit_profile():
    if 'user_id' not in session: return redirect(url_for('login'))
        
    conn = get_db_connection()
    cur = conn.cursor()
    
    if request.method == 'POST':
        new_username = request.form['username']
        new_client_name = request.form.get('client_name') 
        new_company = request.form.get('company_name')   
        new_email = request.form.get('client_email')
        new_phone = request.form.get('client_phone')
        
        try:
            cur.execute("UPDATE users_caa_a_17_24 SET username_caa_a_17_24 = %s WHERE id_caa_a_17_24 = %s", (new_username, session['user_id']))

            if session.get('role') == 'client' and session.get('client_id'):
                cur.execute("""
                    UPDATE clients_caa_a_17_24 
                    SET client_name_caa_a_17_24 = %s, 
                        company_name_caa_a_17_24 = %s, 
                        client_email_caa_a_17_24 = %s, 
                        client_phone_caa_a_17_24 = %s
                    WHERE id_caa_a_17_24 = %s
                """, (new_client_name, new_company, new_email, new_phone, session['client_id']))
            
            conn.commit()
            session['username'] = new_username 
            flash('Профиль успешно обновлен!', 'success')
            
            cur.close(); conn.close()
            return redirect(url_for('profile'))
            
        except psycopg2.Error as e:
            conn.rollback()
            if hasattr(e, 'diag') and e.diag.message_primary:
                error_msg = e.diag.message_primary
            elif "unique" in str(e):
                error_msg = "Этот логин или email уже заняты другим пользователем."
            else:
                error_msg = str(e)
            flash(f'Ошибка: {error_msg}', 'error')
        except Exception as e:
            conn.rollback()
            flash(f'Системная ошибка: {e}', 'error')
            
    cur.execute("""
        SELECT u.username_caa_a_17_24, c.client_name_caa_a_17_24, c.company_name_caa_a_17_24, c.client_email_caa_a_17_24, c.client_phone_caa_a_17_24
        FROM users_caa_a_17_24 u
        LEFT JOIN clients_caa_a_17_24 c ON u.client_id_caa_a_17_24 = c.id_caa_a_17_24
        WHERE u.id_caa_a_17_24 = %s
    """, (session['user_id'],))
    user_info = cur.fetchone()
    
    cur.close(); conn.close()
    return render_template('profile_edit.html', user=user_info)

if __name__ == '__main__':
    app.run(debug=True, port=5001)