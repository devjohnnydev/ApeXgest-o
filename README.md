# ApexPCP - Sistema de Gestão de Insumos e Sucata Eletrônica

Sistema web completo desenvolvido em Flask para gestão de compras e processamento de insumos e sucata eletrônica (fios de cobre, disjuntores, placas eletrônicas, etc.).

## 🚀 Funcionalidades Principais

### Autenticação e Perfis
- **ADMIN**: Acesso completo ao sistema
- **PCP**: Registra compras, processa lotes e acessa dashboards
- **OPERACIONAL**: Registra compras e lotes

### Módulos do Sistema

#### 1. Gestão de Fornecedores
- Cadastro completo com CPF/CNPJ
- Controle de dados de contato e endereço
- Validação de documentos

#### 2. Gestão de Materiais
- Categorias com percentuais de aproveitamento
- Materiais com controle de PVC e sucata
- Cálculo automático de aproveitamento

#### 3. Registro de Compras
- Cálculo automático de peso líquido
- Conversão de peso bruto → peso aproveitável
- Controle de margem de lucro
- Filtros avançados por período, fornecedor, categoria
- Exportação em CSV

#### 4. Lotes Processados
- Agrupamento de compras por material
- Cálculo consolidado de custos
- Estimativa de preço de venda

#### 5. Dashboards de BI
- **Visão Geral**: Cards resumo + gráficos de barras e pizza
- **Custo × Margem**: Evolução temporal + análise por material
- **Fornecedores**: Rankings e comparativos de preços

## 📦 Tecnologias Utilizadas

- **Backend**: Python 3.11 + Flask 3.0
- **ORM**: SQLAlchemy
- **Autenticação**: Flask-Login
- **Frontend**: HTML5, CSS3, Bootstrap 5.3
- **Gráficos**: Chart.js 4.0
- **Banco de Dados**: SQLite

## 🏃 Como Executar no Replit

1. **Instalação de Dependências**
   ```bash
   pip install -r requirements.txt
   ```

2. **Executar o Servidor**
   ```bash
   python app.py
   ```

3. **Acesso**
   - O servidor rodará em `http://0.0.0.0:5000`
   - Usuário padrão: `admin@apexpcp.com`
   - Senha padrão: `admin123`

## 📁 Estrutura do Projeto

```
ApexPCP/
├── app/
│   ├── __init__.py           # Factory do Flask
│   ├── config.py             # Configurações
│   ├── models/               # Modelos de dados
│   │   └── __init__.py       # User, Fornecedor, Material, Compra, Lote
│   ├── blueprints/           # Módulos da aplicação
│   │   ├── auth.py           # Autenticação
│   │   ├── main.py           # Página inicial
│   │   ├── fornecedores.py   # CRUD de fornecedores
│   │   ├── materiais.py      # CRUD de materiais
│   │   ├── compras.py        # Registro de compras
│   │   ├── lotes.py          # Lotes processados
│   │   └── dashboard.py      # Dashboards BI
│   ├── templates/            # Templates HTML
│   │   ├── base.html         # Layout base
│   │   ├── auth/             # Templates de login
│   │   ├── fornecedores/     # Templates de fornecedores
│   │   ├── materiais/        # Templates de materiais
│   │   ├── compras/          # Templates de compras
│   │   ├── lotes/            # Templates de lotes
│   │   └── dashboard/        # Templates de dashboard
│   └── static/
│       ├── css/
│       │   └── style.css     # Estilos customizados
│       └── js/
│           └── dashboard.js  # Scripts do dashboard
├── app.py                    # Entrypoint da aplicação
├── requirements.txt          # Dependências
└── README.md                 # Documentação

```

## 💡 Regras de Negócio

### Cálculo de Peso Líquido
```python
peso_liquido = peso_bruto * (percentual_aproveitamento / 100)
```

### Cálculo de Custo por kg Líquido
```python
custo_por_kg_liquido = valor_total_bruto / peso_liquido
```

### Cálculo de Preço de Venda
```python
preco_venda = custo_por_kg_liquido * (1 + margem / 100)
```

## 📊 Dados Iniciais

O sistema cria automaticamente:

- **Usuário Admin**: admin@apexpcp.com / admin123
- **Categorias Padrão**:
  - Fio de Cobre (80% aproveitamento)
  - Disjuntor (60% aproveitamento)
  - Placa Eletrônica (40% aproveitamento)
  - Sucata Eletrônica (50% aproveitamento)

## 🔐 Segurança

- Senhas criptografadas com Werkzeug
- Proteção CSRF em formulários
- Controle de acesso por perfil
- Sessões seguras com Flask-Login

## 📝 Licença

Sistema desenvolvido para a empresa fictícia Apex.
