#!/usr/bin/env python3

from flask import Flask, make_response, jsonify, session
from flask_migrate import Migrate

from models import db, Article, User, ArticleSchema, UserSchema

app = Flask(__name__)
app.secret_key = b'Y\xf1Xz\x00\xad|eQ\x80t \xca\x1a\x10K'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///app.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.json.compact = False

migrate = Migrate(app, db)

db.init_app(app)

# Maximum number of articles a visitor may read before hitting the paywall.
MAX_FREE_ARTICLES = 3

@app.route('/clear')
def clear_session():
    session['page_views'] = 0
    return {'message': '200: Successfully cleared session data.'}, 200

@app.route('/articles')
def index_articles():
    articles = [ArticleSchema().dump(a) for a in Article.query.all()]
    return make_response(articles)

@app.route('/articles/<int:id>')
def show_article(id):
    # Step 1: on a visitor's first request, start their page view counter at 0.
    session['page_views'] = session.get('page_views') or 0

    # Step 2: count this request before checking the limit.
    session['page_views'] += 1

    # Step 3: within the free limit -> return the article as JSON.
    if session['page_views'] <= MAX_FREE_ARTICLES:
        article = Article.query.filter(Article.id == id).first()
        if article is None:
            return {'message': 'Article not found'}, 404
        return make_response(ArticleSchema().dump(article), 200)

    # Over the limit -> paywall: 401 with the exact message the React client checks for.
    return {'message': 'Maximum pageview limit reached'}, 401


if __name__ == '__main__':
    app.run(port=5555)