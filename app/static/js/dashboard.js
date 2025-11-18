let charts = {};

function formatMoeda(valor) {
    return new Intl.NumberFormat('pt-BR', {
        style: 'currency',
        currency: 'BRL'
    }).format(valor);
}

function formatNumero(valor, decimals = 2) {
    return parseFloat(valor).toFixed(decimals);
}

function getQueryParams() {
    const form = document.getElementById('filtroForm');
    const formData = new FormData(form);
    const params = new URLSearchParams();
    
    if (formData.get('data_inicio')) {
        params.append('data_inicio', formData.get('data_inicio'));
    }
    if (formData.get('data_fim')) {
        params.append('data_fim', formData.get('data_fim'));
    }
    
    return params.toString();
}

async function carregarVisaoGeral() {
    try {
        const params = getQueryParams();
        const response = await fetch(`/dashboard/api/visao-geral?${params}`);
        const data = await response.json();
        
        document.getElementById('totalComprado').textContent = formatNumero(data.cards.total_comprado);
        document.getElementById('pesoBruto').textContent = formatNumero(data.cards.total_peso_bruto);
        document.getElementById('pesoLiquido').textContent = formatNumero(data.cards.total_peso_liquido);
        document.getElementById('margemMedia').textContent = formatNumero(data.cards.margem_media, 1);
        
        const categoriasLabels = data.compras_por_categoria.map(c => c.categoria);
        const categoriasValores = data.compras_por_categoria.map(c => c.valor);
        
        if (charts.barras) charts.barras.destroy();
        if (charts.pizza) charts.pizza.destroy();
        
        const ctxBarras = document.getElementById('chartCategoriasBarras').getContext('2d');
        charts.barras = new Chart(ctxBarras, {
            type: 'bar',
            data: {
                labels: categoriasLabels,
                datasets: [{
                    label: 'Valor Total (R$)',
                    data: categoriasValores,
                    backgroundColor: 'rgba(54, 162, 235, 0.8)',
                    borderColor: 'rgba(54, 162, 235, 1)',
                    borderWidth: 1
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { display: false }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        ticks: {
                            callback: function(value) {
                                return 'R$ ' + value.toLocaleString('pt-BR');
                            }
                        }
                    }
                }
            }
        });
        
        const ctxPizza = document.getElementById('chartCategoriasPizza').getContext('2d');
        charts.pizza = new Chart(ctxPizza, {
            type: 'pie',
            data: {
                labels: categoriasLabels,
                datasets: [{
                    data: categoriasValores,
                    backgroundColor: [
                        'rgba(255, 99, 132, 0.8)',
                        'rgba(54, 162, 235, 0.8)',
                        'rgba(255, 206, 86, 0.8)',
                        'rgba(75, 192, 192, 0.8)',
                        'rgba(153, 102, 255, 0.8)',
                        'rgba(255, 159, 64, 0.8)'
                    ]
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: 'right'
                    }
                }
            }
        });
        
    } catch (error) {
        console.error('Erro ao carregar visão geral:', error);
    }
}

