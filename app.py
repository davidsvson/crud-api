from flask import Flask, jsonify, request
from flask_jwt_extended import create_access_token, JWTManager, jwt_required, get_jwt_identity
from flask_bcrypt import Bcrypt

app = Flask(__name__)

app.config["JWT_SECRET_KEY"] = "super-hemlig-kod"
jwt = JWTManager(app)
bcrypt = Bcrypt(app)

books = {
    1: {"id" : 1, "title" : "Python for beginners", "author" : "Adrian"},
    2: {"id" : 2, "title" : "Java for those that like to type", "author" : "Angelica"}
}

hashed_password_david = bcrypt.generate_password_hash("123456").decode('utf-8')
hashed_password_susan = bcrypt.generate_password_hash("pasword").decode('utf-8')

print(hashed_password_david)
print(hashed_password_susan)

users = {
    "david" : hashed_password_david,
    "susan" : hashed_password_susan
}

next_id = 3


@app.route("/login", methods=["POST"])
def login():
    username = request.json.get("username")
    password = request.json.get("password")
   
    stored_hashed_password = users.get(username)
   
    if not bcrypt.check_password_hash(stored_hashed_password, password):
        return jsonify({"msg": "Bad username or password"}), 401
    
    access_token = create_access_token(identity=username)
    return jsonify(access_token=access_token)
    

# CRUD - create , read, update, delete

@app.route('/', methods=['GET'])
def get_hello():
    return 'Hello'

# CREATE
@app.route('/books', methods=['POST'])
def create_book():
    global next_id
    new_book_data = request.get_json()
    
    if "title" not in new_book_data or "author" not in new_book_data:
        return jsonify({"error": "missing attributes"}), 404

    new_book = {
        "id" : next_id,
        "title" : new_book_data["title"],
        "author": new_book_data["author"]
    }
    
    books[next_id] = new_book
    next_id += 1
    return jsonify(new_book), 201


# READ
@app.route('/books', methods=['GET'])
def get_books():
    return jsonify(list(books.values()))

@app.route('/books/<int:book_id>', methods=['GET'])
@jwt_required()
def get_book(book_id):
    book = books.get(book_id)
    if book is None: 
         return jsonify({"error": "Book not found"}), 404
     
     
    current_user = get_jwt_identity()
    print(f" User: {current_user}")
    return jsonify(book)

# UPDATE
@app.route('/books/<int:book_id>', methods=['PUT'])
def update_book(book_id):
    book = books.get(book_id)
    if book is None: 
         return jsonify({"error": "Book not found"}), 404
     
    updated_data = request.get_json()
    if "title" in updated_data:
        book["title"] = updated_data["title"]
    if "author" in updated_data:
        book["author"] = updated_data["author"]
    
    return jsonify(book)


# DELETE
@app.route('/books/<int:book_id>', methods=['DELETE'])
def delete_book(book_id):
    if book_id in books:
        del books[book_id]
        return jsonify({"message": "book deleted"}), 200
    return jsonify({"error": "book not found"}), 404


if __name__ == '__main__':
    app.run(debug=True)