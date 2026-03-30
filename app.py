from flask import Flask, render_template, request, redirect, url_for
from db import get_connection
from datetime import date
from dateutil.relativedelta import relativedelta

app = Flask(__name__)

# ─── Dashboard ───────────────────────────────────────────────
@app.route('/')
def index():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    # 1. Total members
    cursor.execute("SELECT COUNT(*) AS total FROM members")
    total_members = cursor.fetchone()['total']

    # 2. Active memberships
    cursor.execute("SELECT COUNT(*) AS total FROM memberships WHERE status = 'active'")
    active_memberships = cursor.fetchone()['total']

    # 3. Expired memberships
    cursor.execute("SELECT COUNT(*) AS total FROM memberships WHERE end_date < CURDATE()")
    expired_memberships = cursor.fetchone()['total']

    # 4. Revenue this month
    cursor.execute("""
        SELECT COALESCE(SUM(amount), 0) AS total
        FROM payments
        WHERE MONTH(payment_date) = MONTH(CURDATE())
          AND YEAR(payment_date)  = YEAR(CURDATE())
    """)
    monthly_revenue = cursor.fetchone()['total']

    conn.close()
    return render_template('index.html',
                           total_members=total_members,
                           active_memberships=active_memberships,
                           expired_memberships=expired_memberships,
                           monthly_revenue=monthly_revenue)

# ─── Members ─────────────────────────────────────────────────
@app.route('/members')
def members():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT m.member_id, m.name, m.phone, m.email, m.join_date,
               t.name AS trainer_name
        FROM members m
        LEFT JOIN trainers t ON m.trainer_id = t.trainer_id
    """)
    all_members = cursor.fetchall()
    conn.close()
    return render_template('members.html', members=all_members)

@app.route('/add_member', methods=['GET', 'POST'])
def add_member():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    if request.method == 'POST':
        name       = request.form['name']
        phone      = request.form['phone']
        email      = request.form['email']
        trainer_id = request.form['trainer_id']
        cursor.execute("""
            INSERT INTO members (name, phone, email, trainer_id)
            VALUES (%s, %s, %s, %s)
        """, (name, phone, email, trainer_id))
        conn.commit()
        conn.close()
        return redirect(url_for('members'))

    cursor.execute("SELECT trainer_id, name FROM trainers")
    trainers = cursor.fetchall()
    conn.close()
    return render_template('add_member.html', trainers=trainers)

@app.route('/delete_member/<int:id>')
def delete_member(id):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("DELETE FROM members WHERE member_id = %s", (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('members'))

# ─── Trainers ────────────────────────────────────────────────
@app.route('/trainers')
def trainers():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM trainers")
    all_trainers = cursor.fetchall()
    conn.close()
    return render_template('trainers.html', trainers=all_trainers)

# ─── Plans ───────────────────────────────────────────────────
@app.route('/plans')
def plans():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM plans")
    all_plans = cursor.fetchall()
    conn.close()
    return render_template('plans.html', plans=all_plans)

# ─── Assign Membership ───────────────────────────────────────
@app.route('/assign_membership', methods=['GET', 'POST'])
def assign_membership():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    if request.method == 'POST':
        member_id  = request.form['member_id']
        plan_id    = request.form['plan_id']
        start_date = request.form['start_date']

        # Auto-calculate end_date based on plan duration
        cursor.execute("SELECT duration_months FROM plans WHERE plan_id = %s", (plan_id,))
        plan = cursor.fetchone()
        start = date.fromisoformat(start_date)
        end = start + relativedelta(months=plan['duration_months'])

        cursor.execute("""
            INSERT INTO memberships (member_id, plan_id, start_date, end_date, status)
            VALUES (%s, %s, %s, %s, 'active')
        """, (member_id, plan_id, start_date, end))
        conn.commit()
        conn.close()
        return redirect(url_for('assign_membership'))

    cursor.execute("SELECT member_id, name FROM members")
    all_members = cursor.fetchall()

    cursor.execute("SELECT plan_id, name, duration_months, price FROM plans")
    all_plans = cursor.fetchall()

    cursor.execute("""
        SELECT ms.membership_id, m.name AS member_name, p.name AS plan_name,
               ms.start_date, ms.end_date, ms.status
        FROM memberships ms
        JOIN members m ON ms.member_id = m.member_id
        JOIN plans p   ON ms.plan_id   = p.plan_id
        ORDER BY ms.membership_id DESC
    """)
    all_memberships = cursor.fetchall()
    conn.close()

    return render_template('assign_membership.html',
                           members=all_members,
                           plans=all_plans,
                           memberships=all_memberships)

# ─── Payments ────────────────────────────────────────────────
@app.route('/payments')
def payments():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT p.payment_id, m.name AS member_name, pl.name AS plan_name,
               p.amount, p.payment_date, p.mode
        FROM payments p
        JOIN memberships ms ON p.membership_id = ms.membership_id
        JOIN members m      ON ms.member_id    = m.member_id
        JOIN plans pl       ON ms.plan_id      = pl.plan_id
        ORDER BY p.payment_date DESC
    """)
    all_payments = cursor.fetchall()
    conn.close()
    return render_template('payments.html', payments=all_payments)

@app.route('/add_payment', methods=['GET', 'POST'])
def add_payment():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    if request.method == 'POST':
        membership_id = request.form['membership_id']
        amount        = request.form['amount']
        payment_date  = request.form['payment_date']
        mode          = request.form['mode']
        cursor.execute("""
            INSERT INTO payments (membership_id, amount, payment_date, mode)
            VALUES (%s, %s, %s, %s)
        """, (membership_id, amount, payment_date, mode))
        conn.commit()
        conn.close()
        return redirect(url_for('payments'))

    cursor.execute("""
        SELECT ms.membership_id,
               m.name AS member_name,
               p.name AS plan_name
        FROM memberships ms
        JOIN members m ON ms.member_id = m.member_id
        JOIN plans p   ON ms.plan_id   = p.plan_id
    """)
    memberships = cursor.fetchall()
    conn.close()
    return render_template('add_payment.html', memberships=memberships)

if __name__ == '__main__':
    app.run(debug=True)
