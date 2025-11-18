from flask import Blueprint, render_template, redirect, url_for, flash, request, Response, abort
from flask_login import login_required, current_user
from app.models import db, Compra, Fornecedor, Material, CategoriaMaterial
from datetime import datetime
import csv
import io

compras_bp = Blueprint('compras', __name__)

def deny_csv_export():
    accept_header = request.headers.get('Accept', '')
    
    is_browser = (accept_header and 
                  'text/html' in accept_header and 
                  '*/*' not in accept_header and
                  'text/csv' not in accept_header and 
                  'application/json' not in accept_header)
    
    if is_browser:
        flash('Acesso negado. Apenas ADMIN e PCP podem exportar dados.', 'danger')
        return render_template('errors/403_export.html'), 403
    else:
        return Response('Acesso negado', status=403, mimetype='text/plain')

@compras_bp.route('/')
@login_required
def listar():
    page = request.args.get('page', 1, type=int)
    per_page = 20
    
    query = Compra.query
    
    data_inicio = request.args.get('data_inicio')
    data_fim = request.args.get('data_fim')
    fornecedor_id = request.args.get('fornecedor_id')
    categoria_id = request.args.get('categoria_id')
    material_id = request.args.get('material_id')
    
    if data_inicio:
        query = query.filter(Compra.data_compra >= datetime.strptime(data_inicio, '%Y-%m-%d').date())
    if data_fim:
        query = query.filter(Compra.data_compra <= datetime.strptime(data_fim, '%Y-%m-%d').date())
    if fornecedor_id:
        query = query.filter_by(fornecedor_id=fornecedor_id)
    if material_id:
        query = query.filter_by(material_id=material_id)
    elif categoria_id:
        query = query.join(Material).filter(Material.categoria_id == categoria_id)
    
    compras = query.order_by(Compra.data_compra.desc()).paginate(page=page, per_page=per_page, error_out=False)
    
    fornecedores = Fornecedor.query.filter_by(ativo=True).order_by(Fornecedor.nome).all()
    categorias = CategoriaMaterial.query.filter_by(ativo=True).order_by(CategoriaMaterial.nome).all()
    materiais = Material.query.filter_by(ativo=True).order_by(Material.nome).all()
    
    return render_template('compras/listar.html', 
                         compras=compras,
                         fornecedores=fornecedores,
                         categorias=categorias,
                         materiais=materiais)

@compras_bp.route('/nova', methods=['GET', 'POST'])
@login_required
def nova():
    if request.method == 'POST':
        try:
            data_compra = datetime.strptime(request.form.get('data_compra'), '%Y-%m-%d').date()
            fornecedor_id = int(request.form.get('fornecedor_id'))
            material_id = int(request.form.get('material_id'))
            peso_bruto_kg = float(request.form.get('peso_bruto_kg'))
            preco_por_kg_bruto = float(request.form.get('preco_por_kg_bruto'))
            margem_percentual = float(request.form.get('margem_percentual', 20))
            observacoes = request.form.get('observacoes', '')
            
            material = Material.query.get(material_id)
            percentual_aproveitamento = material.get_percentual_aproveitamento()
            
            if request.form.get('percentual_aproveitamento_custom'):
                percentual_aproveitamento = float(request.form.get('percentual_aproveitamento_custom'))
            
            compra = Compra(
                data_compra=data_compra,
                fornecedor_id=fornecedor_id,
                usuario_id=current_user.id,
                material_id=material_id,
                peso_bruto_kg=peso_bruto_kg,
                preco_por_kg_bruto=preco_por_kg_bruto,
                percentual_aproveitamento_utilizado=percentual_aproveitamento,
                margem_percentual=margem_percentual,
                observacoes=observacoes,
                valor_total_bruto=0,
                peso_liquido_kg=0,
                preco_custo_por_kg_liquido=0
            )
            
            compra.calcular_valores()
            
            db.session.add(compra)
            db.session.commit()
            
            flash(f'Compra registrada com sucesso! Peso líquido: {compra.peso_liquido_kg:.2f} kg', 'success')
            return redirect(url_for('compras.listar'))
        
        except Exception as e:
            flash(f'Erro ao registrar compra: {str(e)}', 'danger')
    
    fornecedores = Fornecedor.query.filter_by(ativo=True).order_by(Fornecedor.nome).all()
    materiais = Material.query.filter_by(ativo=True).order_by(Material.nome).all()
    
    return render_template('compras/form.html', 
                         compra=None,
                         fornecedores=fornecedores,
                         materiais=materiais)

@compras_bp.route('/exportar')
@login_required
def exportar():
    if not current_user.is_pcp():
        return deny_csv_export()
    
    query = Compra.query
    
    data_inicio = request.args.get('data_inicio')
    data_fim = request.args.get('data_fim')
    fornecedor_id = request.args.get('fornecedor_id')
    material_id = request.args.get('material_id')
    
    if data_inicio:
        query = query.filter(Compra.data_compra >= datetime.strptime(data_inicio, '%Y-%m-%d').date())
    if data_fim:
        query = query.filter(Compra.data_compra <= datetime.strptime(data_fim, '%Y-%m-%d').date())
    if fornecedor_id:
        query = query.filter_by(fornecedor_id=fornecedor_id)
    if material_id:
        query = query.filter_by(material_id=material_id)
    
    compras = query.order_by(Compra.data_compra.desc()).all()
    
    output = io.StringIO()
    writer = csv.writer(output)
    
    writer.writerow([
        'ID', 'Data', 'Fornecedor', 'Material', 'Categoria',
        'Peso Bruto (kg)', 'Preço/kg Bruto (R$)', 'Valor Total Bruto (R$)',
        'Aproveitamento (%)', 'Peso Líquido (kg)', 'Custo/kg Líquido (R$)',
        'Margem (%)', 'Preço Venda Sugerido/kg (R$)'
    ])
    
    for compra in compras:
        writer.writerow([
            compra.id,
            compra.data_compra.strftime('%d/%m/%Y'),
            compra.fornecedor.nome,
            compra.material.nome,
            compra.material.categoria.nome,
            f'{compra.peso_bruto_kg:.2f}',
            f'{compra.preco_por_kg_bruto:.2f}',
            f'{compra.valor_total_bruto:.2f}',
            f'{compra.percentual_aproveitamento_utilizado:.1f}',
            f'{compra.peso_liquido_kg:.2f}',
            f'{compra.preco_custo_por_kg_liquido:.2f}',
            f'{compra.margem_percentual:.1f}',
            f'{compra.preco_venda_por_kg_sugerido:.2f}' if compra.preco_venda_por_kg_sugerido else ''
        ])
    
    output.seek(0)
    return Response(
        output.getvalue(),
        mimetype='text/csv',
        headers={'Content-Disposition': 'attachment;filename=compras.csv'}
    )
