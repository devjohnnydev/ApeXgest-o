from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app.models import db, Fornecedor

fornecedores_bp = Blueprint('fornecedores', __name__)

def validar_cpf_cnpj(documento):
    documento = ''.join(filter(str.isdigit, documento))
    if len(documento) == 11:
        return True
    elif len(documento) == 14:
        return True
    return False

@fornecedores_bp.route('/')
@login_required
def listar():
    if not current_user.is_admin():
        flash('Acesso negado. Apenas administradores podem gerenciar fornecedores.', 'danger')
        return redirect(url_for('main.index'))
    
    fornecedores = Fornecedor.query.filter_by(ativo=True).order_by(Fornecedor.nome).all()
    return render_template('fornecedores/listar.html', fornecedores=fornecedores)

@fornecedores_bp.route('/novo', methods=['GET', 'POST'])
@login_required
def novo():
    if not current_user.is_admin():
        flash('Acesso negado.', 'danger')
        return redirect(url_for('main.index'))
    
    if request.method == 'POST':
        nome = request.form.get('nome')
        tipo_pessoa = request.form.get('tipo_pessoa')
        documento = request.form.get('documento')
        telefone = request.form.get('telefone')
        email = request.form.get('email')
        endereco = request.form.get('endereco')
        cidade = request.form.get('cidade')
        estado = request.form.get('estado')
        observacoes = request.form.get('observacoes')
        
        if not validar_cpf_cnpj(documento):
            flash('CPF/CNPJ inválido.', 'danger')
            return render_template('fornecedores/form.html')
        
        fornecedor = Fornecedor(
            nome=nome,
            tipo_pessoa=tipo_pessoa,
            documento=documento,
            telefone=telefone,
            email=email,
            endereco=endereco,
            cidade=cidade,
            estado=estado,
            observacoes=observacoes
        )
        
        db.session.add(fornecedor)
        db.session.commit()
        
        flash(f'Fornecedor {nome} cadastrado com sucesso!', 'success')
        return redirect(url_for('fornecedores.listar'))
    
    return render_template('fornecedores/form.html', fornecedor=None)

@fornecedores_bp.route('/editar/<int:id>', methods=['GET', 'POST'])
@login_required
def editar(id):
    if not current_user.is_admin():
        flash('Acesso negado.', 'danger')
        return redirect(url_for('main.index'))
    
    fornecedor = Fornecedor.query.get_or_404(id)
    
    if request.method == 'POST':
        fornecedor.nome = request.form.get('nome')
        fornecedor.tipo_pessoa = request.form.get('tipo_pessoa')
        fornecedor.documento = request.form.get('documento')
        fornecedor.telefone = request.form.get('telefone')
        fornecedor.email = request.form.get('email')
        fornecedor.endereco = request.form.get('endereco')
        fornecedor.cidade = request.form.get('cidade')
        fornecedor.estado = request.form.get('estado')
        fornecedor.observacoes = request.form.get('observacoes')
        
        if not validar_cpf_cnpj(fornecedor.documento):
            flash('CPF/CNPJ inválido.', 'danger')
            return render_template('fornecedores/form.html', fornecedor=fornecedor)
        
        db.session.commit()
        flash(f'Fornecedor {fornecedor.nome} atualizado com sucesso!', 'success')
        return redirect(url_for('fornecedores.listar'))
    
    return render_template('fornecedores/form.html', fornecedor=fornecedor)

@fornecedores_bp.route('/excluir/<int:id>')
@login_required
def excluir(id):
    if not current_user.is_admin():
        flash('Acesso negado.', 'danger')
        return redirect(url_for('main.index'))
    
    fornecedor = Fornecedor.query.get_or_404(id)
    fornecedor.ativo = False
    db.session.commit()
    
    flash(f'Fornecedor {fornecedor.nome} excluído com sucesso!', 'success')
    return redirect(url_for('fornecedores.listar'))
