from flask import Blueprint, render_template, jsonify, request, flash, redirect, url_for
from flask_login import login_required, current_user
from app.models import db, Compra, Material, CategoriaMaterial, Fornecedor, LoteProcessado
from datetime import datetime, timedelta
from sqlalchemy import func, extract

dashboard_bp = Blueprint('dashboard', __name__)

@dashboard_bp.route('/')
@login_required
def index():
    if not current_user.is_pcp():
        flash('Acesso negado. Apenas ADMIN e PCP podem acessar dashboards.', 'danger')
        return redirect(url_for('main.index'))
    return render_template('dashboard/index.html')

@dashboard_bp.route('/api/visao-geral')
@login_required
def api_visao_geral():
    if not current_user.is_pcp():
        return jsonify({'error': 'Acesso negado'}), 403
    
    data_inicio = request.args.get('data_inicio')
    data_fim = request.args.get('data_fim')
    
    if not data_inicio:
        data_inicio = (datetime.now() - timedelta(days=30)).date()
    else:
        data_inicio = datetime.strptime(data_inicio, '%Y-%m-%d').date()
    
    if not data_fim:
        data_fim = datetime.now().date()
    else:
        data_fim = datetime.strptime(data_fim, '%Y-%m-%d').date()
    
    compras = Compra.query.filter(
        Compra.data_compra >= data_inicio,
        Compra.data_compra <= data_fim
    ).all()
    
    total_comprado = sum(c.valor_total_bruto for c in compras)
    total_peso_bruto = sum(c.peso_bruto_kg for c in compras)
    total_peso_liquido = sum(c.peso_liquido_kg for c in compras)
    margem_media = sum(c.margem_percentual for c in compras) / len(compras) if compras else 0
    
    compras_por_categoria = db.session.query(
        CategoriaMaterial.nome,
        func.sum(Compra.valor_total_bruto).label('total')
    ).join(Material).join(Compra).filter(
        Compra.data_compra >= data_inicio,
        Compra.data_compra <= data_fim
    ).group_by(CategoriaMaterial.nome).all()
    
    return jsonify({
        'cards': {
            'total_comprado': total_comprado,
            'total_peso_bruto': total_peso_bruto,
            'total_peso_liquido': total_peso_liquido,
            'margem_media': margem_media
        },
        'compras_por_categoria': [
            {'categoria': cat, 'valor': float(total)}
            for cat, total in compras_por_categoria
        ]
    })

@dashboard_bp.route('/api/custo-margem')
@login_required
def api_custo_margem():
    if not current_user.is_pcp():
        return jsonify({'error': 'Acesso negado'}), 403
    
    data_inicio = request.args.get('data_inicio')
    data_fim = request.args.get('data_fim')
    
    if not data_inicio:
        data_inicio = (datetime.now() - timedelta(days=90)).date()
    else:
        data_inicio = datetime.strptime(data_inicio, '%Y-%m-%d').date()
    
    if not data_fim:
        data_fim = datetime.now().date()
    else:
        data_fim = datetime.strptime(data_fim, '%Y-%m-%d').date()
    
    evolucao_custo = db.session.query(
        extract('year', Compra.data_compra).label('ano'),
        extract('month', Compra.data_compra).label('mes'),
        func.avg(Compra.preco_custo_por_kg_liquido).label('custo_medio'),
        func.avg(Compra.margem_percentual).label('margem_media')
    ).filter(
        Compra.data_compra >= data_inicio,
        Compra.data_compra <= data_fim
    ).group_by('ano', 'mes').order_by('ano', 'mes').all()
    
    analise_materiais = db.session.query(
        Material.nome,
        func.avg(Compra.preco_custo_por_kg_liquido).label('custo_medio'),
        func.avg(Compra.preco_venda_por_kg_sugerido).label('venda_media'),
        func.avg(Compra.margem_percentual).label('margem_media')
    ).join(Compra).filter(
        Compra.data_compra >= data_inicio,
        Compra.data_compra <= data_fim
    ).group_by(Material.nome).all()
    
    return jsonify({
        'evolucao': [
            {
                'periodo': f'{int(ano)}/{int(mes):02d}',
                'custo_medio': float(custo or 0),
                'margem_media': float(margem or 0)
            }
            for ano, mes, custo, margem in evolucao_custo
        ],
        'materiais': [
            {
                'material': nome,
                'custo_medio': float(custo or 0),
                'venda_media': float(venda or 0),
                'margem_media': float(margem or 0)
            }
            for nome, custo, venda, margem in analise_materiais
        ]
    })

@dashboard_bp.route('/api/fornecedores')
@login_required
def api_fornecedores():
    if not current_user.is_pcp():
        return jsonify({'error': 'Acesso negado'}), 403
    
    data_inicio = request.args.get('data_inicio')
    data_fim = request.args.get('data_fim')
    
    if not data_inicio:
        data_inicio = (datetime.now() - timedelta(days=90)).date()
    else:
        data_inicio = datetime.strptime(data_inicio, '%Y-%m-%d').date()
    
    if not data_fim:
        data_fim = datetime.now().date()
    else:
        data_fim = datetime.strptime(data_fim, '%Y-%m-%d').date()
    
    ranking_valor = db.session.query(
        Fornecedor.nome,
        func.sum(Compra.valor_total_bruto).label('total_valor')
    ).join(Compra).filter(
        Compra.data_compra >= data_inicio,
        Compra.data_compra <= data_fim
    ).group_by(Fornecedor.nome).order_by(func.sum(Compra.valor_total_bruto).desc()).limit(5).all()
    
    ranking_quantidade = db.session.query(
        Fornecedor.nome,
        func.sum(Compra.peso_bruto_kg).label('total_kg')
    ).join(Compra).filter(
        Compra.data_compra >= data_inicio,
        Compra.data_compra <= data_fim
    ).group_by(Fornecedor.nome).order_by(func.sum(Compra.peso_bruto_kg).desc()).limit(5).all()
    
    preco_medio = db.session.query(
        Fornecedor.nome,
        func.avg(Compra.preco_por_kg_bruto).label('preco_medio')
    ).join(Compra).filter(
        Compra.data_compra >= data_inicio,
        Compra.data_compra <= data_fim
    ).group_by(Fornecedor.nome).order_by(func.avg(Compra.preco_por_kg_bruto).desc()).limit(10).all()
    
    return jsonify({
        'ranking_valor': [
            {'fornecedor': nome, 'valor': float(valor)}
            for nome, valor in ranking_valor
        ],
        'ranking_quantidade': [
            {'fornecedor': nome, 'quantidade': float(qtd)}
            for nome, qtd in ranking_quantidade
        ],
        'preco_medio': [
            {'fornecedor': nome, 'preco': float(preco)}
            for nome, preco in preco_medio
        ]
    })