async function carregarCustoMargem() {
    try {
        const params = getQueryParams();
        const response = await fetch(`/dashboard/api/custo-margem?${params}`);
        const data = await response.json();
        
        const periodos = data.evolucao.map(e => e.periodo);
        const custos = data.evolucao.map(e => e.custo_medio);
        const margens = data.evolucao.map(e => e.margem_media);
        
        if (charts.evolucao) charts.evolucao.destroy();
        
        const ctxEvolucao = document.getElementById('chartEvolucao').getContext('2d');
        charts.evolucao = new Chart(ctxEvolucao, {
            type: 'line',
            data: {
                labels: periodos,
                datasets: [
                    {
                        label: 'Custo Médio (R$/kg)',
                        data: custos,
                        borderColor: 'rgba(255, 99, 132, 1)',
                        backgroundColor: 'rgba(255, 99, 132, 0.2)',
                        yAxisID: 'y'
                    },
                    {
                        label: 'Margem Média (%)',
                        data: margens,
                        borderColor: 'rgba(54, 162, 235, 1)',
                        backgroundColor: 'rgba(54, 162, 235, 0.2)',
                        yAxisID: 'y1'
                    }
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                interaction: {
                    mode: 'index',
                    intersect: false
                },
                scales: {
                    y: {
                        type: 'linear',
                        display: true,
                        position: 'left',
                        title: {
                            display: true,
                            text: 'Custo (R$/kg)'
                        }
                    },
                    y1: {
                        type: 'linear',
                        display: true,
                        position: 'right',
                        title: {
                            display: true,
                            text: 'Margem (%)'
                        },
                        grid: {
                            drawOnChartArea: false
                        }
                    }
                }
            }
        });
        
        const tbody = document.querySelector('#tabelaMateriais tbody');
        tbody.innerHTML = '';
        
        data.materiais.forEach(m => {
            const tr = document.createElement('tr');
            tr.innerHTML = `
                <td><strong>${m.material}</strong></td>
                <td>R$ ${formatNumero(m.custo_medio)}</td>
                <td>R$ ${formatNumero(m.venda_media)}</td>
                <td><span class="badge bg-info">${formatNumero(m.margem_media, 1)}%</span></td>
            `;
            tbody.appendChild(tr);
        });
        
    } catch (error) {
        console.error('Erro ao carregar custo x margem:', error);
    }
}

async function carregarFornecedores() {
    try {
        const params = getQueryParams();
        const response = await fetch(`/dashboard/api/fornecedores?${params}`);
        const data = await response.json();
        
        const fornecedoresValor = data.ranking_valor.map(f => f.fornecedor);
        const valoresValor = data.ranking_valor.map(f => f.valor);
        
        if (charts.fornecedoresValor) charts.fornecedoresValor.destroy();
        
        const ctxValor = document.getElementById('chartFornecedoresValor').getContext('2d');
        charts.fornecedoresValor = new Chart(ctxValor, {
            type: 'bar',
            data: {
                labels: fornecedoresValor,
                datasets: [{
                    label: 'Valor Total (R$)',
                    data: valoresValor,
                    backgroundColor: 'rgba(75, 192, 192, 0.8)',
                    borderColor: 'rgba(75, 192, 192, 1)',
                    borderWidth: 1
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                indexAxis: 'y',
                plugins: {
                    legend: { display: false }
                },
                scales: {
                    x: {
                        beginAtZero: true,
                        ticks: {
                            callback: function(value) {
                                return 'R$ ' + value.toLocaleString('pt-BR');
                            }
                        }
                    }
                }
            }
        });
        
        const fornecedoresQtd = data.ranking_quantidade.map(f => f.fornecedor);
        const valoresQtd = data.ranking_quantidade.map(f => f.quantidade);
        
        if (charts.fornecedoresQuantidade) charts.fornecedoresQuantidade.destroy();
        
        const ctxQtd = document.getElementById('chartFornecedoresQuantidade').getContext('2d');
        charts.fornecedoresQuantidade = new Chart(ctxQtd, {
            type: 'bar',
            data: {
                labels: fornecedoresQtd,
                datasets: [{
                    label: 'Quantidade (kg)',
                    data: valoresQtd,
                    backgroundColor: 'rgba(153, 102, 255, 0.8)',
                    borderColor: 'rgba(153, 102, 255, 1)',
                    borderWidth: 1
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                indexAxis: 'y',
                plugins: {
                    legend: { display: false }
                },
                scales: {
                    x: {
                        beginAtZero: true,
                        ticks: {
                            callback: function(value) {
                                return value.toLocaleString('pt-BR') + ' kg';
                            }
                        }
                    }
                }
            }
        });
        
        const fornecedoresPreco = data.preco_medio.map(f => f.fornecedor);
        const precos = data.preco_medio.map(f => f.preco);
        
        if (charts.precoMedio) charts.precoMedio.destroy();
        
        const ctxPreco = document.getElementById('chartPrecoMedio').getContext('2d');
        charts.precoMedio = new Chart(ctxPreco, {
            type: 'bar',
            data: {
                labels: fornecedoresPreco,
                datasets: [{
                    label: 'Preço Médio (R$/kg)',
                    data: precos,
                    backgroundColor: 'rgba(255, 159, 64, 0.8)',
                    borderColor: 'rgba(255, 159, 64, 1)',
                    borderWidth: 1
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { display: false }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        ticks: {
                            callback: function(value) {
                                return 'R$ ' + value.toFixed(2);
                            }
                        }
                    }
                }
            }
        });
        
    } catch (error) {
        console.error('Erro ao carregar fornecedores:', error);
    }
}

function carregarDashboard() {
    carregarVisaoGeral();
    carregarCustoMargem();
    carregarFornecedores();
}

document.getElementById('filtroForm').addEventListener('submit', function(e) {
    e.preventDefault();
    carregarDashboard();
});

document.addEventListener('DOMContentLoaded', function() {
    const hoje = new Date();
    const trintaDiasAtras = new Date(hoje);
    trintaDiasAtras.setDate(hoje.getDate() - 30);
    
    document.getElementById('data_inicio').valueAsDate = trintaDiasAtras;
    document.getElementById('data_fim').valueAsDate = hoje;
    
    carregarDashboard();
});
