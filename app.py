import os
from urllib.parse import quote
from flask import Flask, render_template, redirect, url_for, request, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, logout_user, current_user, login_required
from flask_bcrypt import Bcrypt
from werkzeug.utils import secure_filename
from config import Config
from models import db, User, Vehicle, VehicleImage

# Inicialização do App
app = Flask(__name__)
app.config.from_object(Config)

# Inicialização das extensões
db.init_app(app)
bcrypt = Bcrypt(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Por favor, faça login para acessar esta página.'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Rotas da Aplicação
@app.route('/')
def index():
    # Obter parâmetros de filtro da URL
    selected_make = request.args.get('make', '')
    selected_model = request.args.get('model', '')
    selected_year = request.args.get('year', '')
    min_price = request.args.get('min_price', '')
    max_price = request.args.get('max_price', '')

    # Construir a consulta base
    query = Vehicle.query

    # Aplicar filtros
    if selected_make:
        query = query.filter(Vehicle.make == selected_make)
    if selected_model:
        query = query.filter(Vehicle.model == selected_model)
    if selected_year:
        query = query.filter(Vehicle.year == selected_year)
    if min_price:
        query = query.filter(Vehicle.price >= min_price)
    if max_price:
        query = query.filter(Vehicle.price <= max_price)

    vehicles = query.order_by(Vehicle.id.desc()).all()

    # Obter opções para os filtros
    makes = sorted([make[0] for make in db.session.query(Vehicle.make).distinct().all()])
    models = sorted([model[0] for model in db.session.query(Vehicle.model).distinct().all()])
    years = sorted([year[0] for year in db.session.query(Vehicle.year).distinct().all()], reverse=True)

    return render_template(
        'index.html', 
        vehicles=vehicles,
        makes=makes,
        models=models,
        years=years,
        selected_filters={
            'make': selected_make,
            'model': selected_model,
            'year': selected_year,
            'min_price': min_price,
            'max_price': max_price
        }
    )

@app.route('/vehicle/<int:vehicle_id>')
def vehicle_detail(vehicle_id):
    vehicle = Vehicle.query.get_or_404(vehicle_id)
    
    whatsapp_message = ""
    if vehicle.owner.show_whatsapp and vehicle.owner.whatsapp_number:
        message = f"Olá! O {vehicle.make} {vehicle.model} está disponível?"
        whatsapp_message = quote(message)

    return render_template('vehicle_detail.html', vehicle=vehicle, whatsapp_message=whatsapp_message)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        user = User.query.filter_by(username=username).first()

        if user and user.first_login:
            if password == 'temporary': # Senha temporária para o primeiro login
                login_user(user)
                flash('Este é seu primeiro login. Por favor, cadastre uma nova senha.', 'info')
                return redirect(url_for('set_password'))
            else:
                flash('Login inválido para primeiro acesso. Contate o administrador.', 'danger')
        elif user and user.check_password(password):
            login_user(user)
            return redirect(url_for('dashboard'))
        else:
            flash('Login inválido. Verifique seu usuário e senha.', 'danger')
            
    return render_template('login.html')

@app.route('/set-password', methods=['GET', 'POST'])
@login_required
def set_password():
    if not current_user.first_login:
        return redirect(url_for('index'))

    if request.method == 'POST':
        password = request.form.get('password')
        password_confirm = request.form.get('password_confirm')

        if password and password == password_confirm:
            current_user.set_password(password)
            current_user.first_login = False
            db.session.commit()
            flash('Senha cadastrada com sucesso! Você já pode usar o sistema.', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('As senhas não conferem. Tente novamente.', 'warning')

    return render_template('set_password.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Você foi desconectado.', 'info')
    return redirect(url_for('index'))

@app.route('/dashboard')
@login_required
def dashboard():
    user_vehicles = Vehicle.query.filter_by(user_id=current_user.id).all()
    return render_template('dashboard.html', vehicles=user_vehicles)

@app.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    if request.method == 'POST':
        whatsapp_number = request.form.get('whatsapp_number')
        show_whatsapp = request.form.get('show_whatsapp') == 'on'

        # Remove caracteres não numéricos do número de telefone
        if whatsapp_number:
            whatsapp_number = ''.join(filter(str.isdigit, whatsapp_number))

        current_user.whatsapp_number = whatsapp_number
        current_user.show_whatsapp = show_whatsapp
        db.session.commit()
        flash('Seu perfil foi atualizado com sucesso!', 'success')
        return redirect(url_for('profile'))

    return render_template('profile.html')

@app.route('/vehicle/add', methods=['GET', 'POST'])
@login_required
def add_vehicle():
    if request.method == 'POST':
        # Extrair dados do formulário
        make = request.form.get('make')
        model = request.form.get('model')
        year = request.form.get('year')
        mileage = request.form.get('mileage')
        color = request.form.get('color')
        transmission = request.form.get('transmission')
        fuel_type = request.form.get('fuel_type')
        steering = request.form.get('steering')
        price = request.form.get('price')
        description = request.form.get('description')
        
        new_vehicle = Vehicle(
            make=make, model=model, year=year, mileage=mileage, color=color,
            transmission=transmission, fuel_type=fuel_type, steering=steering,
            price=price, description=description, owner=current_user
        )
        db.session.add(new_vehicle)
        db.session.commit()

        # Lidar com upload de imagens
        images = request.files.getlist('images')
        for image in images:
            if image and image.filename != '':
                filename = secure_filename(image.filename)
                path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                image.save(path)
                
                new_image = VehicleImage(filename=filename, vehicle_id=new_vehicle.id)
                db.session.add(new_image)
        
        db.session.commit()
        flash('Veículo adicionado com sucesso!', 'success')
        return redirect(url_for('dashboard'))

    return render_template('vehicle_form.html')

@app.route('/vehicle/edit/<int:vehicle_id>', methods=['GET', 'POST'])
@login_required
def edit_vehicle(vehicle_id):
    vehicle = Vehicle.query.get_or_404(vehicle_id)
    if vehicle.owner != current_user and not current_user.is_admin:
        flash('Você não tem permissão para editar este veículo.', 'danger')
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        # Atualizar dados do veículo
        vehicle.make = request.form.get('make')
        vehicle.model = request.form.get('model')
        # ... (adicione todos os outros campos)
        db.session.commit()
        flash('Veículo atualizado com sucesso!', 'success')
        return redirect(url_for('dashboard'))

    return render_template('vehicle_form.html', vehicle=vehicle)

@app.route('/vehicle/delete/<int:vehicle_id>', methods=['POST'])
@login_required
def delete_vehicle(vehicle_id):
    vehicle = Vehicle.query.get_or_404(vehicle_id)
    if vehicle.owner != current_user and not current_user.is_admin:
        flash('Você não tem permissão para excluir este veículo.', 'danger')
        return redirect(url_for('dashboard'))
    
    # Excluir imagens do sistema de arquivos
    for image in vehicle.images:
        os.remove(os.path.join(app.config['UPLOAD_FOLDER'], image.filename))

    db.session.delete(vehicle)
    db.session.commit()
    flash('Veículo excluído com sucesso!', 'success')
    return redirect(url_for('dashboard'))

# Rotas de Admin
@app.route('/admin/create_user', methods=['GET', 'POST'])
@login_required
def create_user():
    if not current_user.is_admin:
        flash('Acesso negado. Somente administradores podem criar usuários.', 'danger')
        return redirect(url_for('index'))

    if request.method == 'POST':
        username = request.form.get('username')
        is_admin = request.form.get('is_admin') == 'on'
        
        if User.query.filter_by(username=username).first():
            flash('Nome de usuário já existe.', 'warning')
        else:
            new_user = User(username=username, is_admin=is_admin, first_login=True)
            db.session.add(new_user)
            db.session.commit()
            flash(f'Usuário {username} criado. O primeiro login deve ser feito com a senha "temporary".', 'success')
            return redirect(url_for('admin_panel'))

    return render_template('create_user.html')

@app.route('/admin')
@login_required
def admin_panel():
    if not current_user.is_admin:
        return redirect(url_for('index'))
    users = User.query.all()
    return render_template('admin_panel.html', users=users)

if __name__ == '__main__':
    app.run(debug=True)
