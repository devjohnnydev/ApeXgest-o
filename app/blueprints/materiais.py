from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app.models import db, CategoriaMaterial, Material

materiais_bp = Blueprint('materiais', __name__)

@materiais_bp.route('/categorias')
@login_required
def listar_categorias():
    if not current_user.is_admin():
        flash('Acesso negado.', 'danger')
        return redirect(url_for('main.index'))
    
    categorias = CategoriaMaterial.query.filter_by(ativo=True).order_by(CategoriaMaterial.nome).all()
    return render_template('materiais/categorias.html', categorias=categorias)

@materiais_bp.route('/categorias/nova', methods=['GET', 'POST'])
@login_required
def nova_categoria():
    if not current_user.is_admin():
        flash('Acesso negado.', 'danger')
        return redirect(url_for('main.index'))
    
    if request.method == 'POST':
        nome = request.form.get('nome')
        descricao = request.form.get('descricao')
        percentual = float(request.form.get('percentual_aproveitamento_padrao', 100))
        
        categoria = CategoriaMaterial(
            nome=nome,
            descricao=descricao,
            percentual_aproveitamento_padrao=percentual
        )
        
        db.session.add(categoria)
        db.session.commit()
        
        flash(f'Categoria {nome} cadastrada com sucesso!', 'success')
        return redirect(url_for('materiais.listar_categorias'))
    
    return render_template('materiais/categoria_form.html', categoria=None)

@materiais_bp.route('/')
@login_required
def listar():
    if not current_user.is_admin():
        flash('Acesso negado.', 'danger')
        return redirect(url_for('main.index'))
    
    materiais = Material.query.filter_by(ativo=True).order_by(Material.nome).all()
    return render_template('materiais/listar.html', materiais=materiais)

@materiais_bp.route('/novo', methods=['GET', 'POST'])
@login_required
def novo():
    if not current_user.is_admin():
        flash('Acesso negado.', 'danger')
        return redirect(url_for('main.index'))
    
    if request.method == 'POST':
        nome = request.form.get('nome')
        categoria_id = request.form.get('categoria_id')
        unidade_medida = request.form.get('unidade_medida', 'kg')
        percentual_pvc = float(request.form.get('percentual_pvc', 0))
        percentual_sucata = float(request.form.get('percentual_sucata', 0))
        
        material = Material(
            nome=nome,
            categoria_id=categoria_id,
            unidade_medida=unidade_medida,
            percentual_pvc=percentual_pvc,
            percentual_sucata=percentual_sucata
        )
        
        db.session.add(material)
        db.session.commit()
        
        flash(f'Material {nome} cadastrado com sucesso!', 'success')
        return redirect(url_for('materiais.listar'))
    
    categorias = CategoriaMaterial.query.filter_by(ativo=True).order_by(CategoriaMaterial.nome).all()
    return render_template('materiais/form.html', material=None, categorias=categorias)

@materiais_bp.route('/editar/<int:id>', methods=['GET', 'POST'])
@login_required
def editar(id):
    if not current_user.is_admin():
        flash('Acesso negado.', 'danger')
        return redirect(url_for('main.index'))
    
    material = Material.query.get_or_404(id)
    
    if request.method == 'POST':
        material.nome = request.form.get('nome')
        material.categoria_id = request.form.get('categoria_id')
        material.unidade_medida = request.form.get('unidade_medida', 'kg')
        material.percentual_pvc = float(request.form.get('percentual_pvc', 0))
        material.percentual_sucata = float(request.form.get('percentual_sucata', 0))
        
        db.session.commit()
        flash(f'Material {material.nome} atualizado com sucesso!', 'success')
        return redirect(url_for('materiais.listar'))
    
    categorias = CategoriaMaterial.query.filter_by(ativo=True).order_by(CategoriaMaterial.nome).all()
    return render_template('materiais/form.html', material=material, categorias=categorias)
