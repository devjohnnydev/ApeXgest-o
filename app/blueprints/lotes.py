from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app.models import db, LoteProcessado, Compra, Material
from datetime import datetime

lotes_bp = Blueprint('lotes', __name__)

@lotes_bp.route('/')
@login_required
def listar():
    lotes = LoteProcessado.query.order_by(LoteProcessado.data_processamento.desc()).all()
    return render_template('lotes/listar.html', lotes=lotes)

@lotes_bp.route('/novo', methods=['GET', 'POST'])
@login_required
def novo():
    if request.method == 'POST':
        try:
            data_processamento = datetime.strptime(request.form.get('data_processamento'), '%Y-%m-%d').date()
            material_id = int(request.form.get('material_id'))
            margem_percentual = float(request.form.get('margem_percentual', 20))
            observacoes = request.form.get('observacoes', '')
            
            compras_ids = request.form.getlist('compras_ids')
            
            if not compras_ids:
                flash('Selecione pelo menos uma compra para o lote.', 'warning')
                return redirect(request.url)
            
            compras = Compra.query.filter(Compra.id.in_(compras_ids)).all()
            
            peso_bruto_total = sum(c.peso_bruto_kg for c in compras)
            peso_liquido_total = sum(c.peso_liquido_kg for c in compras)
            custo_total = sum(c.valor_total_bruto for c in compras)
            
            lote = LoteProcessado(
                data_processamento=data_processamento,
                material_id=material_id,
                peso_bruto_total_kg=peso_bruto_total,
                peso_liquido_total_kg=peso_liquido_total,
                custo_total=custo_total,
                margem_percentual=margem_percentual,
                observacoes=observacoes
            )
            
            lote.calcular_valores()
            
            db.session.add(lote)
            db.session.flush()
            
            for compra in compras:
                compra.processado = True
                compra.lote_id = lote.id
            
            db.session.commit()
            
            flash(f'Lote criado com sucesso! Total: {peso_liquido_total:.2f} kg líquidos', 'success')
            return redirect(url_for('lotes.listar'))
        
        except Exception as e:
            db.session.rollback()
            flash(f'Erro ao criar lote: {str(e)}', 'danger')
    
    materiais = Material.query.filter_by(ativo=True).order_by(Material.nome).all()
    compras_disponiveis = Compra.query.filter_by(processado=False).order_by(Compra.data_compra.desc()).all()
    
    return render_template('lotes/form.html', 
                         lote=None,
                         materiais=materiais,
                         compras_disponiveis=compras_disponiveis)

@lotes_bp.route('/detalhes/<int:id>')
@login_required
def detalhes(id):
    lote = LoteProcessado.query.get_or_404(id)
    return render_template('lotes/detalhes.html', lote=lote)
