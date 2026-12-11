from flask import Flask, render_template, request, redirect, session
import psycopg

#метод "POST" - THIS IS отправка данных прямо на сервер, откуда потом при логине происходит запрос "GET"
#метод "GET" - THIS IS отправка данных прямо на сервер, откуда потом при логине происходит запрос "POST"


app = Flask(__name__)
app.secret_key = "secret123"

#данные моей бд
DB = "dbname=users_db user=postgres password=141011 host=localhost port=5432"

#конн к бдшке
def db():
    return psycopg.connect(DB)


# таблица,которая создается 1 раз при помощи IF NOT EXISTS, login UNIQUE — база сама не даст сделать дубликат
with db() as conn:
    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id SERIAL PRIMARY KEY,
            login TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            name TEXT NOT NULL
        )
    """)

#деф страница,после которая переводит на login, потому что деф страница начинается с hhtp://127.0.0.1:5000,но нам нужен определенный адрес поэтому там нужено перенаправление на /login
@app.route("/")
def index():
    return redirect("/login")


@app.route("/login", methods=["GET", "POST"])
def login():
    error = ""

    if request.method == "POST":
        login = request.form["login"]
        password = request.form["password"]

        with db() as conn:
            # введенные данные идут отдельно, защита от sql- атак(инъекций)
            # в этом случае нельзя использовать f"" - string
            row = conn.execute(
                "SELECT name FROM users WHERE login=%s AND password=%s",
                (login, password)
            ).fetchone()
            #проверяет правельный логин(пароль) или нет
        if row:
            session["name"] = row[0]
            return redirect("/cabinet")
        else:
            error = "Неверный логин или пароль!"

    return render_template("login.html", error=error)

#регистрация пользователя по ссылке hhtp://127.0.0.1:5000/register(5000 host),(/register - это доп к ссылке что бы она перевела по другому адрессу)
@app.route("/register", methods=["GET", "POST"])
def register():
    error = ""
    if request.method == "POST":
        name = request.form["name"]
        login = request.form["login"]
        password = request.form["password"]
        #просматривает занят ли логин пользователя или нет(через бд)
        with db() as conn:
            row = conn.execute("SELECT id FROM users WHERE login=%s", (login,)).fetchone()
            #условия
            if row:
                error = "Этот логин уже занят!"
            elif len(password) < 4:
                error = "Пароль минимум 4 символа!"
            #если все совпадает то тогда подставляются (login,password,name,), а вскоре добавляются в бд
            else:
                conn.execute(
                    "INSERT INTO users (login, password, name) VALUES (%s, %s, %s)",
                    (login, password, name)
                )

                return redirect("/login")

    return render_template("register.html", error=error)


@app.route("/cabinet")
def home():
    if "name" not in session:
        return redirect("/login")   
    return render_template("cabinet.html", name=session["name"])


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")


if __name__ == "__main__":
    app.run(debug=True)