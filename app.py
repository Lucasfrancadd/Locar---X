


"""
LOCAR-X — Sistema interno de gestão de veículos.
Autenticação de um único usuário administrador.
"""

import os
import hmac

import streamlit as st
import database as db


def obter_configuracao(nome):
    """Lê primeiro de st.secrets e depois das variáveis de ambiente."""
    try:
        valor = st.secrets.get(nome)
        if valor:
            return str(valor)
    except Exception:
        pass

    return os.getenv(nome.upper())


def tela_login():
    st.markdown(
        """
        <style>
        .block-container {
            max-width: 900px;
            padding-top: 2rem;
        }
        [data-testid="stForm"] {
            border: 1px solid #d9e2ec;
            border-radius: 14px;
            padding: 1.4rem;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    esquerda, centro, direita = st.columns([1, 1.3, 1])

    with centro:
        if os.path.exists("image.png"):
            st.image("image.png", use_container_width=True)

        st.title("Acesso ao LOCAR-X")
        st.caption(
            "Entre com a conta do administrador para gerenciar a frota."
        )

        with st.form("form_login"):
            usuario = st.text_input("Usuário")
            senha = st.text_input("Senha", type="password")

            entrar = st.form_submit_button(
                "Entrar",
                use_container_width=True
            )

        if entrar:
            usuario_configurado = obter_configuracao("admin_username")
            senha_configurada = obter_configuracao("admin_password")

            if not usuario_configurado or not senha_configurada:
                st.error("Administrador não configurado.")

            elif (
                hmac.compare_digest(usuario, usuario_configurado)
                and hmac.compare_digest(senha, senha_configurada)
            ):
                st.session_state["autenticado"] = True
                st.rerun()

            else:
                st.error("Usuário ou senha incorretos.")


st.set_page_config(
    page_title="LOCAR-X | Gestão de veículos",
    page_icon="🚗",
    layout="wide",
)

db.criar_tabela()

if "autenticado" not in st.session_state:
    st.session_state["autenticado"] = False

if not st.session_state["autenticado"]:
    tela_login()
    st.stop()


# MENU LATERAL
with st.sidebar:
    if os.path.exists("image.png"):
        st.image("image.png", use_container_width=True)

    st.title("LOCAR-X")
    st.caption("Sistema interno de gestão da frota")
    st.divider()

    menu = st.radio(
        "Menu",
        ["Cadastrar veículo", "Consultar veículos"]
    )

    st.divider()

    if st.button("Sair", use_container_width=True):
        st.session_state["autenticado"] = False
        st.rerun()


# CADASTRO DE VEÍCULOS
if menu == "Cadastrar veículo":

    st.title("Cadastrar novo veículo")
    st.write("Preencha os dados para adicionar um veículo à frota.")

    with st.form("form_cadastro", clear_on_submit=True):

        col1, col2 = st.columns(2)

        with col1:
            marca = st.text_input("Marca")
            modelo = st.text_input("Modelo")

            ano = st.number_input(
                "Ano",
                min_value=1950,
                max_value=2100,
                value=2020,
                step=1
            )

            placa = st.text_input("Placa")

        with col2:
            categoria = st.selectbox(
                "Categoria",
                ["SUV", "Hatch", "Sedan", "Picape"]
            )

            valor_diaria = st.number_input(
                "Valor da diária (R$)",
                min_value=0.0,
                step=10.0,
                format="%.2f"
            )

            status = st.selectbox(
                "Disponibilidade",
                ["Disponível", "Locado", "Em manutenção"]
            )

        enviado = st.form_submit_button(
            "Cadastrar veículo",
            use_container_width=True
        )

    if enviado:

        if not marca.strip() or not modelo.strip() or not placa.strip():
            st.error(
                "Preencha todos os campos obrigatórios: "
                "marca, modelo e placa."
            )

        elif valor_diaria <= 0:
            st.error("O valor da diária deve ser maior que zero.")

        elif db.placa_existe(placa.strip().upper()):
            st.error(
                f"Já existe um veículo cadastrado com a placa "
                f"'{placa.upper()}'."
            )

        else:
            db.inserir_veiculo(
                marca.strip(),
                modelo.strip(),
                int(ano),
                placa.strip().upper(),
                categoria,
                float(valor_diaria),
                status
            )

            st.success(
                f"Veículo {marca} {modelo} cadastrado com sucesso!"
            )


# CONSULTA, EDIÇÃO E EXCLUSÃO DE VEÍCULOS
elif menu == "Consultar veículos":

    st.title("Veículos cadastrados")
    st.write(
        "Pesquise, consulte, edite e exclua os veículos registrados na frota."
    )

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        filtro_placa = st.text_input("Filtrar por placa")

    with col2:
        filtro_modelo = st.text_input("Filtrar por modelo")

    with col3:
        filtro_marca = st.text_input("Filtrar por marca")

    with col4:
        filtro_status = st.selectbox(
            "Filtrar por disponibilidade",
            ["Todos", "Disponível", "Locado", "Em manutenção"]
        )

    veiculos = db.listar_veiculos(
        placa=filtro_placa,
        modelo=filtro_modelo,
        marca=filtro_marca,
        status=filtro_status
    )

    if veiculos:

        colunas = [
            "ID",
            "Marca",
            "Modelo",
            "Ano",
            "Placa",
            "Categoria",
            "Valor Diária (R$)",
            "Disponibilidade"
        ]

        dados_tabela = [
            dict(zip(colunas, linha))
            for linha in veiculos
        ]

        st.dataframe(
            dados_tabela,
            use_container_width=True,
            hide_index=True
        )

        st.caption(
            f"{len(veiculos)} veículo(s) encontrado(s)."
        )

        st.divider()

        opcoes = {
            veiculo[0]: (
                f"{veiculo[4]} - {veiculo[1]} {veiculo[2]}"
            )
            for veiculo in veiculos
        }

        id_selecionado = st.selectbox(
            "Selecione um veículo para editar ou excluir",
            options=list(opcoes.keys()),
            format_func=lambda id: opcoes[id],
            key="veiculo_selecionado"
        )

        veiculo = db.obter_veiculo(id_selecionado)

        if veiculo:

            st.subheader("Editar veículo")

            with st.form("form_editar_veiculo"):

                st.write(f"Editando veículo ID: {veiculo[0]}")

                col1, col2 = st.columns(2)

                with col1:
                    marca_editada = st.text_input(
                        "Marca",
                        value=veiculo[1]
                    )

                    modelo_editado = st.text_input(
                        "Modelo",
                        value=veiculo[2]
                    )

                    ano_editado = st.number_input(
                        "Ano",
                        min_value=1950,
                        max_value=2100,
                        value=int(veiculo[3]),
                        step=1
                    )

                    placa_editada = st.text_input(
                        "Placa",
                        value=veiculo[4]
                    )

                with col2:
                    categorias = [
                        "SUV", "Hatch", "Sedan", "Picape"
                    ]

                    categoria_atual = (
                        veiculo[5]
                        if veiculo[5] in categorias
                        else "SUV"
                    )

                    categoria_editada = st.selectbox(
                        "Categoria",
                        categorias,
                        index=categorias.index(categoria_atual)
                    )

                    valor_editado = st.number_input(
                        "Valor da diária (R$)",
                        min_value=0.0,
                        value=float(veiculo[6]),
                        step=10.0,
                        format="%.2f"
                    )

                    status_opcoes = [
                        "Disponível",
                        "Locado",
                        "Em manutenção"
                    ]

                    status_atual = (
                        veiculo[7]
                        if veiculo[7] in status_opcoes
                        else "Disponível"
                    )

                    status_editado = st.selectbox(
                        "Disponibilidade",
                        status_opcoes,
                        index=status_opcoes.index(status_atual)
                    )

                salvar = st.form_submit_button(
                    "Salvar alterações",
                    use_container_width=True
                )

            if salvar:

                placa_final = placa_editada.strip().upper()

                if (
                    not marca_editada.strip()
                    or not modelo_editado.strip()
                    or not placa_final
                ):
                    st.error(
                        "Preencha todos os campos obrigatórios."
                    )

                elif valor_editado <= 0:
                    st.error(
                        "O valor da diária deve ser maior que zero."
                    )

                elif db.placa_existe(
                    placa_final,
                    ignorar_id=id_selecionado
                ):
                    st.error(
                        "Essa placa já está cadastrada em outro veículo."
                    )

                else:
                    db.atualizar_veiculo(
                        id_selecionado,
                        marca_editada.strip(),
                        modelo_editado.strip(),
                        int(ano_editado),
                        placa_final,
                        categoria_editada,
                        float(valor_editado),
                        status_editado
                    )

                    st.success(
                        "Veículo atualizado com sucesso!"
                    )

                    st.rerun()

            st.divider()
            st.subheader("Excluir veículo")

            st.warning(
                f"Você está prestes a excluir: "
                f"{veiculo[1]} {veiculo[2]} - Placa: {veiculo[4]}"
            )

            confirmar_exclusao = st.checkbox(
                "Confirmo que desejo excluir este veículo.",
                key=f"confirmar_exclusao_{id_selecionado}"
            )

            if st.button(
                "Excluir veículo",
                type="primary",
                disabled=not confirmar_exclusao,
                key=f"botao_excluir_{id_selecionado}"
            ):
                db.excluir_veiculo(id_selecionado)

                st.success("Veículo excluído com sucesso!")

                st.rerun()

    else:
        st.info(
            "Nenhum veículo encontrado com os filtros informados."
        )
