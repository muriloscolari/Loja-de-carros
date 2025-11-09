import sys
from app import app, db, User

def create_database():
    """Cria as tabelas do banco de dados."""
    with app.app_context():
        print("Criando tabelas no banco de dados...")
        db.create_all()
        print("Tabelas criadas com sucesso.")

def create_admin(username):
    """Cria um usuário administrador."""
    if not username:
        print("Nome de usuário não pode ser vazio.")
        return
        
    with app.app_context():
        if User.query.filter_by(username=username).first():
            print(f"Usuário '{username}' já existe.")
            return

        admin_user = User(
            username=username,
            is_admin=True,
            first_login=True # Admin também define a senha no primeiro login
        )
        db.session.add(admin_user)
        db.session.commit()
        print(f"Usuário administrador '{username}' criado com sucesso.")
        print("Faça o primeiro login com a senha 'temporary' para definir sua senha final.")

if __name__ == '__main__':
    if len(sys.argv) > 1:
        command = sys.argv[1]
        if command == 'create_db':
            create_database()
        elif command == 'create_admin':
            if len(sys.argv) > 2:
                create_admin(sys.argv[2])
            else:
                print("Uso: python manage.py create_admin <username>")
        else:
            print(f"Comando desconhecido: {command}")
    else:
        print("Uso: python manage.py [create_db|create_admin <username>]")
