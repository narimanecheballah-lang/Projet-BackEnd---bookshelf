import os
from datetime import datetime
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, flash

from dotenv import load_dotenv
load_dotenv()

app = Flask(__name__)
app.config["SECRET_KEY"] = "RURU"
app.config["PERMANENT_SESSION_LIFETIME"] = 3600

books = []
users = []
next_book_id = 1
next_user_id = 1

def init_sample_data():
    global books, next_book_id, users, next_user_id
    
    books = [
        {"id": 1, "title": "Dune", "author": "Frank Herbert", "year": 1965, "description": "Épopée spatiale sur la planète désertique Arrakis."},
        {"id": 2, "title": "1984", "author": "George Orwell", "year": 1949, "description": "Roman dystopique sur une société totalitaire."},
        {"id": 3, "title": "Le Petit Prince", "author": "Antoine de Saint-Exupéry", "year": 1943, "description": "Conte philosophique pour enfants et adultes."},
        {"id": 4, "title": "Fondation", "author": "Isaac Asimov", "year": 1951, "description": "Premier tome du cycle de Fondation."},
        {"id": 5, "title": "Le Seigneur des Anneaux", "author": "J.R.R. Tolkien", "year": 1954, "description": "Trilogie fantastique épique."},
    ]
    next_book_id = 6
    
    users = [
        {"id": 1, "username": "admin", "password": "admin123", "email": "admin@bookshelf.com"},
        {"id": 2, "username": "lecteur", "password": "lecteur123", "email": "lecteur@bookshelf.com"},
        {"id": 3, "username": "narimane", "password": "ruru123", "email": "narimaneruru.com"}
    ]
    next_user_id = 4





def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if "user_id" not in session:
            flash("Veuillez vous connecter pour accéder à cette page.", "error")
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated_function

#contexte pour tout les templates 
@app.context_processor
def inject_now():
    current_year = datetime.now().year
    return {
        'now': datetime.now(),
        'current_year': current_year
    }




init_sample_data()

@app.route("/")
def home():
    """Page d'accueil - Redirige vers le dashboard si connecté, sinon vers login"""
    if "user_id" in session:
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))

@app.route("/login", methods=["GET", "POST"])
def login():
    
    #si deja connecté alors on redirige vers le dashboard 
    if "user_id" in session:
        return redirect(url_for("dashboard"))
    
    if request.method == "GET":
        return render_template("login.html")
    








#traitement des formulaires
    username = request.form.get("username", "").strip()
    password = request.form.get("password", "").strip()
    
    errors = []
    if not username:
        errors.append("Le nom d'utilisateur est obligatoire")
    if not password:
        errors.append("Le mot de passe est obligatoire")
    
    if errors:
        return render_template("login.html", errors=errors, username=username)
    



################


    user = next((u for u in users if u["username"] == username and u["password"] == password), None)
    
    if not user:
        flash("nom d'utilisateur ou mot de passe incorrect", "error")
        return render_template("login.html", username=username)
    
    session["user_id"] = user["id"]
    session["username"] = user["username"]
    flash(f"Bienvenue {user['username']} !", "success")
    
    return redirect(url_for("dashboard"))

@app.route("/logout")
def logout():
    session.clear()
    flash("vous avez eté deconnecté", "info")
    return redirect(url_for("login"))

@app.route("/dashboard")
@login_required
def dashboard():
    return render_template(
        "dashboard.html",
        username=session.get("username"),
        book_count=len(books)
    )

@app.route("/books")
@login_required
def books_list():
    global books
    
    #recapuration des parametres
    page = request.args.get("page", 1, type=int)
    per_page = 5
    search = request.args.get("search", "").strip()
    author = request.args.get("author", "").strip()
    
#filtrage 
    filtered_books = books.copy()
    
    if search:
        filtered_books = [b for b in filtered_books if search.lower() in b["title"].lower()]
    
    if author:
        filtered_books = [b for b in filtered_books if author.lower() in b["author"].lower()]
    
#pagination 
    total = len(filtered_books)
    total_pages = (total + per_page - 1) // per_page
    page = max(1, min(page, total_pages))
    
    start_idx = (page - 1) * per_page
    end_idx = min(start_idx + per_page, total)
    
    paginated_books = filtered_books[start_idx:end_idx]
    
    # liste des auteurs uniques pour le filtre
    all_authors = sorted(list(set(b["author"] for b in books)))
    
    return render_template(
        "books.html",
        books=paginated_books,
        page=page,
        total_pages=total_pages,
        total=total,
        search=search,
        author=author,
        all_authors=all_authors,
        per_page=per_page
    )

