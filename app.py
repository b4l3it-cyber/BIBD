from flask import Flask, render_template, request, redirect, session
from werkzeug.security import generate_password_hash, check_password_hash
import pymysql
app = Flask(__name__)
db = pymysql.connect(
    host='localhost',
    user='root',
    password='',
    database='bibd_db'
)

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/tentang")
def tentang():
    return render_template("tentang.html")

@app.route('/kontak', methods=['GET', 'POST'])
def kontak():

    if request.method == 'POST':

        nama = request.form.get('nama')
        email = request.form.get('email')
        subjek = request.form.get('subjek')
        pesan = request.form.get('pesan')

        cursor = db.cursor()

        sql = """
        INSERT INTO pesan_kontak
        (nama, email, subjek, pesan)
        VALUES (%s, %s, %s, %s)
        """

        cursor.execute(
            sql,
            (nama, email, subjek, pesan)
        )

        db.commit()

        print("DATA BERHASIL DISIMPAN")

        return redirect('/kontak')

    return render_template('kontak.html')
from flask import session
app.secret_key = 'bibd_secret_key'

@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']

        cursor = db.cursor()

        sql = """
        SELECT * FROM admin
        WHERE username=%s
        """

        cursor.execute(
            sql,
            (username,)
        )

        admin = cursor.fetchone()

        if admin:
            password_db = admin[2]

            if check_password_hash(password_db, password):
                session['login'] = True
                return redirect('/dashboard')

        return "Username atau Password Salah"

    return render_template('login.html')

@app.route('/dashboard')
def dashboard():

    if 'login' not in session:
        return redirect('/login')

    cursor = db.cursor()

    cursor.execute(
        "SELECT * FROM pesan_kontak ORDER BY id DESC"
    )

    pesan = cursor.fetchall()

    total_pesan = len(pesan)

    return render_template(
        'dashboard.html',
        pesan=pesan,
        total_pesan=total_pesan
    )
@app.route('/hapus/<int:id>')
def hapus(id):

    if 'login' not in session:
        return redirect('/login')

    cursor = db.cursor()

    cursor.execute(
        "DELETE FROM pesan_kontak WHERE id=%s",
        (id,)
    )

    db.commit()

    return redirect('/dashboard')

@app.route('/logout')
def logout():

    session.clear()

    return redirect('/login')
if __name__ == "__main__":
    app.run(debug=True)

   