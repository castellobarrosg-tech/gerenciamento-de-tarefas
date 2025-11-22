#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Sistema de Gerenciamento de Tarefas
Implementação conforme especificação da Atividade_Final_doc.docx

Requisitos implementados:
- Menu principal com todas as opções
- Funções separadas para cada operação (criar, pegar/usar, atualizar prioridade, concluir, excluir, relatórios)
- Validações de entrada
- Tratamento de exceções com try/except
- Prints de debug na primeira linha de cada função (para rastreabilidade)
- Docstrings para todas as funções
- Persistência em JSON (tarefas.json) e arquivo de arquivamento (tarefas_arquivadas.json)
- Criação automática dos arquivos se não existirem
- Arquivamento automático de tarefas concluídas com mais de 7 dias
- Exclusão lógica (status = "Excluída")
- Cálculo do tempo de execução (para relatórios)
- Controle de ID único (computado ao carregar os dados)
"""

import json
import os
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional

# -----------------------------
# Declaração de variáveis globais
# -----------------------------
TAREFAS_FILE = "tarefas.json"
ARQUIVADAS_FILE = "tarefas_arquivadas.json"

# lista principal de tarefas (cada tarefa é um dicionário)
tarefas: List[Dict[str, Any]] = []

# lista de tarefas arquivadas (histórico acumulado)
tarefas_arquivadas: List[Dict[str, Any]] = []

# controle do próximo ID (será calculado no carregamento)
next_id: int = 1

# opções válidas
PRIORIDADES = ["Urgente", "Alta", "Média", "Baixa"]
STATUS_VALIDOS = ["Pendente", "Fazendo", "Concluída", "Arquivado", "Excluída"]
ORIGENS = ["E-mail", "Telefone", "Chamado do Sistema"]

# -----------------------------
# Funções de persistência e inicialização
# -----------------------------
def print_debug(msg: str):
    """Imprime mensagem de debug (útil para rastreamento)."""
    print(msg)

def garantir_arquivo_inicial(nome_arquivo: str):
    """
    Garante que o arquivo JSON exista. Se não existir, cria com lista vazia [].
    Parâmetros: nome_arquivo (str)
    Retorno: None
    """
    print_debug(f"Executando a função garantir_arquivo_inicial para {nome_arquivo}")
    if not os.path.exists(nome_arquivo):
        try:
            with open(nome_arquivo, "w", encoding="utf-8") as f:
                json.dump([], f, ensure_ascii=False, indent=4)
            print(f"Arquivo criado: {nome_arquivo}")
        except Exception as e:
            print(f"Erro ao criar {nome_arquivo}: {e}")

def carregar_dados():
    """
    Carrega os dados dos arquivos JSON para as variáveis globais tarefas e tarefas_arquivadas.
    Também inicializa next_id adequadamente.
    Parâmetros: nenhum
    Retorno: nenhum
    """
    global tarefas, tarefas_arquivadas, next_id
    print_debug("Executando a função carregar_dados")
    garantir_arquivo_inicial(TAREFAS_FILE)
    garantir_arquivo_inicial(ARQUIVADAS_FILE)

    try:
        with open(TAREFAS_FILE, "r", encoding="utf-8") as f:
            tarefas = json.load(f)
            if not isinstance(tarefas, list):
                tarefas = []
    except Exception as e:
        print(f"Erro ao ler {TAREFAS_FILE}: {e}")
        tarefas = []

    try:
        with open(ARQUIVADAS_FILE, "r", encoding="utf-8") as f:
            tarefas_arquivadas = json.load(f)
            if not isinstance(tarefas_arquivadas, list):
                tarefas_arquivadas = []
    except Exception as e:
        print(f"Erro ao ler {ARQUIVADAS_FILE}: {e}")
        tarefas_arquivadas = []

    # calcular next_id com base nas tarefas carregadas (ativas + arquivadas)
    max_id = 0
    for t in tarefas + tarefas_arquivadas:
        try:
            if isinstance(t.get("id"), int) and t["id"] > max_id:
                max_id = t["id"]
        except Exception:
            continue
    next_id = max_id + 1

def salvar_dados():
    """
    Salva as listas tarefas e tarefas_arquivadas nos arquivos JSON correspondentes.
    Parâmetros: nenhum
    Retorno: nenhum
    """
    print_debug("Executando a função salvar_dados")
    try:
        with open(TAREFAS_FILE, "w", encoding="utf-8") as f:
            json.dump(tarefas, f, ensure_ascii=False, indent=4, default=str)
    except Exception as e:
        print(f"Erro ao salvar {TAREFAS_FILE}: {e}")

    try:
        with open(ARQUIVADAS_FILE, "w", encoding="utf-8") as f:
            json.dump(tarefas_arquivadas, f, ensure_ascii=False, indent=4, default=str)
    except Exception as e:
        print(f"Erro ao salvar {ARQUIVADAS_FILE}: {e}")

# -----------------------------
# Funções utilitárias
# -----------------------------
def validar_prioridade(prio: str) -> bool:
    """
    Valida se a prioridade fornecida está entre as prioridades permitidas.
    Parâmetros: prio (str)
    Retorno: bool
    """
    print_debug("Executando a função validar_prioridade")
    return prio.capitalize() in PRIORIDADES

def validar_origem(orig: str) -> bool:
    """
    Valida se a origem informada está entre as permitidas.
    Parâmetros: orig (str)
    Retorno: bool
    """
    print_debug("Executando a função validar_origem")
    return orig.capitalize() in [o.capitalize() for o in ORIGENS]

def buscar_tarefa_por_id(tid: int) -> Optional[Dict[str, Any]]:
    """
    Busca e retorna a tarefa com o ID informado (ou None).
    Parâmetros: tid (int)
    Retorno: dicionário da tarefa ou None
    """
    print_debug("Executando a função buscar_tarefa_por_id")
    for t in tarefas:
        if t.get("id") == tid:
            return t
    return None

def prioridade_para_ordem(prio: str) -> int:
    """
    Converte prioridade textual para ordem numérica (menor = mais urgente).
    Urgente -> 1, Alta -> 2, Média -> 3, Baixa -> 4
    Parâmetros: prio (str)
    Retorno: int
    """
    print_debug("Executando a função prioridade_para_ordem")
    mapping = {"Urgente": 1, "Alta": 2, "Média": 3, "Baixa": 4}
    return mapping.get(prio.capitalize(), 999)

# -----------------------------
# Operações do ciclo de vida
# -----------------------------
def criar_tarefa():
    """
    Cria uma nova tarefa solicitando informações ao usuário,
    valida os dados e adiciona a tarefa à lista global de tarefas.

    Parâmetros: nenhum
    Retorno: nenhum
    """
    global next_id, tarefas
    print_debug("Executando a função criar_tarefa")

    try:
        titulo = input("Título (obrigatório): ").strip()
        if not titulo:
            print("Título é obrigatório. Operação cancelada.")
            return

        descricao = input("Descrição (opcional): ").strip()

        # Prioridade
        print("Prioridades válidas:", ", ".join(PRIORIDADES))
        prioridade_in = input("Prioridade (obrigatório): ").strip().capitalize()
        if not validar_prioridade(prioridade_in):
            print("Prioridade inválida. Operação cancelada.")
            return

        # Origem
        print("Origens válidas:", ", ".join(ORIGENS))
        origem_in = input("Origem da Tarefa (obrigatório): ").strip()
        if not validar_origem(origem_in):
            print("Origem inválida. Operação cancelada.")
            return
        origem_in = origem_in.capitalize()

        # construir tarefa
        nova = {
            "id": next_id,
            "titulo": titulo,
            "descricao": descricao,
            "prioridade": prioridade_in,
            "status": "Pendente",
            "origem": origem_in,
            "data_criacao": datetime.now().isoformat(),
            "data_conclusao": None
        }

        tarefas.append(nova)
        print(f"Tarefa criada com ID {next_id}")
        next_id += 1

    except Exception as e:
        print(f"Erro na criação da tarefa: {e}")

def verificar_urgencia_e_pegar():
    """
    Verifica se há tarefas com prioridade máxima (Urgente). Se houver, pega a primeira
    dessa prioridade. Caso contrário, seleciona a primeira da próxima prioridade disponível.
    Atualiza o status da tarefa selecionada para "Fazendo" e retorna a tarefa.
    Parâmetros: nenhum
    Retorno: tarefa selecionada (dicionário) ou None
    """
    print_debug("Executando a função verificar_urgencia_e_pegar")
    try:
        # filtrar apenas tarefas não excluídas e não arquivadas
        candidatos = [t for t in tarefas if t.get("status") not in ("Excluída", "Arquivado")]
        if not candidatos:
            print("Não há tarefas disponíveis.")
            return None

        # ordenar por prioridade (Urgente, Alta, Média, Baixa) e por data de criação
        candidatos.sort(key=lambda x: (prioridade_para_ordem(x.get("prioridade", "")), x.get("data_criacao", "")))

        # selecionar o primeiro candidato (que será o mais urgente disponível)
        escolhida = candidatos[0]
        escolhida["status"] = "Fazendo"
        print(f"Tarefa selecionada para execução: ID {escolhida['id']} - {escolhida['titulo']}")
        return escolhida
    except Exception as e:
        print(f"Erro ao pegar tarefa: {e}")
        return None

def atualizar_prioridade():
    """
    Permite ao usuário alterar a prioridade de uma tarefa, validando a nova prioridade.
    Parâmetros: nenhum
    Retorno: nenhum
    """
    print_debug("Executando a função atualizar_prioridade")
    try:
        tid_str = input("Informe o ID da tarefa cuja prioridade será alterada: ").strip()
        try:
            tid = int(tid_str)
        except:
            print("ID inválido.")
            return
        tarefa = buscar_tarefa_por_id(tid)
        if not tarefa:
            print("Tarefa não encontrada.")
            return

        print("Prioridades válidas:", ", ".join(PRIORIDADES))
        nova = input("Nova prioridade: ").strip().capitalize()
        if not validar_prioridade(nova):
            print("Prioridade inválida. Operação cancelada.")
            return

        tarefa["prioridade"] = nova
        print(f"Prioridade da tarefa ID {tid} atualizada para {nova}.")

    except Exception as e:
        print(f"Erro ao atualizar prioridade: {e}")

def concluir_tarefa():
    """
    Finaliza uma tarefa: solicita ID, marca data_de_conclusao, atualiza status para 'Concluída'.
    Parâmetros: nenhum
    Retorno: nenhum
    """
    print_debug("Executando a função concluir_tarefa")
    try:
        tid_str = input("Informe o ID da tarefa a ser concluída: ").strip()
        try:
            tid = int(tid_str)
        except:
            print("ID inválido.")
            return

        tarefa = buscar_tarefa_por_id(tid)
        if not tarefa:
            print("Tarefa não encontrada.")
            return

        if tarefa.get("status") == "Concluída":
            print("Tarefa já está concluída.")
            return
        if tarefa.get("status") == "Excluída":
            print("Tarefa está excluída e não pode ser concluída.")
            return

        tarefa["data_conclusao"] = datetime.now().isoformat()
        tarefa["status"] = "Concluída"
        print(f"Tarefa ID {tid} marcada como Concluída em {tarefa['data_conclusao']}")

    except Exception as e:
        print(f"Erro ao concluir tarefa: {e}")

def arquivar_tarefas_antigas():
    """
    Move tarefas concluídas há mais de 7 dias para o arquivo de arquivamento.
    Realiza cópia para tarefas_arquivadas e remove da lista ativa.
    Parâmetros: nenhum
    Retorno: nenhum
    """
    global tarefas, tarefas_arquivadas
    print_debug("Executando a função arquivar_tarefas_antigas")
    try:
        agora = datetime.now()
        a_manter = []
        movidas = []
        for t in tarefas:
            if t.get("status") == "Concluída" and t.get("data_conclusao"):
                try:
                    dc = datetime.fromisoformat(t["data_conclusao"])
                    if agora - dc > timedelta(days=7):
                        # mover para arquivadas (sem tarefas excluídas)
                        t["status"] = "Arquivado"
                        tarefas_arquivadas.append(t.copy())
                        movidas.append(t)
                        # não adicionar em a_manter -> remove da lista ativa
                    else:
                        a_manter.append(t)
                except Exception:
                    # se houver problema na data, manter na lista
                    a_manter.append(t)
            else:
                a_manter.append(t)

        if movidas:
            tarefas = a_manter
            print(f"{len(movidas)} tarefa(s) arquivada(s) automaticamente.")
            # salvar imediatamente o arquivo de arquivadas (persistência incremental)
            salvar_dados()
        else:
            print("Não há tarefas para arquivar no momento.")

    except Exception as e:
        print(f"Erro no arquivamento automático: {e}")

def excluir_tarefa():
    """
    Realiza exclusão lógica de uma tarefa: altera status para 'Excluída'.
    Parâmetros: nenhum
    Retorno: nenhum
    """
    print_debug("Executando a função excluir_tarefa")
    try:
        tid_str = input("Informe o ID da tarefa a ser excluída (exclusão lógica): ").strip()
        try:
            tid = int(tid_str)
        except:
            print("ID inválido.")
            return
        tarefa = buscar_tarefa_por_id(tid)
        if not tarefa:
            print("Tarefa não encontrada.")
            return

        tarefa["status"] = "Excluída"
        # não remover do JSON principal, apenas marcar como Excluída
        print(f"Tarefa ID {tid} marcada como Excluída (exclusão lógica).")
    except Exception as e:
        print(f"Erro ao excluir tarefa: {e}")

# -----------------------------
# Relatórios
# -----------------------------
def relatorio_tarefas():
    """
    Exibe todas as informações das tarefas na tela.
    Para tarefas concluídas, calcula e mostra o tempo de execução.
    Parâmetros: nenhum
    Retorno: nenhum
    """
    print_debug("Executando a função relatorio_tarefas")
    try:
        if not tarefas:
            print("Não há tarefas cadastradas.")
            return

        for t in tarefas:
            print("-" * 40)
            print(f"ID: {t.get('id')}")
            print(f"Título: {t.get('titulo')}")
            print(f"Descrição: {t.get('descricao')}")
            print(f"Prioridade: {t.get('prioridade')}")
            print(f"Status: {t.get('status')}")
            print(f"Origem: {t.get('origem')}")
            print(f"Data de Criação: {t.get('data_criacao')}")
            print(f"Data de Conclusão: {t.get('data_conclusao')}")
            if t.get("status") == "Concluída" and t.get("data_conclusao") and t.get("data_criacao"):
                try:
                    dc = datetime.fromisoformat(t["data_conclusao"])
                    dcr = datetime.fromisoformat(t["data_criacao"])
                    dur = dc - dcr
                    # formatar duração
                    dias = dur.days
                    segundos = dur.seconds
                    horas = segundos // 3600
                    minutos = (segundos % 3600) // 60
                    print(f"Tempo de execução: {dias}d {horas}h {minutos}m")
                except Exception:
                    print("Tempo de execução: (erro ao calcular)")
        print("-" * 40)
    except Exception as e:
        print(f"Erro ao gerar relatório de tarefas: {e}")

def relatorio_arquivados():
    """
    Exibe a lista de tarefas arquivadas (do arquivo tarefas_arquivadas.json).
    Tarefas com status 'Excluída' não devem aparecer neste relatório.
    Parâmetros: nenhum
    Retorno: nenhum
    """
    print_debug("Executando a função relatorio_arquivados")
    try:
        # carregar a lista de arquivadas atual (em memória)
        if not tarefas_arquivadas:
            print("Não há tarefas arquivadas.")
            return

        exibidas = 0
        for t in tarefas_arquivadas:
            if t.get("status") == "Excluída":
                continue
            print("-" * 40)
            print(f"ID: {t.get('id')}")
            print(f"Título: {t.get('titulo')}")
            print(f"Descrição: {t.get('descricao')}")
            print(f"Prioridade: {t.get('prioridade')}")
            print(f"Status: {t.get('status')}")
            print(f"Origem: {t.get('origem')}")
            print(f"Data de Criação: {t.get('data_criacao')}")
            print(f"Data de Conclusão: {t.get('data_conclusao')}")
            exibidas += 1

        if exibidas == 0:
            print("Não há tarefas arquivadas (apenas tarefas válidas foram filtradas).")
        else:
            print("-" * 40)
    except Exception as e:
        print(f"Erro ao gerar relatório de arquivados: {e}")

# -----------------------------
# Menu principal
# -----------------------------
def mostrar_menu():
    """
    Exibe o menu principal com todas as opções.
    Parâmetros: nenhum
    Retorno: nenhum
    """
    print_debug("Executando a função mostrar_menu")
    print("\n=== Gerenciador de Tarefas ===")
    print("1 - Criar tarefa")
    print("2 - Pegar próxima tarefa (verificar urgência)")
    print("3 - Atualizar prioridade")
    print("4 - Concluir tarefa")
    print("5 - Arquivar tarefas antigas (concluídas > 7 dias)")
    print("6 - Excluir tarefa (exclusão lógica)")
    print("7 - Relatório: listar todas as tarefas")
    print("8 - Relatório: listar tarefas arquivadas")
    print("9 - Salvar e Sair")
    print("0 - Sair sem salvar (não recomendado)")

def menu():
    """
    Controle do fluxo principal do programa: exibe menu, valida opção e chama funções.
    Parâmetros: nenhum
    Retorno: nenhum (finaliza com exit())
    """
    print_debug("Executando a função menu")
    carregar_dados()
    # executar arquivamento automático ao iniciar
    arquivar_tarefas_antigas()

    while True:
        mostrar_menu()
        opcao = input("Escolha uma opção: ").strip()
        if not opcao:
            print("Opção vazia. Tente novamente.")
            continue

        # validar se a opção existe
        if opcao not in [str(i) for i in range(0, 10)]:
            print("Opção inválida. Tente novamente.")
            continue

        # executar opção
        if opcao == "1":
            criar_tarefa()
        elif opcao == "2":
            verificar_urgencia_e_pegar()
        elif opcao == "3":
            atualizar_prioridade()
        elif opcao == "4":
            concluir_tarefa()
        elif opcao == "5":
            arquivar_tarefas_antigas()
        elif opcao == "6":
            excluir_tarefa()
        elif opcao == "7":
            relatorio_tarefas()
        elif opcao == "8":
            # carregar dados de arquivadas antes de mostrar
            relatorio_arquivados()
        elif opcao == "9":
            # salvar e sair com exit()
            salvar_dados()
            print("Dados salvos. Encerrando o programa.")
            exit()
        elif opcao == "0":
            # sair sem salvar (não recomendado)
            confirm = input("Tem certeza que deseja sair sem salvar? (s/N): ").strip().lower()
            if confirm == "s":
                print("Saindo sem salvar. Até mais.")
                exit()
            else:
                print("Operação cancelada. Voltando ao menu.")

        # após cada ação, tentar arquivar automaticamente (manter a lista limpa)
        arquivar_tarefas_antigas()

# -----------------------------
# Execução principal
# -----------------------------
if __name__ == "__main__":
    try:
        menu()
    except KeyboardInterrupt:
        print("\nInterrompido pelo usuário. Salvando dados antes de sair...")
        salvar_dados()
        exit()
    except Exception as e:
        print(f"Erro inesperado: {e}")
        print("Salvando dados antes de encerrar...")
        salvar_dados()
        exit()
