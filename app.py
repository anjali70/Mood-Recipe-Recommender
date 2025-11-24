from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
import requests
from textblob import TextBlob
import datetime

app = Flask(__name__)
app.secret_key = "supersecretkey"

# ✅ Database setup
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///mood_recipes.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
db = SQLAlchemy(app)

# ✅ Flask-Login setup
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"   # redirect here if not logged in

# ✅ User model
class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(150), nullable=False)
    moods = db.relationship("MoodHistory", backref="user", lazy=True)
    favorites = db.relationship("FavoriteRecipe", backref="user", lazy=True)

# ✅ Mood history
class MoodHistory(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    mood = db.Column(db.String(50), nullable=False)
    date = db.Column(db.DateTime, default=datetime.datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)

# ✅ Favorite recipes
class FavoriteRecipe(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(255), nullable=False)
    image = db.Column(db.String(500))
    link = db.Column(db.String(500))
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)

# ✅ Spoonacular API
API_KEY = "9be0f286837d4b089dc34dd8129c1942"
API_URL = "https://api.spoonacular.com/recipes/complexSearch"

def get_recipes(query, diet=None):
    params = {
        "apiKey": API_KEY,
        "query": query,
        "number": 6,
        "addRecipeInformation": True
    }
    if diet:
        params["diet"] = diet

    response = requests.get(API_URL, params=params)
    if response.status_code == 200:
        return response.json().get("results", [])
    return []

# ✅ NLP Mood Detector
def detect_mood(text):
    analysis = TextBlob(text)
    if analysis.sentiment.polarity > 0.2:
        return "happy"
    elif analysis.sentiment.polarity < -0.2:
        return "sad"
    else:
        return "neutral"

# ✅ Flask-Login user loader
@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# ---------- ROUTES ----------

@app.route("/")
def home():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))
    return render_template("index.html")

# ✅ Register
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = generate_password_hash(request.form["password"])
        if User.query.filter_by(username=username).first():
            flash("Username already exists!", "danger")
            return redirect(url_for("register"))
        user = User(username=username, password=password)
        db.session.add(user)
        db.session.commit()
        flash("Account created! Please log in.", "success")
        return redirect(url_for("login"))
    return render_template("register.html")

# ✅ Login
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        user = User.query.filter_by(username=username).first()
        if user and check_password_hash(user.password, password):
            login_user(user)
            flash("Login successful!", "success")
            return redirect(url_for("dashboard"))
        else:
            flash("Invalid credentials", "danger")
    return render_template("login.html")

# ✅ Logout
@app.route("/logout")
@login_required
def logout():
    logout_user()
    flash("Logged out successfully.", "info")
    return redirect(url_for("home"))

# ✅ Dashboard
@app.route("/dashboard", methods=["GET", "POST"])
@login_required
def dashboard():
    recipes = []
    mood = None
    if request.method == "POST":
        text = request.form["mood"]
        diet = request.form.get("diet")
        mood = detect_mood(text)

        new_mood = MoodHistory(mood=mood, user_id=current_user.id)
        db.session.add(new_mood)
        db.session.commit()

        recipes = get_recipes(mood, diet)

    return render_template("dashboard.html", recipes=recipes, mood=mood)

# ✅ Save favorites
@app.route("/favorite", methods=["POST"])
@login_required
def favorite():
    title = request.form["title"]
    image = request.form["image"]
    link = request.form["link"]
    fav = FavoriteRecipe(title=title, image=image, link=link, user_id=current_user.id)
    db.session.add(fav)
    db.session.commit()
    flash("Recipe added to favorites!", "success")
    return redirect(url_for("dashboard"))

# ✅ View favorites
@app.route("/favorites")
@login_required
def favorites():
    favs = FavoriteRecipe.query.filter_by(user_id=current_user.id).all()
    return render_template("favorites.html", favs=favs)

# ✅ Mood history + charts
@app.route("/history")
@login_required
def history():
    moods = MoodHistory.query.filter_by(user_id=current_user.id).all()
    return render_template("history.html", moods=moods)

# ✅ Run app
if __name__ == "__main__":
    with app.app_context():
        db.create_all()   # works in Flask 3.x
    app.run(debug=True)
