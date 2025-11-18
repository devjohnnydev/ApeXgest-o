from flask import Flask
from flask_login import LoginManager
from app.config import Config
from app.models import db, User

login_manager = LoginManager()

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Por favor, faça login para acessar esta página.'
    login_manager.login_message_category = 'warning'
    
    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))
    
    from app.blueprints.auth import auth_bp
    from app.blueprints.fornecedores import fornecedores_bp
    from app.blueprints.materiais import materiais_bp
    from app.blueprints.compras import compras_bp
    from app.blueprints.lotes import lotes_bp
    from app.blueprints.dashboard import dashboard_bp
    from app.blueprints.main import main_bp
    
    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)
    app.register_blueprint(fornecedores_bp, url_prefix='/fornecedores')
    app.register_blueprint(materiais_bp, url_prefix='/materiais')
    app.register_blueprint(compras_bp, url_prefix='/compras')
    app.register_blueprint(lotes_bp, url_prefix='/lotes')
    app.register_blueprint(dashboard_bp, url_prefix='/dashboard')
    
    with app.app_context():
        db.create_all()
        criar_dados_iniciais()
    
    return app

def criar_dados_iniciais():
    from app.models import User, CategoriaMaterial
    
    if User.query.count() == 0:
        admin = User(
            nome='Administrador',
            email='admin@apexpcp.com',
            perfil='ADMIN'
        )
        admin.set_password('admin123')
        db.session.add(admin)
        db.session.commit()
        print('Usuário admin criado: admin@apexpcp.com / admin123')
    
    if CategoriaMaterial.query.count() == 0:
        categorias = [
            CategoriaMaterial(
                nome='Fio de Cobre',
                descricao='Fios de cobre com capa de PVC',
                percentual_aproveitamento_padrao=80.0
            ),
            CategoriaMaterial(
                nome='Disjuntor',
                descricao='Disjuntores diversos',
                percentual_aproveitamento_padrao=60.0
            ),
            CategoriaMaterial(
                nome='Placa Eletrônica',
                descricao='Placas de circuito impresso',
                percentual_aproveitamento_padrao=40.0
            ),
            CategoriaMaterial(
                nome='Sucata Eletrônica',
                descricao='Sucata eletrônica em geral',
                percentual_aproveitamento_padrao=50.0
            )
        ]
        for cat in categorias:
            db.session.add(cat)
        db.session.commit()
        print('Categorias padrão criadas')
