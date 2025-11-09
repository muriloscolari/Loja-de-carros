#!/bin/bash

# Ativa o ambiente virtual
source venv/bin/activate

echo "Bem-vindo à configuração inicial do sistema de classificados!"
echo "-----------------------------------------------------------"

# Verifica se o .env existe e avisa o usuário
if [ ! -f .env ]; then
    echo "ATENÇÃO: O arquivo .env não foi encontrado."
    echo "Criei um arquivo .env básico para você, mas é crucial que você o edite."
    echo "Abra o arquivo .env e configure a DATABASE_URL para conectar ao seu banco de dados PostgreSQL."
    # A write_file call já criou o .env, então aqui só avisamos.
fi

echo "Por favor, edite o arquivo .env com a URL do seu banco de dados PostgreSQL antes de continuar."
read -p "Pressione [Enter] quando estiver pronto..."

echo ""
echo "Passo 1: Criando as tabelas no banco de dados..."
python manage.py create_db

echo ""
echo "Passo 2: Criando o usuário administrador inicial."
read -p "Digite o nome de usuário para o administrador: " admin_username

python manage.py create_admin "$admin_username"

echo ""
echo "-----------------------------------------------------------"
echo "Configuração concluída!"
echo "Para iniciar o servidor web, execute o comando:"
echo "python app.py"
echo ""
echo "Depois, acesse http://127.0.0.1:5000 no seu navegador."
echo "Lembre-se de fazer o primeiro login com a senha 'temporary'."
