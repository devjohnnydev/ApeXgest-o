from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

db = SQLAlchemy()

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    senha_hash = db.Column(db.String(255), nullable=False)
    perfil = db.Column(db.String(20), nullable=False, default='OPERACIONAL')
    ativo = db.Column(db.Boolean, default=True)
    data_criacao = db.Column(db.DateTime, default=datetime.utcnow)
    
    compras = db.relationship('Compra', backref='usuario', lazy=True)
    
    def set_password(self, password):
        self.senha_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.senha_hash, password)
    
    def is_admin(self):
        return self.perfil == 'ADMIN'
    
    def is_pcp(self):
        return self.perfil in ['ADMIN', 'PCP']
    
    def __repr__(self):
        return f'<User {self.email}>'


class Fornecedor(db.Model):
    __tablename__ = 'fornecedores'
    
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(200), nullable=False)
    tipo_pessoa = db.Column(db.String(10), nullable=False)
    documento = db.Column(db.String(18), nullable=False)
    telefone = db.Column(db.String(20))
    email = db.Column(db.String(120))
    endereco = db.Column(db.String(300))
    cidade = db.Column(db.String(100))
    estado = db.Column(db.String(2))
    observacoes = db.Column(db.Text)
    ativo = db.Column(db.Boolean, default=True)
    data_criacao = db.Column(db.DateTime, default=datetime.utcnow)
    
    compras = db.relationship('Compra', backref='fornecedor', lazy=True)
    
    def __repr__(self):
        return f'<Fornecedor {self.nome}>'


class CategoriaMaterial(db.Model):
    __tablename__ = 'categorias_material'
    
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False, unique=True)
    descricao = db.Column(db.Text)
    percentual_aproveitamento_padrao = db.Column(db.Float, default=100.0)
    ativo = db.Column(db.Boolean, default=True)
    data_criacao = db.Column(db.DateTime, default=datetime.utcnow)
    
    materiais = db.relationship('Material', backref='categoria', lazy=True)
    
    def __repr__(self):
        return f'<CategoriaMaterial {self.nome}>'


class Material(db.Model):
    __tablename__ = 'materiais'
    
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False)
    categoria_id = db.Column(db.Integer, db.ForeignKey('categorias_material.id'), nullable=False)
    unidade_medida = db.Column(db.String(20), default='kg')
    percentual_pvc = db.Column(db.Float, default=0.0)
    percentual_sucata = db.Column(db.Float, default=0.0)
    ativo = db.Column(db.Boolean, default=True)
    data_criacao = db.Column(db.DateTime, default=datetime.utcnow)
    
    compras = db.relationship('Compra', backref='material', lazy=True)
    lotes = db.relationship('LoteProcessado', backref='material', lazy=True)
    
    def get_percentual_aproveitamento(self):
        if self.percentual_pvc > 0:
            return 100.0 - self.percentual_pvc
        elif self.percentual_sucata > 0:
            return 100.0 - self.percentual_sucata
        else:
            return self.categoria.percentual_aproveitamento_padrao if self.categoria else 100.0
    
    def __repr__(self):
        return f'<Material {self.nome}>'


class Compra(db.Model):
    __tablename__ = 'compras'
    
    id = db.Column(db.Integer, primary_key=True)
    data_compra = db.Column(db.Date, nullable=False, default=datetime.utcnow)
    fornecedor_id = db.Column(db.Integer, db.ForeignKey('fornecedores.id'), nullable=False)
    usuario_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    material_id = db.Column(db.Integer, db.ForeignKey('materiais.id'), nullable=False)
    
    peso_bruto_kg = db.Column(db.Float, nullable=False)
    preco_por_kg_bruto = db.Column(db.Float, nullable=False)
    valor_total_bruto = db.Column(db.Float, nullable=False)
    
    percentual_aproveitamento_utilizado = db.Column(db.Float, nullable=False)
    peso_liquido_kg = db.Column(db.Float, nullable=False)
    preco_custo_por_kg_liquido = db.Column(db.Float, nullable=False)
    
    margem_percentual = db.Column(db.Float, default=20.0)
    preco_venda_por_kg_sugerido = db.Column(db.Float)
    
    processado = db.Column(db.Boolean, default=False)
    lote_id = db.Column(db.Integer, db.ForeignKey('lotes_processados.id'), nullable=True)
    
    observacoes = db.Column(db.Text)
    data_criacao = db.Column(db.DateTime, default=datetime.utcnow)
    
    def calcular_valores(self):
        self.valor_total_bruto = self.peso_bruto_kg * self.preco_por_kg_bruto
        
        aproveitamento_decimal = self.percentual_aproveitamento_utilizado / 100.0
        self.peso_liquido_kg = self.peso_bruto_kg * aproveitamento_decimal
        
        if self.peso_liquido_kg > 0:
            self.preco_custo_por_kg_liquido = self.valor_total_bruto / self.peso_liquido_kg
            
            if self.margem_percentual:
                margem_decimal = self.margem_percentual / 100.0
                self.preco_venda_por_kg_sugerido = self.preco_custo_por_kg_liquido * (1 + margem_decimal)
    
    def __repr__(self):
        return f'<Compra {self.id} - {self.material.nome if self.material else "N/A"}>'


class LoteProcessado(db.Model):
    __tablename__ = 'lotes_processados'
    
    id = db.Column(db.Integer, primary_key=True)
    data_processamento = db.Column(db.Date, nullable=False, default=datetime.utcnow)
    material_id = db.Column(db.Integer, db.ForeignKey('materiais.id'), nullable=False)
    
    peso_bruto_total_kg = db.Column(db.Float, nullable=False)
    peso_liquido_total_kg = db.Column(db.Float, nullable=False)
    custo_total = db.Column(db.Float, nullable=False)
    
    margem_percentual = db.Column(db.Float, default=20.0)
    preco_venda_estimado = db.Column(db.Float)
    
    observacoes = db.Column(db.Text)
    data_criacao = db.Column(db.DateTime, default=datetime.utcnow)
    
    compras = db.relationship('Compra', backref='lote', lazy=True)
    
    def calcular_valores(self):
        if self.peso_liquido_total_kg > 0:
            preco_custo_por_kg = self.custo_total / self.peso_liquido_total_kg
            
            if self.margem_percentual:
                margem_decimal = self.margem_percentual / 100.0
                self.preco_venda_estimado = preco_custo_por_kg * (1 + margem_decimal) * self.peso_liquido_total_kg
    
    def __repr__(self):
        return f'<LoteProcessado {self.id} - {self.material.nome if self.material else "N/A"}>'