@app.route("/books/<int:book_id>")
@login_required
def book_detail(book_id):
    # Recherche du livre
    book = next((b for b in books if b["id"] == book_id), None)
    
    if not book:
        flash("livre non trouvé.", "error")
        return render_template("404.html"), 404
    
    return render_template("book_detail.html", book=book)

@app.route("/books/new", methods=["GET", "POST"])
@login_required
def new_book():
    global next_book_id
    
    if request.method == "GET":
        return render_template("book_form.html", book=None)
    
    # on recupere les données du formulaire 
    title = request.form.get("title", "").strip()
    author = request.form.get("author", "").strip()
    year = request.form.get("year", "").strip()
    description = request.form.get("description", "").strip()
    
    errors = []
    
    if not title:
        errors.append("Le titre est requis.")
    elif len(title) < 2:
        errors.append("Le titre doit faire au moins 2 caractères.")
    
    if not author:
        errors.append("lauteur est demandé")
    elif len(author) < 2:
        errors.append("Le nom de l'auteur doit faire au moins 2 caractères.")
    
    if not year:
        errors.append("lannee est demandée")
    elif not year.isdigit():
        errors.append("L'année doit être un nombre.")
    else:
        year_int = int(year)
        current_year = datetime.now().year
        if year_int < 1000 or year_int > current_year + 5:
            errors.append(f"L'année doit être entre 1000 et {current_year + 5}.")
    
    if errors:
        return render_template("book_form.html", 
                             book={"title": title, "author": author, 
                                   "year": year, "description": description},
                             errors=errors)
    
    #creation dun nv livre 
    new_book = {
        "id": next_book_id,
        "title": title,
        "author": author,
        "year": int(year),
        "description": description
    }
    
    books.append(new_book)
    next_book_id += 1
    
    flash(f"Livre « {title} » ajoutéé avec succés!", "success")
    return redirect(url_for("book_detail", book_id=new_book["id"]))

@app.route("/books/<int:book_id>/edit", methods=["GET", "POST"])
@login_required
def edit_book(book_id):
    #recherche du livre 
    book = next((b for b in books if b["id"] == book_id), None)
    
    if not book:
        flash("Livre non trouvé.", "error")
        return redirect(url_for("books_list"))
    
    if request.method == "GET":
        return render_template("book_form.html", book=book)
    
    #recuperatio des donnees du formulaire 
    title = request.form.get("title", "").strip()
    author = request.form.get("author", "").strip()
    year = request.form.get("year", "").strip()
    description = request.form.get("description", "").strip()
    
    #validation des donnes 
    #Dans mon cas j'ai choisis lerreur de nb de caractere min 2 pour le titre et lauteur
    errors = []
    
    if not title:
        errors.append("Le titre est requis")
    elif len(title) < 2:
        errors.append("Le titre doit faire au moins 2 caracteres")
    
    if not author:
        errors.append("lauteur est requis")
    elif len(author) < 2:
        errors.append("Le nom de l'auteur doit faire au moins 2 caractees")
    
    if not year:
        errors.append("lannéé est demandée")
    elif not year.isdigit():
        errors.append("lanne doit etre un nombre")
    else:
        year_int = int(year)
        current_year = datetime.now().year
        if year_int < 1000 or year_int > current_year + 5:
            errors.append(f"L'année doit être entre 1000 et {current_year + 5}.")
    
    if errors:
        return render_template("book_form.html", 
                             book={"id": book_id, "title": title, "author": author, 
                                   "year": year, "description": description},
                             errors=errors)
    
    #apres avoir declarer les erreurs, lutulisateur peut modifier et mettre les nvl donnees correctes 
    #maj du livre 
    book["title"] = title
    book["author"] = author
    book["year"] = int(year)
    book["description"] = description
    
    flash(f"Livre « {title} » Youpiiii cest modifiéééé avec succees", "success")
    return redirect(url_for("book_detail", book_id=book_id))

#route suppresion dun livre 
@app.route("/books/<int:book_id>/delete", methods=["POST"])
@login_required
def delete_book(book_id):
    """Supprimer un livre"""
    global books
    
    #premiere etape on cherche le livre
    book = next((b for b in books if b["id"] == book_id), None)
    
    if not book:
        flash("Livre non trouvé.", "error")
        return redirect(url_for("books_list"))
    
    #ensuite on procede a sa suppression 
    books = [b for b in books if b["id"] != book_id]
    
    flash(f"Livre « {book['title']} » supprimé avec succes", "success")
    return redirect(url_for("books_list"))

#erreurs
#On a une erreur 404 quand lurl est pas bonne et 500 pour les erreurs serveurs
@app.errorhandler(404)
def page_not_found(error):
    return render_template('404.html'), 404

@app.errorhandler(500)
def internal_server_error(error):
    return render_template('500.html'), 500


if __name__ == "__main__":
    app.run(debug=True, port=5000)