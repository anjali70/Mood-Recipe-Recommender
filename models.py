from flask_sqlalchemy import SQLAlchemy
import datetime

db = SQLAlchemy()

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(160), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    diet_pref = db.Column(db.String(40), default="none")     # vegetarian/vegan/keto/…
    cuisine_pref = db.Column(db.String(40), default="any")   # indian/italian/…
    favorites = db.relationship("Favorite", backref="user", lazy=True)

class MoodEntry(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    mood = db.Column(db.String(32), nullable=False)
    note = db.Column(db.Text)
    date = db.Column(db.Date, default=datetime.date.today)

class Favorite(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    recipe_id = db.Column(db.Integer, nullable=False)
    title = db.Column(db.String(255))
    image = db.Column(db.String(255))
    url = db.Column(db.String(255))
    cuisine = db.Column(db.String(128))

class Rating(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    recipe_id = db.Column(db.Integer, nullable=False)
    value = db.Column(db.Integer, default=0)  # 1-5
    mood = db.Column(db.String(32))

class Preference(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    mood = db.Column(db.String(32), nullable=False)
    keyword = db.Column(db.String(64), nullable=False)
    count = db.Column(db.Integer, default=1)
