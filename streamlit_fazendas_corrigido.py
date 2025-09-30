import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, date
import json
import os
from io import BytesIO

# ===================================================================
# CONFIGURAÇÃO DA PÁGINA
# ===================================================================

st.set_page_config(
    page_title="G&V Florestal - Controle de Fazendas",
    page_icon="🌲",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ===================================================================
# DADOS INICIAIS E CONFIGURAÇÃO
# ===================================================================

# Arquivo para persistir dados
DADOS_FILE = "dados_fazendas_streamlit.json"

# Dados iniciais das fazendas
DADOS_INICIAIS = {
    "fazendas": [
        {
            "id": 1,
            "nome": "Fazenda São João",
            "estado": "Goiás",
            "cidade": "Mineiros",
            "hectares": 1200.5,
            "status": "ativa",
            "proprietario": "João Silva",
            "telefone": "(64) 99999-1234",
            "email": "joao@fazenda.com",
            "data_cadastro": "2024-01-15"
        },
        {
            "id": 2,
            "nome": "Fazenda Santa Maria",
            "estado": "Mato Grosso",
            "cidade": "Sorriso",
            "hectares": 2500.0,
            "status": "ativa",
            "proprietario": "Maria Santos",
            "telefone": "(65) 98888-5678",
            "email": "maria@fazenda.com",
            "data_cadastro": "2024-02-20"
        },
        {
            "id": 3,
            "nome": "Fazenda Esperança",
            "estado": "Mato Grosso do Sul",
            "cidade": "Dourados",
            "hectares": 800.0,
            "status": "inativa",
            "proprietario": "Carlos Oliveira",
            "telefone": "(67) 97777-9012",
            "email": "carlos@fazenda.com",
            "data_cadastro": "2024-03-10"
        }
    ],
    "plantios": [
        {
            "id": 1,
            "fazenda_id": 1,
            "especie": "Eucalipto",
            "area_plantada": 500.0,
            "data_plantio": "2024-04-15",
            "data_prevista_corte": "2031-04-15",
            "status": "crescimento",
            "observacoes": "Plantio em área de declive suave"
        },
        {
            "id": 2,
            "fazenda_id": 1,
            "especie": "Pinus",
            "area_plantada": 300.0,
            "data_plantio": "2024-05-20",
            "data_prevista_corte": "2039-05-20",
            "status": "crescimento",
            "observacoes": "Área próxima ao rio"
        },
        {
            "id": 3,
            "fazenda_id": 2,
            "especie": "Eucalipto",
            "area_plantada": 1200.0,
            "data_plantio": "2024-03-10",
            "data_prevista_corte": "2031-03-10",
            "status": "crescimento",
            "observacoes": "Plantio mecanizado"
        }
    ],
    "manutencoes": [
        {
            "id": 1,
            "plantio_id": 1,
            "tipo": "Adubação",
            "data": "2024-06-15",
            "custo": 2500.00,
            "responsavel": "Equipe Técnica A",
            "observacoes": "Aplicação de NPK 20-05-20"
        },
        {
            "id": 2,
            "plantio_id": 1,
            "tipo": "Controle de Pragas",
            "data": "2024-07-20",
            "custo": 1800.00,
            "responsavel": "Equipe Técnica B",
            "observacoes": "Aplicação de inseticida para formigas"
        },
        {
            "id": 3,
            "plantio_id": 2,
            "tipo": "Poda",
            "data": "2024-08-10",
            "custo": 3200.00,
            "responsavel": "Equipe Técnica A",
            "observacoes": "Poda de formação"
        }
    ]
}

# ===================================================================
# FUNÇÕES AUXILIARES
# ===================================================================

def carregar_dados():
    """Carrega dados do arquivo JSON ou retorna dados iniciais"""
    if os.path.exists(DADOS_FILE):
        try:
            with open(DADOS_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return DADOS_INICIAIS.copy()
    return DADOS_INICIAIS.copy()

def salvar_dados(dados):
    """Salva dados no arquivo JSON"""
    try:
        with open(DADOS_FILE, 'w', encoding='utf-8') as f:
            json.dump(dados, f, ensure_ascii=False, indent=2)
        return True
    except:
        return False

def gerar_proximo_id(lista):
    """Gera o próximo ID disponível"""
    if not lista:
        return 1
    return max(item['id'] for item in lista) + 1

def formatar_moeda(valor):
    """Formata valor como moeda brasileira"""
    return f"R$ {valor:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')

def calcular_idade_plantio(data_plantio):
    """Calcula idade do plantio em anos"""
    try:
        data_plantio_obj = datetime.strptime(data_plantio, "%Y-%m-%d").date()
        hoje = date.today()
        idade = hoje - data_plantio_obj
        return idade.days / 365.25
    except:
        return 0

# ===================================================================
# INTERFACE PRINCIPAL
# ===================================================================

def main():
    # Carregar dados
    dados = carregar_dados()
    
    # Título principal
    st.title("🌲 G&V Florestal - Sistema de Controle de Fazendas")
    st.markdown("---")
    
    # Menu lateral
    st.sidebar.title("📋 Menu de Navegação")
    opcao = st.sidebar.selectbox(
        "Escolha uma opção:",
        [
            "🏠 Dashboard",
            "🏡 Gerenciar Fazendas", 
            "🌱 Gerenciar Plantios",
            "🔧 Gerenciar Manutenções",
            "📊 Relatórios",
            "📤 Exportar Dados",
            "📥 Importar Dados"
        ]
    )
    
    # Executar função baseada na opção selecionada
    if opcao == "🏠 Dashboard":
        mostrar_dashboard(dados)
    elif opcao == "🏡 Gerenciar Fazendas":
        gerenciar_fazendas(dados)
    elif opcao == "🌱 Gerenciar Plantios":
        gerenciar_plantios(dados)
    elif opcao == "🔧 Gerenciar Manutenções":
        gerenciar_manutencoes(dados)
    elif opcao == "📊 Relatórios":
        mostrar_relatorios(dados)
    elif opcao == "📤 Exportar Dados":
        exportar_dados(dados)
    elif opcao == "📥 Importar Dados":
        importar_dados()

# ===================================================================
# DASHBOARD
# ===================================================================

def mostrar_dashboard(dados):
    st.header("📊 Dashboard - Visão Geral")
    
    # Métricas principais
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        total_fazendas = len(dados['fazendas'])
        fazendas_ativas = len([f for f in dados['fazendas'] if f['status'] == 'ativa'])
        st.metric(
            label="Total de Fazendas",
            value=total_fazendas,
            delta=f"{fazendas_ativas} ativas"
        )
    
    with col2:
        total_hectares = sum(f['hectares'] for f in dados['fazendas'])
        st.metric(
            label="Total de Hectares",
            value=f"{total_hectares:,.1f}",
            delta="ha"
        )
    
    with col3:
        total_plantios = len(dados['plantios'])
        area_plantada = sum(p['area_plantada'] for p in dados['plantios'])
        st.metric(
            label="Total de Plantios",
            value=total_plantios,
            delta=f"{area_plantada:,.1f} ha"
        )
    
    with col4:
        total_manutencoes = len(dados['manutencoes'])
        custo_total = sum(m['custo'] for m in dados['manutencoes'])
        st.metric(
            label="Manutenções",
            value=total_manutencoes,
            delta=formatar_moeda(custo_total)
        )
    
    st.markdown("---")
    
    # Gráficos
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📈 Distribuição por Estado")
        if dados['fazendas']:
            df_estados = pd.DataFrame(dados['fazendas'])
            contagem_estados = df_estados['estado'].value_counts()
            
            fig = px.pie(
                values=contagem_estados.values,
                names=contagem_estados.index,
                title="Fazendas por Estado"
            )
            st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("🌱 Plantios por Espécie")
        if dados['plantios']:
            df_plantios = pd.DataFrame(dados['plantios'])
            especies = df_plantios.groupby('especie')['area_plantada'].sum()
            
            fig = px.bar(
                x=especies.index,
                y=especies.values,
                title="Área Plantada por Espécie (ha)",
                labels={'x': 'Espécie', 'y': 'Área (ha)'}
            )
            st.plotly_chart(fig, use_container_width=True)
    
    # Tabela de fazendas recentes
    st.subheader("🏡 Fazendas Cadastradas Recentemente")
    if dados['fazendas']:
        df_fazendas = pd.DataFrame(dados['fazendas'])
        df_fazendas['data_cadastro'] = pd.to_datetime(df_fazendas['data_cadastro'])
        df_recentes = df_fazendas.nlargest(5, 'data_cadastro')
        
        st.dataframe(
            df_recentes[['nome', 'estado', 'cidade', 'hectares', 'status', 'data_cadastro']],
            use_container_width=True
        )

# ===================================================================
# GERENCIAR FAZENDAS
# ===================================================================

def gerenciar_fazendas(dados):
    st.header("🏡 Gerenciar Fazendas")
    
    # Tabs para organizar funcionalidades
    tab1, tab2, tab3 = st.tabs(["📋 Listar", "➕ Adicionar", "✏️ Editar/Excluir"])
    
    with tab1:
        listar_fazendas(dados)
    
    with tab2:
        adicionar_fazenda(dados)
    
    with tab3:
        editar_excluir_fazenda(dados)

def listar_fazendas(dados):
    st.subheader("📋 Lista de Fazendas")
    
    if not dados['fazendas']:
        st.warning("Nenhuma fazenda cadastrada.")
        return
    
    # Filtros
    col1, col2, col3 = st.columns(3)
    
    with col1:
        estados = list(set(f['estado'] for f in dados['fazendas']))
        estado_filtro = st.selectbox("Filtrar por Estado:", ["Todos"] + estados)
    
    with col2:
        status_filtro = st.selectbox("Filtrar por Status:", ["Todos", "ativa", "inativa"])
    
    with col3:
        ordenar_por = st.selectbox("Ordenar por:", ["nome", "hectares", "data_cadastro"])
    
    # Aplicar filtros
    fazendas_filtradas = dados['fazendas'].copy()
    
    if estado_filtro != "Todos":
        fazendas_filtradas = [f for f in fazendas_filtradas if f['estado'] == estado_filtro]
    
    if status_filtro != "Todos":
        fazendas_filtradas = [f for f in fazendas_filtradas if f['status'] == status_filtro]
    
    # Ordenar
    fazendas_filtradas.sort(key=lambda x: x[ordenar_por])
    
    # Exibir tabela
    if fazendas_filtradas:
        df = pd.DataFrame(fazendas_filtradas)
        st.dataframe(df, use_container_width=True)
        
        # Estatísticas dos filtros
        st.info(f"Mostrando {len(fazendas_filtradas)} de {len(dados['fazendas'])} fazendas")
    else:
        st.warning("Nenhuma fazenda encontrada com os filtros aplicados.")

def adicionar_fazenda(dados):
    st.subheader("➕ Adicionar Nova Fazenda")
    
    with st.form("form_adicionar_fazenda"):
        col1, col2 = st.columns(2)
        
        with col1:
            nome = st.text_input("Nome da Fazenda*")
            estado = st.selectbox("Estado*", [
                "Acre", "Alagoas", "Amapá", "Amazonas", "Bahia", "Ceará",
                "Distrito Federal", "Espírito Santo", "Goiás", "Maranhão",
                "Mato Grosso", "Mato Grosso do Sul", "Minas Gerais", "Pará",
                "Paraíba", "Paraná", "Pernambuco", "Piauí", "Rio de Janeiro",
                "Rio Grande do Norte", "Rio Grande do Sul", "Rondônia",
                "Roraima", "Santa Catarina", "São Paulo", "Sergipe", "Tocantins"
            ])
            cidade = st.text_input("Cidade*")
            hectares = st.number_input("Hectares*", min_value=0.1, step=0.1)
        
        with col2:
            proprietario = st.text_input("Proprietário*")
            telefone = st.text_input("Telefone")
            email = st.text_input("Email")
            status = st.selectbox("Status*", ["ativa", "inativa"])
        
        submitted = st.form_submit_button("💾 Salvar Fazenda")
        
        if submitted:
            if nome and estado and cidade and hectares and proprietario:
                nova_fazenda = {
                    "id": gerar_proximo_id(dados['fazendas']),
                    "nome": nome,
                    "estado": estado,
                    "cidade": cidade,
                    "hectares": hectares,
                    "status": status,
                    "proprietario": proprietario,
                    "telefone": telefone,
                    "email": email,
                    "data_cadastro": date.today().strftime("%Y-%m-%d")
                }
                
                dados['fazendas'].append(nova_fazenda)
                
                if salvar_dados(dados):
                    st.success("✅ Fazenda adicionada com sucesso!")
                    st.rerun()
                else:
                    st.error("❌ Erro ao salvar dados.")
            else:
                st.error("❌ Preencha todos os campos obrigatórios (*).")

def editar_excluir_fazenda(dados):
    st.subheader("✏️ Editar/Excluir Fazenda")
    
    if not dados['fazendas']:
        st.warning("Nenhuma fazenda cadastrada.")
        return
    
    # Seleção da fazenda
    fazendas_opcoes = {f"{f['nome']} - {f['estado']}": f['id'] for f in dados['fazendas']}
    fazenda_selecionada = st.selectbox("Selecione uma fazenda:", list(fazendas_opcoes.keys()))
    
    if fazenda_selecionada:
        fazenda_id = fazendas_opcoes[fazenda_selecionada]
        fazenda = next(f for f in dados['fazendas'] if f['id'] == fazenda_id)
        
        # Tabs para editar ou excluir
        tab_edit, tab_delete = st.tabs(["✏️ Editar", "🗑️ Excluir"])
        
        with tab_edit:
            with st.form("form_editar_fazenda"):
                col1, col2 = st.columns(2)
                
                with col1:
                    nome = st.text_input("Nome da Fazenda*", value=fazenda['nome'])
                    estado = st.selectbox("Estado*", [
                        "Acre", "Alagoas", "Amapá", "Amazonas", "Bahia", "Ceará",
                        "Distrito Federal", "Espírito Santo", "Goiás", "Maranhão",
                        "Mato Grosso", "Mato Grosso do Sul", "Minas Gerais", "Pará",
                        "Paraíba", "Paraná", "Pernambuco", "Piauí", "Rio de Janeiro",
                        "Rio Grande do Norte", "Rio Grande do Sul", "Rondônia",
                        "Roraima", "Santa Catarina", "São Paulo", "Sergipe", "Tocantins"
                    ], index=[
                        "Acre", "Alagoas", "Amapá", "Amazonas", "Bahia", "Ceará",
                        "Distrito Federal", "Espírito Santo", "Goiás", "Maranhão",
                        "Mato Grosso", "Mato Grosso do Sul", "Minas Gerais", "Pará",
                        "Paraíba", "Paraná", "Pernambuco", "Piauí", "Rio de Janeiro",
                        "Rio Grande do Norte", "Rio Grande do Sul", "Rondônia",
                        "Roraima", "Santa Catarina", "São Paulo", "Sergipe", "Tocantins"
                    ].index(fazenda['estado']))
                    cidade = st.text_input("Cidade*", value=fazenda['cidade'])
                    hectares = st.number_input("Hectares*", min_value=0.1, step=0.1, value=fazenda['hectares'])
                
                with col2:
                    proprietario = st.text_input("Proprietário*", value=fazenda['proprietario'])
                    telefone = st.text_input("Telefone", value=fazenda.get('telefone', ''))
                    email = st.text_input("Email", value=fazenda.get('email', ''))
                    status = st.selectbox("Status*", ["ativa", "inativa"], 
                                        index=0 if fazenda['status'] == 'ativa' else 1)
                
                submitted = st.form_submit_button("💾 Salvar Alterações")
                
                if submitted:
                    if nome and estado and cidade and hectares and proprietario:
                        # Atualizar fazenda
                        for i, f in enumerate(dados['fazendas']):
                            if f['id'] == fazenda_id:
                                dados['fazendas'][i].update({
                                    "nome": nome,
                                    "estado": estado,
                                    "cidade": cidade,
                                    "hectares": hectares,
                                    "status": status,
                                    "proprietario": proprietario,
                                    "telefone": telefone,
                                    "email": email
                                })
                                break
                        
                        if salvar_dados(dados):
                            st.success("✅ Fazenda atualizada com sucesso!")
                            st.rerun()
                        else:
                            st.error("❌ Erro ao salvar dados.")
                    else:
                        st.error("❌ Preencha todos os campos obrigatórios (*).")
        
        with tab_delete:
            st.warning("⚠️ Esta ação não pode ser desfeita!")
            st.write(f"**Fazenda:** {fazenda['nome']}")
            st.write(f"**Estado:** {fazenda['estado']}")
            st.write(f"**Proprietário:** {fazenda['proprietario']}")
            
            if st.button("🗑️ Confirmar Exclusão", type="secondary"):
                # Verificar se há plantios associados
                plantios_associados = [p for p in dados['plantios'] if p['fazenda_id'] == fazenda_id]
                
                if plantios_associados:
                    st.error(f"❌ Não é possível excluir. Existem {len(plantios_associados)} plantios associados a esta fazenda.")
                else:
                    # Remover fazenda
                    dados['fazendas'] = [f for f in dados['fazendas'] if f['id'] != fazenda_id]
                    
                    if salvar_dados(dados):
                        st.success("✅ Fazenda excluída com sucesso!")
                        st.rerun()
                    else:
                        st.error("❌ Erro ao salvar dados.")

# ===================================================================
# GERENCIAR PLANTIOS
# ===================================================================

def gerenciar_plantios(dados):
    st.header("🌱 Gerenciar Plantios")
    
    # Tabs para organizar funcionalidades
    tab1, tab2, tab3 = st.tabs(["📋 Listar", "➕ Adicionar", "✏️ Editar/Excluir"])
    
    with tab1:
        listar_plantios(dados)
    
    with tab2:
        adicionar_plantio(dados)
    
    with tab3:
        editar_excluir_plantio(dados)

def listar_plantios(dados):
    st.subheader("📋 Lista de Plantios")
    
    if not dados['plantios']:
        st.warning("Nenhum plantio cadastrado.")
        return
    
    # Criar DataFrame com informações das fazendas
    plantios_com_fazenda = []
    for plantio in dados['plantios']:
        fazenda = next((f for f in dados['fazendas'] if f['id'] == plantio['fazenda_id']), None)
        plantio_info = plantio.copy()
        plantio_info['fazenda_nome'] = fazenda['nome'] if fazenda else 'Fazenda não encontrada'
        plantio_info['fazenda_estado'] = fazenda['estado'] if fazenda else ''
        plantio_info['idade_anos'] = calcular_idade_plantio(plantio['data_plantio'])
        plantios_com_fazenda.append(plantio_info)
    
    # Filtros
    col1, col2, col3 = st.columns(3)
    
    with col1:
        especies = list(set(p['especie'] for p in dados['plantios']))
        especie_filtro = st.selectbox("Filtrar por Espécie:", ["Todas"] + especies)
    
    with col2:
        status_filtro = st.selectbox("Filtrar por Status:", ["Todos", "crescimento", "maduro", "cortado"])
    
    with col3:
        ordenar_por = st.selectbox("Ordenar por:", ["data_plantio", "area_plantada", "fazenda_nome"])
    
    # Aplicar filtros
    plantios_filtrados = plantios_com_fazenda.copy()
    
    if especie_filtro != "Todas":
        plantios_filtrados = [p for p in plantios_filtrados if p['especie'] == especie_filtro]
    
    if status_filtro != "Todos":
        plantios_filtrados = [p for p in plantios_filtrados if p['status'] == status_filtro]
    
    # Ordenar
    plantios_filtrados.sort(key=lambda x: x[ordenar_por])
    
    # Exibir tabela
    if plantios_filtrados:
        df = pd.DataFrame(plantios_filtrados)
        colunas_exibir = ['fazenda_nome', 'fazenda_estado', 'especie', 'area_plantada', 
                         'data_plantio', 'data_prevista_corte', 'status', 'idade_anos']
        
        # Renomear colunas para exibição
        df_exibir = df[colunas_exibir].copy()
        df_exibir.columns = ['Fazenda', 'Estado', 'Espécie', 'Área (ha)', 
                            'Data Plantio', 'Previsão Corte', 'Status', 'Idade (anos)']
        
        # Formatar idade
        df_exibir['Idade (anos)'] = df_exibir['Idade (anos)'].round(1)
        
        st.dataframe(df_exibir, use_container_width=True)
        
        # Estatísticas dos filtros
        area_total = sum(p['area_plantada'] for p in plantios_filtrados)
        st.info(f"Mostrando {len(plantios_filtrados)} de {len(dados['plantios'])} plantios - Área total: {area_total:,.1f} ha")
    else:
        st.warning("Nenhum plantio encontrado com os filtros aplicados.")

def adicionar_plantio(dados):
    st.subheader("➕ Adicionar Novo Plantio")
    
    if not dados['fazendas']:
        st.warning("É necessário cadastrar pelo menos uma fazenda antes de adicionar plantios.")
        return
    
    with st.form("form_adicionar_plantio"):
        col1, col2 = st.columns(2)
        
        with col1:
            # Seleção da fazenda
            fazendas_opcoes = {f"{f['nome']} - {f['estado']}": f['id'] for f in dados['fazendas'] if f['status'] == 'ativa'}
            if not fazendas_opcoes:
                st.error("Nenhuma fazenda ativa disponível.")
                return
            
            fazenda_selecionada = st.selectbox("Fazenda*", list(fazendas_opcoes.keys()))
            fazenda_id = fazendas_opcoes[fazenda_selecionada]
            
            especie = st.selectbox("Espécie*", ["Eucalipto", "Pinus", "Teca", "Mogno", "Cedro", "Outra"])
            if especie == "Outra":
                especie = st.text_input("Especifique a espécie*")
            
            area_plantada = st.number_input("Área Plantada (ha)*", min_value=0.1, step=0.1)
            
        with col2:
            data_plantio = st.date_input("Data do Plantio*", value=date.today())
            
            # Calcular data prevista de corte baseada na espécie
            anos_corte = {"Eucalipto": 7, "Pinus": 15, "Teca": 25, "Mogno": 30, "Cedro": 20}
            anos_default = anos_corte.get(especie, 10)
            
            anos_para_corte = st.number_input("Anos para Corte*", min_value=1, max_value=50, value=anos_default)
            
            status = st.selectbox("Status*", ["crescimento", "maduro", "cortado"])
            
            observacoes = st.text_area("Observações")
        
        submitted = st.form_submit_button("💾 Salvar Plantio")
        
        if submitted:
            if fazenda_id and especie and area_plantada and data_plantio:
                # Calcular data prevista de corte
                data_plantio_obj = data_plantio
                data_prevista_corte = date(
                    data_plantio_obj.year + anos_para_corte,
                    data_plantio_obj.month,
                    data_plantio_obj.day
                )
                
                novo_plantio = {
                    "id": gerar_proximo_id(dados['plantios']),
                    "fazenda_id": fazenda_id,
                    "especie": especie,
                    "area_plantada": area_plantada,
                    "data_plantio": data_plantio.strftime("%Y-%m-%d"),
                    "data_prevista_corte": data_prevista_corte.strftime("%Y-%m-%d"),
                    "status": status,
                    "observacoes": observacoes
                }
                
                dados['plantios'].append(novo_plantio)
                
                if salvar_dados(dados):
                    st.success("✅ Plantio adicionado com sucesso!")
                    st.rerun()
                else:
                    st.error("❌ Erro ao salvar dados.")
            else:
                st.error("❌ Preencha todos os campos obrigatórios (*).")

def editar_excluir_plantio(dados):
    st.subheader("✏️ Editar/Excluir Plantio")
    
    if not dados['plantios']:
        st.warning("Nenhum plantio cadastrado.")
        return
    
    # Seleção do plantio
    plantios_opcoes = {}
    for plantio in dados['plantios']:
        fazenda = next((f for f in dados['fazendas'] if f['id'] == plantio['fazenda_id']), None)
        fazenda_nome = fazenda['nome'] if fazenda else 'Fazenda não encontrada'
        plantios_opcoes[f"{fazenda_nome} - {plantio['especie']} ({plantio['area_plantada']} ha)"] = plantio['id']
    
    plantio_selecionado = st.selectbox("Selecione um plantio:", list(plantios_opcoes.keys()))
    
    if plantio_selecionado:
        plantio_id = plantios_opcoes[plantio_selecionado]
        plantio = next(p for p in dados['plantios'] if p['id'] == plantio_id)
        
        # Tabs para editar ou excluir
        tab_edit, tab_delete = st.tabs(["✏️ Editar", "🗑️ Excluir"])
        
        with tab_edit:
            with st.form("form_editar_plantio"):
                col1, col2 = st.columns(2)
                
                with col1:
                    # Seleção da fazenda
                    fazendas_opcoes = {f"{f['nome']} - {f['estado']}": f['id'] for f in dados['fazendas'] if f['status'] == 'ativa'}
                    fazenda_atual = next(f for f in dados['fazendas'] if f['id'] == plantio['fazenda_id'])
                    fazenda_atual_key = f"{fazenda_atual['nome']} - {fazenda_atual['estado']}"
                    
                    fazenda_selecionada = st.selectbox("Fazenda*", list(fazendas_opcoes.keys()), 
                                                     index=list(fazendas_opcoes.keys()).index(fazenda_atual_key))
                    fazenda_id = fazendas_opcoes[fazenda_selecionada]
                    
                    especies_opcoes = ["Eucalipto", "Pinus", "Teca", "Mogno", "Cedro", "Outra"]
                    if plantio['especie'] in especies_opcoes:
                        especie_index = especies_opcoes.index(plantio['especie'])
                    else:
                        especie_index = especies_opcoes.index("Outra")
                    
                    especie = st.selectbox("Espécie*", especies_opcoes, index=especie_index)
                    if especie == "Outra":
                        especie = st.text_input("Especifique a espécie*", value=plantio['especie'])
                    
                    area_plantada = st.number_input("Área Plantada (ha)*", min_value=0.1, step=0.1, 
                                                  value=plantio['area_plantada'])
                
                with col2:
                    data_plantio = st.date_input("Data do Plantio*", 
                                               value=datetime.strptime(plantio['data_plantio'], "%Y-%m-%d").date())
                    
                    data_prevista_corte = st.date_input("Data Prevista Corte*",
                                                      value=datetime.strptime(plantio['data_prevista_corte'], "%Y-%m-%d").date())
                    
                    status = st.selectbox("Status*", ["crescimento", "maduro", "cortado"],
                                        index=["crescimento", "maduro", "cortado"].index(plantio['status']))
                    
                    observacoes = st.text_area("Observações", value=plantio.get('observacoes', ''))
                
                submitted = st.form_submit_button("💾 Salvar Alterações")
                
                if submitted:
                    if fazenda_id and especie and area_plantada and data_plantio and data_prevista_corte:
                        # Atualizar plantio
                        for i, p in enumerate(dados['plantios']):
                            if p['id'] == plantio_id:
                                dados['plantios'][i].update({
                                    "fazenda_id": fazenda_id,
                                    "especie": especie,
                                    "area_plantada": area_plantada,
                                    "data_plantio": data_plantio.strftime("%Y-%m-%d"),
                                    "data_prevista_corte": data_prevista_corte.strftime("%Y-%m-%d"),
                                    "status": status,
                                    "observacoes": observacoes
                                })
                                break
                        
                        if salvar_dados(dados):
                            st.success("✅ Plantio atualizado com sucesso!")
                            st.rerun()
                        else:
                            st.error("❌ Erro ao salvar dados.")
                    else:
                        st.error("❌ Preencha todos os campos obrigatórios (*).")
        
        with tab_delete:
            st.warning("⚠️ Esta ação não pode ser desfeita!")
            fazenda = next(f for f in dados['fazendas'] if f['id'] == plantio['fazenda_id'])
            st.write(f"**Fazenda:** {fazenda['nome']}")
            st.write(f"**Espécie:** {plantio['especie']}")
            st.write(f"**Área:** {plantio['area_plantada']} ha")
            st.write(f"**Data Plantio:** {plantio['data_plantio']}")
            
            if st.button("🗑️ Confirmar Exclusão", type="secondary"):
                # Verificar se há manutenções associadas
                manutencoes_associadas = [m for m in dados['manutencoes'] if m['plantio_id'] == plantio_id]
                
                if manutencoes_associadas:
                    st.error(f"❌ Não é possível excluir. Existem {len(manutencoes_associadas)} manutenções associadas a este plantio.")
                else:
                    # Remover plantio
                    dados['plantios'] = [p for p in dados['plantios'] if p['id'] != plantio_id]
                    
                    if salvar_dados(dados):
                        st.success("✅ Plantio excluído com sucesso!")
                        st.rerun()
                    else:
                        st.error("❌ Erro ao salvar dados.")

# ===================================================================
# GERENCIAR MANUTENÇÕES
# ===================================================================

def gerenciar_manutencoes(dados):
    st.header("🔧 Gerenciar Manutenções")
    
    # Tabs para organizar funcionalidades
    tab1, tab2, tab3 = st.tabs(["📋 Listar", "➕ Adicionar", "✏️ Editar/Excluir"])
    
    with tab1:
        listar_manutencoes(dados)
    
    with tab2:
        adicionar_manutencao(dados)
    
    with tab3:
        editar_excluir_manutencao(dados)

def listar_manutencoes(dados):
    st.subheader("📋 Lista de Manutenções")
    
    if not dados['manutencoes']:
        st.warning("Nenhuma manutenção cadastrada.")
        return
    
    # Criar DataFrame com informações dos plantios e fazendas
    manutencoes_com_info = []
    for manutencao in dados['manutencoes']:
        plantio = next((p for p in dados['plantios'] if p['id'] == manutencao['plantio_id']), None)
        if plantio:
            fazenda = next((f for f in dados['fazendas'] if f['id'] == plantio['fazenda_id']), None)
            manutencao_info = manutencao.copy()
            manutencao_info['fazenda_nome'] = fazenda['nome'] if fazenda else 'Fazenda não encontrada'
            manutencao_info['plantio_especie'] = plantio['especie']
            manutencao_info['plantio_area'] = plantio['area_plantada']
            manutencoes_com_info.append(manutencao_info)
    
    # Filtros
    col1, col2, col3 = st.columns(3)
    
    with col1:
        tipos = list(set(m['tipo'] for m in dados['manutencoes']))
        tipo_filtro = st.selectbox("Filtrar por Tipo:", ["Todos"] + tipos)
    
    with col2:
        # Filtro por período
        periodo_filtro = st.selectbox("Período:", ["Todos", "Último mês", "Últimos 3 meses", "Último ano"])
    
    with col3:
        ordenar_por = st.selectbox("Ordenar por:", ["data", "custo", "tipo"])
    
    # Aplicar filtros
    manutencoes_filtradas = manutencoes_com_info.copy()
    
    if tipo_filtro != "Todos":
        manutencoes_filtradas = [m for m in manutencoes_filtradas if m['tipo'] == tipo_filtro]
    
    # Filtro por período
    if periodo_filtro != "Todos":
        hoje = date.today()
        if periodo_filtro == "Último mês":
            data_limite = date(hoje.year, hoje.month - 1 if hoje.month > 1 else 12, hoje.day)
        elif periodo_filtro == "Últimos 3 meses":
            data_limite = date(hoje.year, hoje.month - 3 if hoje.month > 3 else 12 + hoje.month - 3, hoje.day)
        elif periodo_filtro == "Último ano":
            data_limite = date(hoje.year - 1, hoje.month, hoje.day)
        
        manutencoes_filtradas = [m for m in manutencoes_filtradas 
                               if datetime.strptime(m['data'], "%Y-%m-%d").date() >= data_limite]
    
    # Ordenar
    if ordenar_por == "data":
        manutencoes_filtradas.sort(key=lambda x: x['data'], reverse=True)
    else:
        manutencoes_filtradas.sort(key=lambda x: x[ordenar_por])
    
    # Exibir tabela
    if manutencoes_filtradas:
        df = pd.DataFrame(manutencoes_filtradas)
        colunas_exibir = ['fazenda_nome', 'plantio_especie', 'tipo', 'data', 'custo', 'responsavel']
        
        # Renomear colunas para exibição
        df_exibir = df[colunas_exibir].copy()
        df_exibir.columns = ['Fazenda', 'Espécie', 'Tipo', 'Data', 'Custo', 'Responsável']
        
        # Formatar custo
        df_exibir['Custo'] = df_exibir['Custo'].apply(formatar_moeda)
        
        st.dataframe(df_exibir, use_container_width=True)
        
        # Estatísticas dos filtros
        custo_total = sum(m['custo'] for m in manutencoes_filtradas)
        st.info(f"Mostrando {len(manutencoes_filtradas)} de {len(dados['manutencoes'])} manutenções - Custo total: {formatar_moeda(custo_total)}")
    else:
        st.warning("Nenhuma manutenção encontrada com os filtros aplicados.")

def adicionar_manutencao(dados):
    st.subheader("➕ Adicionar Nova Manutenção")
    
    if not dados['plantios']:
        st.warning("É necessário cadastrar pelo menos um plantio antes de adicionar manutenções.")
        return
    
    with st.form("form_adicionar_manutencao"):
        col1, col2 = st.columns(2)
        
        with col1:
            # Seleção do plantio
            plantios_opcoes = {}
            for plantio in dados['plantios']:
                fazenda = next((f for f in dados['fazendas'] if f['id'] == plantio['fazenda_id']), None)
                fazenda_nome = fazenda['nome'] if fazenda else 'Fazenda não encontrada'
                plantios_opcoes[f"{fazenda_nome} - {plantio['especie']} ({plantio['area_plantada']} ha)"] = plantio['id']
            
            plantio_selecionado = st.selectbox("Plantio*", list(plantios_opcoes.keys()))
            plantio_id = plantios_opcoes[plantio_selecionado]
            
            tipo = st.selectbox("Tipo de Manutenção*", [
                "Adubação", "Controle de Pragas", "Controle de Ervas Daninhas",
                "Poda", "Irrigação", "Replantio", "Monitoramento", "Outra"
            ])
            if tipo == "Outra":
                tipo = st.text_input("Especifique o tipo*")
            
            data_manutencao = st.date_input("Data da Manutenção*", value=date.today())
        
        with col2:
            custo = st.number_input("Custo (R$)*", min_value=0.0, step=0.01)
            responsavel = st.text_input("Responsável*")
            observacoes = st.text_area("Observações")
        
        submitted = st.form_submit_button("💾 Salvar Manutenção")
        
        if submitted:
            if plantio_id and tipo and data_manutencao and custo >= 0 and responsavel:
                nova_manutencao = {
                    "id": gerar_proximo_id(dados['manutencoes']),
                    "plantio_id": plantio_id,
                    "tipo": tipo,
                    "data": data_manutencao.strftime("%Y-%m-%d"),
                    "custo": custo,
                    "responsavel": responsavel,
                    "observacoes": observacoes
                }
                
                dados['manutencoes'].append(nova_manutencao)
                
                if salvar_dados(dados):
                    st.success("✅ Manutenção adicionada com sucesso!")
                    st.rerun()
                else:
                    st.error("❌ Erro ao salvar dados.")
            else:
                st.error("❌ Preencha todos os campos obrigatórios (*).")

def editar_excluir_manutencao(dados):
    st.subheader("✏️ Editar/Excluir Manutenção")
    
    if not dados['manutencoes']:
        st.warning("Nenhuma manutenção cadastrada.")
        return
    
    # Seleção da manutenção
    manutencoes_opcoes = {}
    for manutencao in dados['manutencoes']:
        plantio = next((p for p in dados['plantios'] if p['id'] == manutencao['plantio_id']), None)
        if plantio:
            fazenda = next((f for f in dados['fazendas'] if f['id'] == plantio['fazenda_id']), None)
            fazenda_nome = fazenda['nome'] if fazenda else 'Fazenda não encontrada'
            manutencoes_opcoes[f"{fazenda_nome} - {manutencao['tipo']} ({manutencao['data']})"] = manutencao['id']
    
    if not manutencoes_opcoes:
        st.warning("Nenhuma manutenção válida encontrada.")
        return
    
    manutencao_selecionada = st.selectbox("Selecione uma manutenção:", list(manutencoes_opcoes.keys()))
    
    if manutencao_selecionada:
        manutencao_id = manutencoes_opcoes[manutencao_selecionada]
        manutencao = next(m for m in dados['manutencoes'] if m['id'] == manutencao_id)
        
        # Tabs para editar ou excluir
        tab_edit, tab_delete = st.tabs(["✏️ Editar", "🗑️ Excluir"])
        
        with tab_edit:
            with st.form("form_editar_manutencao"):
                col1, col2 = st.columns(2)
                
                with col1:
                    # Seleção do plantio
                    plantios_opcoes = {}
                    for plantio in dados['plantios']:
                        fazenda = next((f for f in dados['fazendas'] if f['id'] == plantio['fazenda_id']), None)
                        fazenda_nome = fazenda['nome'] if fazenda else 'Fazenda não encontrada'
                        plantios_opcoes[f"{fazenda_nome} - {plantio['especie']} ({plantio['area_plantada']} ha)"] = plantio['id']
                    
                    plantio_atual = next(p for p in dados['plantios'] if p['id'] == manutencao['plantio_id'])
                    fazenda_atual = next(f for f in dados['fazendas'] if f['id'] == plantio_atual['fazenda_id'])
                    plantio_atual_key = f"{fazenda_atual['nome']} - {plantio_atual['especie']} ({plantio_atual['area_plantada']} ha)"
                    
                    plantio_selecionado = st.selectbox("Plantio*", list(plantios_opcoes.keys()),
                                                     index=list(plantios_opcoes.keys()).index(plantio_atual_key))
                    plantio_id = plantios_opcoes[plantio_selecionado]
                    
                    tipos_opcoes = [
                        "Adubação", "Controle de Pragas", "Controle de Ervas Daninhas",
                        "Poda", "Irrigação", "Replantio", "Monitoramento", "Outra"
                    ]
                    
                    if manutencao['tipo'] in tipos_opcoes:
                        tipo_index = tipos_opcoes.index(manutencao['tipo'])
                    else:
                        tipo_index = tipos_opcoes.index("Outra")
                    
                    tipo = st.selectbox("Tipo de Manutenção*", tipos_opcoes, index=tipo_index)
                    if tipo == "Outra":
                        tipo = st.text_input("Especifique o tipo*", value=manutencao['tipo'])
                    
                    data_manutencao = st.date_input("Data da Manutenção*",
                                                  value=datetime.strptime(manutencao['data'], "%Y-%m-%d").date())
                
                with col2:
                    custo = st.number_input("Custo (R$)*", min_value=0.0, step=0.01, value=manutencao['custo'])
                    responsavel = st.text_input("Responsável*", value=manutencao['responsavel'])
                    observacoes = st.text_area("Observações", value=manutencao.get('observacoes', ''))
                
                submitted = st.form_submit_button("💾 Salvar Alterações")
                
                if submitted:
                    if plantio_id and tipo and data_manutencao and custo >= 0 and responsavel:
                        # Atualizar manutenção
                        for i, m in enumerate(dados['manutencoes']):
                            if m['id'] == manutencao_id:
                                dados['manutencoes'][i].update({
                                    "plantio_id": plantio_id,
                                    "tipo": tipo,
                                    "data": data_manutencao.strftime("%Y-%m-%d"),
                                    "custo": custo,
                                    "responsavel": responsavel,
                                    "observacoes": observacoes
                                })
                                break
                        
                        if salvar_dados(dados):
                            st.success("✅ Manutenção atualizada com sucesso!")
                            st.rerun()
                        else:
                            st.error("❌ Erro ao salvar dados.")
                    else:
                        st.error("❌ Preencha todos os campos obrigatórios (*).")
        
        with tab_delete:
            st.warning("⚠️ Esta ação não pode ser desfeita!")
            plantio = next(p for p in dados['plantios'] if p['id'] == manutencao['plantio_id'])
            fazenda = next(f for f in dados['fazendas'] if f['id'] == plantio['fazenda_id'])
            
            st.write(f"**Fazenda:** {fazenda['nome']}")
            st.write(f"**Plantio:** {plantio['especie']} ({plantio['area_plantada']} ha)")
            st.write(f"**Tipo:** {manutencao['tipo']}")
            st.write(f"**Data:** {manutencao['data']}")
            st.write(f"**Custo:** {formatar_moeda(manutencao['custo'])}")
            
            if st.button("🗑️ Confirmar Exclusão", type="secondary"):
                # Remover manutenção
                dados['manutencoes'] = [m for m in dados['manutencoes'] if m['id'] != manutencao_id]
                
                if salvar_dados(dados):
                    st.success("✅ Manutenção excluída com sucesso!")
                    st.rerun()
                else:
                    st.error("❌ Erro ao salvar dados.")

# ===================================================================
# RELATÓRIOS
# ===================================================================

def mostrar_relatorios(dados):
    st.header("📊 Relatórios")
    
    # Tabs para diferentes tipos de relatórios
    tab1, tab2, tab3, tab4 = st.tabs(["📈 Geral", "🏡 Fazendas", "🌱 Plantios", "💰 Custos"])
    
    with tab1:
        relatorio_geral(dados)
    
    with tab2:
        relatorio_fazendas(dados)
    
    with tab3:
        relatorio_plantios(dados)
    
    with tab4:
        relatorio_custos(dados)

def relatorio_geral(dados):
    st.subheader("📈 Relatório Geral")
    
    # Resumo executivo
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Fazendas", len(dados['fazendas']))
        fazendas_ativas = len([f for f in dados['fazendas'] if f['status'] == 'ativa'])
        st.metric("Fazendas Ativas", fazendas_ativas)
    
    with col2:
        total_hectares = sum(f['hectares'] for f in dados['fazendas'])
        st.metric("Total Hectares", f"{total_hectares:,.1f}")
        area_plantada = sum(p['area_plantada'] for p in dados['plantios'])
        st.metric("Área Plantada", f"{area_plantada:,.1f} ha")
    
    with col3:
        st.metric("Total Plantios", len(dados['plantios']))
        plantios_crescimento = len([p for p in dados['plantios'] if p['status'] == 'crescimento'])
        st.metric("Em Crescimento", plantios_crescimento)
    
    with col4:
        total_manutencoes = len(dados['manutencoes'])
        st.metric("Total Manutenções", total_manutencoes)
        custo_total = sum(m['custo'] for m in dados['manutencoes'])
        st.metric("Custo Total", formatar_moeda(custo_total))
    
    st.markdown("---")
    
    # Gráficos de visão geral
    col1, col2 = st.columns(2)
    
    with col1:
        if dados['fazendas']:
            st.subheader("Distribuição Geográfica")
            df_fazendas = pd.DataFrame(dados['fazendas'])
            contagem_estados = df_fazendas['estado'].value_counts()
            
            fig = px.bar(
                x=contagem_estados.values,
                y=contagem_estados.index,
                orientation='h',
                title="Fazendas por Estado",
                labels={'x': 'Quantidade', 'y': 'Estado'}
            )
            st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        if dados['plantios']:
            st.subheader("Status dos Plantios")
            df_plantios = pd.DataFrame(dados['plantios'])
            status_count = df_plantios['status'].value_counts()
            
            fig = px.pie(
                values=status_count.values,
                names=status_count.index,
                title="Distribuição por Status"
            )
            st.plotly_chart(fig, use_container_width=True)

def relatorio_fazendas(dados):
    st.subheader("🏡 Relatório de Fazendas")
    
    if not dados['fazendas']:
        st.warning("Nenhuma fazenda cadastrada.")
        return
    
    df_fazendas = pd.DataFrame(dados['fazendas'])
    
    # Análise por estado
    st.subheader("Análise por Estado")
    analise_estados = df_fazendas.groupby('estado').agg({
        'nome': 'count',
        'hectares': ['sum', 'mean']
    }).round(2)
    
    analise_estados.columns = ['Quantidade', 'Total Hectares', 'Média Hectares']
    st.dataframe(analise_estados, use_container_width=True)
    
    # Gráfico de hectares por estado
    fig = px.bar(
        x=analise_estados.index,
        y=analise_estados['Total Hectares'],
        title="Total de Hectares por Estado",
        labels={'x': 'Estado', 'y': 'Hectares'}
    )
    st.plotly_chart(fig, use_container_width=True)
    
    # Top fazendas por tamanho
    st.subheader("Maiores Fazendas")
    top_fazendas = df_fazendas.nlargest(10, 'hectares')[['nome', 'estado', 'hectares', 'proprietario']]
    st.dataframe(top_fazendas, use_container_width=True)

def relatorio_plantios(dados):
    st.subheader("🌱 Relatório de Plantios")
    
    if not dados['plantios']:
        st.warning("Nenhum plantio cadastrado.")
        return
    
    # Criar DataFrame com informações das fazendas
    plantios_com_fazenda = []
    for plantio in dados['plantios']:
        fazenda = next((f for f in dados['fazendas'] if f['id'] == plantio['fazenda_id']), None)
        plantio_info = plantio.copy()
        plantio_info['fazenda_nome'] = fazenda['nome'] if fazenda else 'Fazenda não encontrada'
        plantio_info['fazenda_estado'] = fazenda['estado'] if fazenda else ''
        plantio_info['idade_anos'] = calcular_idade_plantio(plantio['data_plantio'])
        plantios_com_fazenda.append(plantio_info)
    
    df_plantios = pd.DataFrame(plantios_com_fazenda)
    
    # Análise por espécie
    st.subheader("Análise por Espécie")
    analise_especies = df_plantios.groupby('especie').agg({
        'id': 'count',
        'area_plantada': ['sum', 'mean'],
        'idade_anos': 'mean'
    }).round(2)
    
    analise_especies.columns = ['Quantidade', 'Área Total (ha)', 'Área Média (ha)', 'Idade Média (anos)']
    st.dataframe(analise_especies, use_container_width=True)
    
    # Gráficos
    col1, col2 = st.columns(2)
    
    with col1:
        fig = px.pie(
            values=analise_especies['Área Total (ha)'],
            names=analise_especies.index,
            title="Distribuição de Área por Espécie"
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        fig = px.bar(
            x=analise_especies.index,
            y=analise_especies['Idade Média (anos)'],
            title="Idade Média por Espécie",
            labels={'x': 'Espécie', 'y': 'Idade (anos)'}
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # Plantios por ano
    st.subheader("Plantios por Ano")
    df_plantios['ano_plantio'] = pd.to_datetime(df_plantios['data_plantio']).dt.year
    plantios_por_ano = df_plantios.groupby('ano_plantio').agg({
        'id': 'count',
        'area_plantada': 'sum'
    }).round(2)
    
    plantios_por_ano.columns = ['Quantidade', 'Área Total (ha)']
    
    fig = px.line(
        x=plantios_por_ano.index,
        y=plantios_por_ano['Área Total (ha)'],
        title="Evolução da Área Plantada por Ano",
        labels={'x': 'Ano', 'y': 'Área (ha)'}
    )
    st.plotly_chart(fig, use_container_width=True)

def relatorio_custos(dados):
    st.subheader("💰 Relatório de Custos")
    
    if not dados['manutencoes']:
        st.warning("Nenhuma manutenção cadastrada.")
        return
    
    # Criar DataFrame com informações completas
    manutencoes_com_info = []
    for manutencao in dados['manutencoes']:
        plantio = next((p for p in dados['plantios'] if p['id'] == manutencao['plantio_id']), None)
        if plantio:
            fazenda = next((f for f in dados['fazendas'] if f['id'] == plantio['fazenda_id']), None)
            manutencao_info = manutencao.copy()
            manutencao_info['fazenda_nome'] = fazenda['nome'] if fazenda else 'Fazenda não encontrada'
            manutencao_info['fazenda_estado'] = fazenda['estado'] if fazenda else ''
            manutencao_info['plantio_especie'] = plantio['especie']
            manutencao_info['plantio_area'] = plantio['area_plantada']
            manutencoes_com_info.append(manutencao_info)
    
    df_manutencoes = pd.DataFrame(manutencoes_com_info)
    
    # Análise por tipo de manutenção
    st.subheader("Custos por Tipo de Manutenção")
    analise_tipos = df_manutencoes.groupby('tipo').agg({
        'id': 'count',
        'custo': ['sum', 'mean']
    }).round(2)
    
    analise_tipos.columns = ['Quantidade', 'Custo Total', 'Custo Médio']
    analise_tipos['Custo Total'] = analise_tipos['Custo Total'].apply(lambda x: f"R$ {x:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.'))
    analise_tipos['Custo Médio'] = analise_tipos['Custo Médio'].apply(lambda x: f"R$ {x:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.'))
    
    st.dataframe(analise_tipos, use_container_width=True)
    
    # Gráficos de custos
    col1, col2 = st.columns(2)
    
    with col1:
        custos_por_tipo = df_manutencoes.groupby('tipo')['custo'].sum()
        fig = px.pie(
            values=custos_por_tipo.values,
            names=custos_por_tipo.index,
            title="Distribuição de Custos por Tipo"
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        custos_por_fazenda = df_manutencoes.groupby('fazenda_nome')['custo'].sum().nlargest(10)
        fig = px.bar(
            x=custos_por_fazenda.values,
            y=custos_por_fazenda.index,
            orientation='h',
            title="Top 10 Fazendas por Custo",
            labels={'x': 'Custo (R$)', 'y': 'Fazenda'}
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # Evolução temporal dos custos
    st.subheader("Evolução dos Custos")
    df_manutencoes['data'] = pd.to_datetime(df_manutencoes['data'])
    df_manutencoes['mes_ano'] = df_manutencoes['data'].dt.to_period('M')
    
    custos_mensais = df_manutencoes.groupby('mes_ano')['custo'].sum()
    
    fig = px.line(
        x=custos_mensais.index.astype(str),
        y=custos_mensais.values,
        title="Evolução Mensal dos Custos",
        labels={'x': 'Mês/Ano', 'y': 'Custo (R$)'}
    )
    st.plotly_chart(fig, use_container_width=True)
    
    # Custo por hectare
    st.subheader("Custo por Hectare")
    custo_por_plantio = df_manutencoes.groupby(['fazenda_nome', 'plantio_especie', 'plantio_area'])['custo'].sum().reset_index()
    custo_por_plantio['custo_por_ha'] = custo_por_plantio['custo'] / custo_por_plantio['plantio_area']
    custo_por_plantio = custo_por_plantio.sort_values('custo_por_ha', ascending=False)
    
    # Formatar valores para exibição
    custo_por_plantio['custo_formatado'] = custo_por_plantio['custo'].apply(formatar_moeda)
    custo_por_plantio['custo_por_ha_formatado'] = custo_por_plantio['custo_por_ha'].apply(formatar_moeda)
    
    st.dataframe(
        custo_por_plantio[['fazenda_nome', 'plantio_especie', 'plantio_area', 'custo_formatado', 'custo_por_ha_formatado']].head(10),
        columns=['Fazenda', 'Espécie', 'Área (ha)', 'Custo Total', 'Custo/ha'],
        use_container_width=True
    )

# ===================================================================
# EXPORTAR/IMPORTAR DADOS
# ===================================================================

def exportar_dados(dados):
    st.header("📤 Exportar Dados")
    
    # Opções de exportação
    formato = st.selectbox("Formato de exportação:", ["Excel (.xlsx)", "CSV", "JSON"])
    
    if st.button("📥 Gerar Arquivo"):
        try:
            if formato == "Excel (.xlsx)":
                # Criar arquivo Excel com múltiplas abas
                buffer = BytesIO()
                with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
                    # Aba Fazendas
                    if dados['fazendas']:
                        df_fazendas = pd.DataFrame(dados['fazendas'])
                        df_fazendas.to_excel(writer, sheet_name='Fazendas', index=False)
                    
                    # Aba Plantios
                    if dados['plantios']:
                        plantios_com_fazenda = []
                        for plantio in dados['plantios']:
                            fazenda = next((f for f in dados['fazendas'] if f['id'] == plantio['fazenda_id']), None)
                            plantio_info = plantio.copy()
                            plantio_info['fazenda_nome'] = fazenda['nome'] if fazenda else 'Fazenda não encontrada'
                            plantio_info['fazenda_estado'] = fazenda['estado'] if fazenda else ''
                            plantios_com_fazenda.append(plantio_info)
                        
                        df_plantios = pd.DataFrame(plantios_com_fazenda)
                        df_plantios.to_excel(writer, sheet_name='Plantios', index=False)
                    
                    # Aba Manutenções
                    if dados['manutencoes']:
                        manutencoes_com_info = []
                        for manutencao in dados['manutencoes']:
                            plantio = next((p for p in dados['plantios'] if p['id'] == manutencao['plantio_id']), None)
                            if plantio:
                                fazenda = next((f for f in dados['fazendas'] if f['id'] == plantio['fazenda_id']), None)
                                manutencao_info = manutencao.copy()
                                manutencao_info['fazenda_nome'] = fazenda['nome'] if fazenda else 'Fazenda não encontrada'
                                manutencao_info['plantio_especie'] = plantio['especie']
                                manutencoes_com_info.append(manutencao_info)
                        
                        df_manutencoes = pd.DataFrame(manutencoes_com_info)
                        df_manutencoes.to_excel(writer, sheet_name='Manutencoes', index=False)
                
                buffer.seek(0)
                
                st.download_button(
                    label="📥 Baixar Excel",
                    data=buffer.getvalue(),
                    file_name=f"dados_fazendas_{date.today().strftime('%Y%m%d')}.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                )
            
            elif formato == "JSON":
                dados_json = json.dumps(dados, ensure_ascii=False, indent=2)
                
                st.download_button(
                    label="📥 Baixar JSON",
                    data=dados_json,
                    file_name=f"dados_fazendas_{date.today().strftime('%Y%m%d')}.json",
                    mime="application/json"
                )
            
            st.success("✅ Arquivo gerado com sucesso!")
            
        except Exception as e:
            st.error(f"❌ Erro ao gerar arquivo: {str(e)}")

def importar_dados():
    st.header("📥 Importar Dados")
    
    st.warning("⚠️ A importação substituirá todos os dados atuais. Faça backup antes de continuar.")
    
    arquivo_upload = st.file_uploader(
        "Selecione o arquivo de dados:",
        type=['json'],
        help="Apenas arquivos JSON são suportados para importação"
    )
    
    if arquivo_upload is not None:
        try:
            # Ler arquivo JSON
            dados_importados = json.load(arquivo_upload)
            
            # Validar estrutura básica
            if not all(key in dados_importados for key in ['fazendas', 'plantios', 'manutencoes']):
                st.error("❌ Arquivo JSON inválido. Estrutura esperada não encontrada.")
                return
            
            # Mostrar preview dos dados
            st.subheader("Preview dos Dados")
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Fazendas", len(dados_importados['fazendas']))
            
            with col2:
                st.metric("Plantios", len(dados_importados['plantios']))
            
            with col3:
                st.metric("Manutenções", len(dados_importados['manutencoes']))
            
            # Confirmação de importação
            if st.button("🔄 Confirmar Importação", type="secondary"):
                if salvar_dados(dados_importados):
                    st.success("✅ Dados importados com sucesso!")
                    st.rerun()
                else:
                    st.error("❌ Erro ao salvar dados importados.")
        
        except json.JSONDecodeError:
            st.error("❌ Erro ao ler arquivo JSON. Verifique se o formato está correto.")
        except Exception as e:
            st.error(f"❌ Erro ao processar arquivo: {str(e)}")

# ===================================================================
# EXECUÇÃO PRINCIPAL
# ===================================================================

if __name__ == "__main__":
    main()
