from flask import Blueprint, render_template, request, redirect, url_for, session

bp = Blueprint('auth', __name__, url_prefix='/auth')

users = {
  "silverio" : "mypassword123"
}

@bp.route('/', methods=['POST'])
def authenticate():
  data = dict()

  if request.method == "POST":
    data = request.form
  else:
    return "ERR"

  # check to make sure there isn't tampering with the passwords
  if not (len(users) and "username" in data and "password" in data):
    return redirect(url_for('auth.login', status="Login Error"))

  if data["username"] not in users or users[data["username"]] != data["password"]:
    return redirect(url_for('auth.login', status="Incorrect Login"))

  session["name"] = data["username"]
  return redirect(url_for('index'))


@bp.route('/login', methods=['GET'])
def login():
  
  if session.get("name") != None: 
    return redirect(url_for('index'))

  status = request.args.get("status")

  args = {
    "status" : ""
  }

  if status != None: 
    args["status"] = status

  return render_template('auth/login.html', args=args)

@bp.route('/logout', methods=['POST'])
def logout():
  session["name"] = None
  return redirect(url_for('auth.login'))

