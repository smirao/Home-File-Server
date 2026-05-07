import os
from flask import Flask, redirect, url_for, session, render_template
from . import auth
from flask_session import Session

#https://flask.palletsprojects.com/en/stable/patterns/fileuploads/

def create_app(test_config=None):

  # create and configure the app
  app = Flask(__name__, instance_relative_config=True)

  
  app.config.from_mapping(
    SECRET_KEY='dev',
    DATABASE=os.path.join(app.instance_path, 'flaskr.sqlite'),
  )

  app.config["SESSION_PERMANENT"] = False     # Sessions expire when the browser is closed
  app.config["SESSION_TYPE"] = "filesystem"
  app.config['SECRET_KEY'] = 'oh_so_secret'
  Session(app)

  if test_config is None:
    # load the instance config, if it exists, when not testing
    app.config.from_pyfile('config.py', silent=True)
  else:
    # load the test config if passed in
    app.config.from_mapping(test_config)

  # ensure the instance folder exists
  os.makedirs(app.instance_path, exist_ok=True)

  app.register_blueprint(auth.bp)


  @app.route('/', methods=('GET', 'POST'))
  def home():
    if True:
      print(app.url_map)  # prints all registered routes
      return redirect(url_for('auth.login'))

  @app.route('/directory-explore',  methods=('GET', 'POST'))
  def index():
    if session.get("name") == None:
      return redirect(url_for('auth.login'))

    return render_template('main/index.html')

  return app